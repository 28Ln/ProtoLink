from __future__ import annotations

import hashlib
import json
import shutil
import threading
from collections import Counter
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Mapping
from uuid import uuid4

EVIDENCE_SCHEMA_VERSION = "protolink-evidence-v1"
ZERO_HASH = "0" * 64
MAX_INLINE_PAYLOAD_BYTES = 4096
EVIDENCE_FILE_NAME = "evidence.jsonl"
EVIDENCE_MANIFEST_FILE = "manifest.json"


class EvidenceKind(StrEnum):
    SESSION_START = "session.start"
    SESSION_END = "session.end"
    TRANSPORT_TX = "transport.tx"
    TRANSPORT_RX = "transport.rx"
    TRANSPORT_INTERNAL = "transport.internal"
    TRANSPORT_ERROR = "transport.error"
    AUTOMATION_ACTION = "automation.action"
    EXPORT = "export"
    DIAGNOSTIC = "diagnostic"


class EvidenceLedgerError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class EvidenceRecord:
    evidence_id: str
    trace_id: str
    session_id: str | None
    sequence: int
    captured_at: str
    kind: str
    payload_sha256: str
    payload_size: int
    payload_ref: str
    metadata: Mapping[str, str]
    prev_hash: str
    record_hash: str

    def to_dict(self) -> dict[str, object]:
        return {
            "evidence_id": self.evidence_id,
            "trace_id": self.trace_id,
            "session_id": self.session_id,
            "sequence": self.sequence,
            "captured_at": self.captured_at,
            "kind": self.kind,
            "payload_sha256": self.payload_sha256,
            "payload_size": self.payload_size,
            "payload_ref": self.payload_ref,
            "metadata": dict(self.metadata),
            "prev_hash": self.prev_hash,
            "record_hash": self.record_hash,
        }


@dataclass(frozen=True, slots=True)
class EvidenceVerificationResult:
    ok: bool
    record_count: int
    head_hash: str
    error: str | None = None
    line_number: int | None = None


@dataclass(frozen=True, slots=True)
class EvidenceExportResult:
    bundle_dir: Path
    manifest_file: Path
    record_count: int
    chain_head: str


def default_evidence_ledger_path(logs_dir: Path) -> Path:
    return logs_dir / "evidence-ledger.jsonl"


def canonical_json(payload: Mapping[str, object]) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def compute_record_hash(prev_hash: str, payload: Mapping[str, object]) -> str:
    material = f"{prev_hash}\n{canonical_json(payload)}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def _record_payload(record: Mapping[str, object]) -> dict[str, object]:
    return {key: value for key, value in record.items() if key != "record_hash"}


def _make_record(
    *,
    prev_hash: str,
    sequence: int,
    kind: str,
    payload: bytes,
    trace_id: str,
    session_id: str | None,
    metadata: Mapping[str, str],
) -> EvidenceRecord:
    evidence_id = uuid4().hex
    payload_hash = hashlib.sha256(payload).hexdigest()
    truncated = payload[:MAX_INLINE_PAYLOAD_BYTES]
    payload_ref = f"inline:{truncated.hex()}"
    if len(truncated) < len(payload):
        metadata = {**metadata, "payload_truncated": "true", "payload_original_bytes": str(len(payload))}
    record = {
        "evidence_id": evidence_id,
        "trace_id": trace_id,
        "session_id": session_id,
        "sequence": sequence,
        "captured_at": datetime.now(UTC).isoformat(),
        "kind": kind,
        "payload_sha256": payload_hash,
        "payload_size": len(payload),
        "payload_ref": payload_ref,
        "metadata": dict(metadata),
        "prev_hash": prev_hash,
    }
    record_hash = compute_record_hash(prev_hash, record)
    return EvidenceRecord(
        evidence_id=evidence_id,
        trace_id=trace_id,
        session_id=session_id,
        sequence=sequence,
        captured_at=str(record["captured_at"]),
        kind=kind,
        payload_sha256=payload_hash,
        payload_size=len(payload),
        payload_ref=payload_ref,
        metadata=dict(metadata),
        prev_hash=prev_hash,
        record_hash=record_hash,
    )


def verify_evidence_file(path: Path) -> EvidenceVerificationResult:
    if not path.exists():
        return EvidenceVerificationResult(ok=True, record_count=0, head_hash=ZERO_HASH)
    count = 0
    previous_hash = ZERO_HASH
    try:
        with path.open("r", encoding="utf-8") as handle:
            for line_number, raw_line in enumerate(handle, start=1):
                if not raw_line.strip():
                    continue
                count += 1
                payload = json.loads(raw_line)
                if not isinstance(payload, dict):
                    return EvidenceVerificationResult(
                        ok=False,
                        record_count=count,
                        head_hash=previous_hash,
                        error="record must be a JSON object",
                        line_number=line_number,
                    )
                record_hash = payload.get("record_hash")
                prev_hash = payload.get("prev_hash")
                if not isinstance(record_hash, str) or not isinstance(prev_hash, str):
                    return EvidenceVerificationResult(
                        ok=False,
                        record_count=count,
                        head_hash=previous_hash,
                        error="record is missing prev_hash/record_hash",
                        line_number=line_number,
                    )
                if prev_hash != previous_hash:
                    return EvidenceVerificationResult(
                        ok=False,
                        record_count=count,
                        head_hash=previous_hash,
                        error="prev_hash does not match previous record",
                        line_number=line_number,
                    )
                expected = compute_record_hash(prev_hash, _record_payload(payload))
                if expected != record_hash:
                    return EvidenceVerificationResult(
                        ok=False,
                        record_count=count,
                        head_hash=previous_hash,
                        error="record_hash mismatch",
                        line_number=line_number,
                    )
                previous_hash = record_hash
    except (OSError, json.JSONDecodeError, TypeError, ValueError, UnicodeDecodeError) as exc:
        return EvidenceVerificationResult(
            ok=False,
            record_count=count,
            head_hash=previous_hash,
            error=str(exc),
        )
    return EvidenceVerificationResult(ok=True, record_count=count, head_hash=previous_hash)


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class EvidenceLedger:
    def __init__(
        self,
        path: Path,
        *,
        failure_recorder=None,
        load_existing: bool = True,
    ) -> None:
        self.path = path
        self._lock = threading.Lock()
        self._failure_recorder = failure_recorder
        self._last_hash = ZERO_HASH
        self._sequence = 0
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if load_existing and self.path.exists():
            result = verify_evidence_file(self.path)
            if not result.ok:
                raise EvidenceLedgerError(
                    f"evidence ledger is invalid at line {result.line_number}: {result.error}"
                )
            self._last_hash = result.head_hash
            self._sequence = result.record_count

    @property
    def head_hash(self) -> str:
        return self._last_hash

    @property
    def record_count(self) -> int:
        return self._sequence

    def append(
        self,
        *,
        kind: str | EvidenceKind,
        payload: bytes = b"",
        trace_id: str | None = None,
        session_id: str | None = None,
        metadata: Mapping[str, str] | None = None,
    ) -> EvidenceRecord:
        with self._lock:
            sequence = self._sequence + 1
            trace = trace_id or session_id or uuid4().hex
            record = _make_record(
                prev_hash=self._last_hash,
                sequence=sequence,
                kind=str(kind),
                payload=payload,
                trace_id=trace,
                session_id=session_id,
                metadata=metadata or {},
            )
            try:
                with self.path.open("a", encoding="utf-8") as handle:
                    handle.write(canonical_json(record.to_dict()))
                    handle.write("\n")
            except OSError as exc:
                if self._failure_recorder is not None:
                    try:
                        self._failure_recorder.append(
                            source="evidence_ledger",
                            code="evidence_ledger_write_failed",
                            message=str(exc),
                            details={"ledger_file": str(self.path)},
                        )
                    except Exception:
                        pass
                raise EvidenceLedgerError(str(exc)) from exc
            self._last_hash = record.record_hash
            self._sequence = sequence
            return record

    def verify(self) -> EvidenceVerificationResult:
        return verify_evidence_file(self.path)

    def read_records(self) -> list[dict[str, object]]:
        records: list[dict[str, object]] = []
        if not self.path.exists():
            return records
        with self.path.open("r", encoding="utf-8") as handle:
            for raw_line in handle:
                if raw_line.strip():
                    records.append(json.loads(raw_line))
        return records

    def read_summary(self) -> dict[str, object]:
        records = self.read_records()
        kinds = Counter(str(record.get("kind", "")) for record in records)
        sessions = sorted({str(record.get("session_id")) for record in records if record.get("session_id")})
        return {
            "schema_version": EVIDENCE_SCHEMA_VERSION,
            "record_count": len(records),
            "chain_head": records[-1].get("record_hash") if records else ZERO_HASH,
            "sessions": sessions,
            "kinds": dict(kinds),
            "first_captured_at": records[0].get("captured_at") if records else None,
            "last_captured_at": records[-1].get("captured_at") if records else None,
        }

    def export_bundle(self, destination: Path, *, app_version: str) -> EvidenceExportResult:
        verification = self.verify()
        if not verification.ok:
            raise EvidenceLedgerError(f"cannot export invalid ledger: {verification.error}")
        destination.mkdir(parents=True, exist_ok=True)
        ledger_target = destination / EVIDENCE_FILE_NAME
        if self.path.exists():
            shutil.copy2(self.path, ledger_target)
        else:
            ledger_target.write_text("", encoding="utf-8")
        records = self.read_records()
        session_ids = sorted({str(record.get("session_id")) for record in records if record.get("session_id")})
        manifest = {
            "schema_version": EVIDENCE_SCHEMA_VERSION,
            "app_version": app_version,
            "exported_at": datetime.now(UTC).isoformat(),
            "record_count": len(records),
            "chain_head": records[-1].get("record_hash") if records else ZERO_HASH,
            "session_ids": session_ids,
            "files": [
                {
                    "name": EVIDENCE_FILE_NAME,
                    "sha256": _file_sha256(ledger_target),
                    "size": ledger_target.stat().st_size,
                }
            ],
        }
        manifest_file = destination / EVIDENCE_MANIFEST_FILE
        manifest_file.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return EvidenceExportResult(
            bundle_dir=destination,
            manifest_file=manifest_file,
            record_count=len(records),
            chain_head=str(manifest["chain_head"]),
        )


def verify_evidence_bundle(bundle_dir: Path) -> dict[str, object]:
    manifest_file = bundle_dir / EVIDENCE_MANIFEST_FILE
    if not manifest_file.exists():
        return {
            "ok": False,
            "error": f"manifest not found: {manifest_file}",
            "record_count": 0,
            "chain_head": ZERO_HASH,
        }
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "error": str(exc), "record_count": 0, "chain_head": ZERO_HASH}
    files = manifest.get("files")
    if not isinstance(files, list):
        return {"ok": False, "error": "manifest files must be a list", "record_count": 0, "chain_head": ZERO_HASH}
    for entry in files:
        if not isinstance(entry, dict):
            return {"ok": False, "error": "manifest file entry must be an object", "record_count": 0, "chain_head": ZERO_HASH}
        name = entry.get("name")
        expected_hash = entry.get("sha256")
        if not isinstance(name, str) or not isinstance(expected_hash, str):
            return {"ok": False, "error": "manifest file entry missing name/sha256", "record_count": 0, "chain_head": ZERO_HASH}
        target = bundle_dir / name
        if not target.exists():
            return {"ok": False, "error": f"missing file: {name}", "record_count": 0, "chain_head": ZERO_HASH}
        actual_hash = _file_sha256(target)
        if actual_hash != expected_hash:
            return {
                "ok": False,
                "error": f"sha256 mismatch for {name}",
                "expected": expected_hash,
                "actual": actual_hash,
                "record_count": 0,
                "chain_head": ZERO_HASH,
            }
    ledger_file = bundle_dir / EVIDENCE_FILE_NAME
    verification = verify_evidence_file(ledger_file)
    declared_head = manifest.get("chain_head")
    if verification.ok and declared_head != verification.head_hash:
        verification = EvidenceVerificationResult(
            ok=False,
            record_count=verification.record_count,
            head_hash=verification.head_hash,
            error="manifest chain_head does not match ledger head",
        )
    return {
        "ok": verification.ok,
        "error": verification.error,
        "record_count": verification.record_count,
        "chain_head": verification.head_hash,
        "session_ids": manifest.get("session_ids", []),
        "exported_at": manifest.get("exported_at"),
        "app_version": manifest.get("app_version"),
    }


def read_evidence_bundle_summary(bundle_dir: Path) -> dict[str, object]:
    ledger_file = bundle_dir / EVIDENCE_FILE_NAME
    if not ledger_file.exists():
        return {
            "schema_version": EVIDENCE_SCHEMA_VERSION,
            "record_count": 0,
            "chain_head": ZERO_HASH,
            "sessions": [],
            "kinds": {},
            "error": f"ledger not found: {ledger_file}",
        }
    records: list[dict[str, object]] = []
    try:
        with ledger_file.open("r", encoding="utf-8") as handle:
            for raw_line in handle:
                if raw_line.strip():
                    records.append(json.loads(raw_line))
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "schema_version": EVIDENCE_SCHEMA_VERSION,
            "record_count": 0,
            "chain_head": ZERO_HASH,
            "sessions": [],
            "kinds": {},
            "error": str(exc),
        }
    kinds = Counter(str(record.get("kind", "")) for record in records)
    sessions = sorted({str(record.get("session_id")) for record in records if record.get("session_id")})
    return {
        "schema_version": EVIDENCE_SCHEMA_VERSION,
        "record_count": len(records),
        "chain_head": records[-1].get("record_hash") if records else ZERO_HASH,
        "sessions": sessions,
        "kinds": dict(kinds),
        "first_captured_at": records[0].get("captured_at") if records else None,
        "last_captured_at": records[-1].get("captured_at") if records else None,
    }
