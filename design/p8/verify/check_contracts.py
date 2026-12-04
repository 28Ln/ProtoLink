"""Validate ProtoLink normative UI contracts (V2).

The contract is authored from design intent. This lint refuses the V1 failure
mode: a contract that is really a production snapshot, a contract with no
prototype node, a state with neither fixture nor explicit ``todo``, or a
contract that hard-codes colors instead of citing tokens.

Run:
  .\\.venv\\Scripts\\python.exe design/p8/verify/check_contracts.py
  .\\.venv\\Scripts\\python.exe design/p8/verify/check_contracts.py --contract serial_studio
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
CONTRACTS = ROOT / "design" / "p8" / "contracts" / "normative"
SCHEMA = CONTRACTS / "schema" / "page.schema.json"
TOKENS = ROOT / "src" / "protolink" / "ui" / "assets" / "set-a" / "tokens.json"
FIXTURES = ROOT / "design" / "p8" / "fixtures"
REFERENCE = ROOT / "design" / "p8" / "reference"
OUT = ROOT / "dist" / "verify" / "contracts" / "lint.json"


def _type_ok(value: Any, declared: str | list[str]) -> bool:
    types = [declared] if isinstance(declared, str) else declared
    for name in types:
        if name == "object" and isinstance(value, dict):
            return True
        if name == "array" and isinstance(value, list):
            return True
        if name == "string" and isinstance(value, str):
            return True
        if name == "integer" and isinstance(value, int) and not isinstance(value, bool):
            return True
        if name == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
            return True
        if name == "boolean" and isinstance(value, bool):
            return True
        if name == "null" and value is None:
            return True
    return False


def validate(instance: Any, schema: dict, path: str = "$") -> list[str]:
    """Small JSON-Schema subset used by the checked-in page schema."""
    errors: list[str] = []
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: expected one of {schema['enum']}, got {instance!r}")
    if "type" in schema and not _type_ok(instance, schema["type"]):
        errors.append(f"{path}: expected type {schema['type']}, got {type(instance).__name__}")
        return errors
    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < int(schema["minLength"]):
            errors.append(f"{path}: shorter than minLength {schema['minLength']}")
        if "pattern" in schema and re.search(str(schema["pattern"]), instance) is None:
            errors.append(f"{path}: does not match pattern {schema['pattern']}")
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: below minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: above maximum {schema['maximum']}")
        if "exclusiveMinimum" in schema and instance <= schema["exclusiveMinimum"]:
            errors.append(f"{path}: not above exclusiveMinimum {schema['exclusiveMinimum']}")
    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < int(schema["minItems"]):
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if "maxItems" in schema and len(instance) > int(schema["maxItems"]):
            errors.append(f"{path}: more than maxItems {schema['maxItems']}")
        prefix = schema.get("prefixItems", [])
        for index, item_schema in enumerate(prefix):
            if index < len(instance):
                errors.extend(validate(instance[index], item_schema, f"{path}[{index}]"))
        if "items" in schema:
            start = len(prefix)
            for index, item in enumerate(instance[start:], start=start):
                errors.extend(validate(item, schema["items"], f"{path}[{index}]"))
    if isinstance(instance, dict):
        props = schema.get("properties", {})
        required = schema.get("required", [])
        for key in required:
            if key not in instance:
                errors.append(f"{path}: missing required key {key!r}")
        if "minProperties" in schema and len(instance) < int(schema["minProperties"]):
            errors.append(f"{path}: fewer than minProperties {schema['minProperties']}")
        additional = schema.get("additionalProperties", True)
        for key, value in instance.items():
            if key in props:
                errors.extend(validate(value, props[key], f"{path}.{key}"))
            elif additional is False:
                errors.append(f"{path}: unexpected key {key!r}")
            elif isinstance(additional, dict):
                errors.extend(validate(value, additional, f"{path}.{key}"))
    return errors


def _walk_keys(value: Any) -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            found.append(str(key))
            found.extend(_walk_keys(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(_walk_keys(child))
    return found


def _sha_check(doc: dict, path: Path) -> list[str]:
    errors: list[str] = []
    declared = str(doc.get("sha256") or "")
    body = {key: value for key, value in doc.items() if key != "sha256"}
    canonical = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    import hashlib

    actual = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if not declared:
        errors.append(f"{path.name}: missing sha256")
    elif declared != actual:
        errors.append(f"{path.name}: sha256 mismatch ({declared[:12]} != {actual[:12]})")
    return errors


def lint_one(contract_path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    contract = yaml.safe_load(contract_path.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    errors.extend(validate(contract, schema, "$"))

    keys = _walk_keys(contract)
    forbidden = sorted({key for key in keys if key in {"generated_at", "source_commit"}})
    if forbidden:
        errors.append(f"forbidden production-snapshot keys: {forbidden}")
    hex_hits = sorted(set(re.findall(r"#[0-9a-fA-F]{3,8}\b", contract_path.read_text(encoding="utf-8"))))
    if hex_hits:
        errors.append(f"bare hex colors are forbidden: {hex_hits[:6]}")

    pages = [contract.get("page")]
    regions = contract.get("regions", [])
    region_ids = [str(region.get("id")) for region in regions]
    if len(region_ids) != len(set(region_ids)):
        errors.append("duplicate region id")
    if [str(item) for item in contract.get("order", [])] != region_ids:
        errors.append("order[] must list every region id in render order")
    if len(contract.get("order", [])) != len(set(contract.get("order", []))):
        errors.append("duplicate id in order[]")

    components = contract.get("components", {})
    reference_doc = None
    reference_path = REFERENCE / str(contract.get("page")) / "1440x900.json"
    if reference_path.exists():
        reference_doc = json.loads(reference_path.read_text(encoding="utf-8"))
        if reference_doc.get("viewport") != {"width": 1440, "height": 900, "dpr": 1}:
            errors.append(f"{reference_path.name}: viewport is not 1440x900@1")
        errors.extend(_sha_check(reference_doc, reference_path))
    else:
        warnings.append(f"no reference at {reference_path.relative_to(ROOT)}")

    node_ids = {node.get("node_id") for node in (reference_doc or {}).get("nodes", [])}
    for region in regions:
        rid = region.get("id")
        status = region.get("status")
        component = region.get("component")
        prototype_node = region.get("prototype_node")
        if component not in components:
            errors.append(f"region {rid}: component {component!r} is not declared in components")
        if not region.get("object_name") and status != "product_gap":
            errors.append(f"region {rid}: implemented/partial region needs object_name")
        if status == "product_gap" and not region.get("gap"):
            errors.append(f"region {rid}: product_gap needs a gap reason")
        if reference_doc is not None and prototype_node not in node_ids:
            errors.append(f"region {rid}: prototype_node {prototype_node!r} not in reference")
        if region.get("required") and status == "product_gap":
            warnings.append(f"required region {rid} is currently a product_gap")

    token_data = json.loads(TOKENS.read_text(encoding="utf-8"))
    color_names = set(token_data.get("dark", {})) & set(token_data.get("light", {}))
    for component_name, component in components.items():
        for ref in component.get("token_refs", []):
            if not isinstance(ref, str):
                errors.append(f"component {component_name}: token_ref must be a string")
                continue
            if ref.startswith("color.") and ref.split(".", 1)[1] not in color_names:
                errors.append(f"component {component_name}: unknown color token {ref}")
            if not (ref.startswith("color.") or ref.startswith("type.")):
                errors.append(f"component {component_name}: unsupported token namespace {ref}")

    fixtures = contract.get("fixtures", {})
    for name in fixtures.values():
        if not (FIXTURES / f"{name}.json").exists():
            errors.append(f"fixture {name!r} declared but file is missing")
    for state_name, state in contract.get("states", {}).items():
        fixture = state.get("fixture")
        if state.get("status") == "designed":
            if not fixture:
                errors.append(f"state {state_name}: designed state needs a fixture")
            elif not (FIXTURES / f"{fixture}.json").exists():
                errors.append(f"state {state_name}: fixture {fixture!r} missing")
        elif state.get("status") == "todo" and fixture:
            warnings.append(f"state {state_name}: todo state already has fixture {fixture!r}")
    action_ids = [str(action.get("id")) for action in contract.get("actions", [])]
    if len(action_ids) != len(set(action_ids)):
        errors.append("duplicate action id")
    for action in contract.get("actions", []):
        if not action.get("trigger") or not action.get("result"):
            errors.append(f"action {action.get('id')}: trigger and result are required")

    fixture_path = FIXTURES / f"{contract.get('page')}.normal.json"
    if fixture_path.exists():
        fixture_doc = json.loads(fixture_path.read_text(encoding="utf-8"))
        errors.extend(_sha_check(fixture_doc, fixture_path))
        if reference_doc is not None and fixture_doc.get("reference_sha256") != reference_doc.get("sha256"):
            errors.append(f"{fixture_path.name}: reference_sha256 does not match reference")
        if len(fixture_doc.get("receive", {}).get("rows", [])) != 6:
            errors.append(f"{fixture_path.name}: expected 6 receive rows")
        if len(fixture_doc.get("send_history", {}).get("rows", [])) != 4:
            errors.append(f"{fixture_path.name}: expected 4 send-history rows")

    return {
        "contract": contract_path.name,
        "page": contract.get("page"),
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "regions": len(regions),
        "states": len(contract.get("states", {})),
        "actions": len(contract.get("actions", [])),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--contract", help="contract stem, default all normative/*.yaml")
    args = parser.parse_args()

    if args.contract:
        paths = [CONTRACTS / f"{args.contract}.yaml"]
    else:
        paths = sorted(CONTRACTS.glob("*.yaml"))
    if not paths:
        raise SystemExit("no normative contracts found")

    results = []
    for path in paths:
        if not path.exists():
            raise SystemExit(f"contract not found: {path}")
        result = lint_one(path)
        results.append(result)
        print(f"{'PASS' if result['ok'] else 'FAIL'} {path.name}: "
              f"regions={result['regions']} states={result['states']} actions={result['actions']}")
        for error in result["errors"]:
            print(f"  ERROR {error}")
        for warning in result["warnings"]:
            print(f"  WARN  {warning}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "ok": all(item["ok"] for item in results),
                "contracts": results,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"lint: {'PASS' if all(item['ok'] for item in results) else 'FAIL'} -> {OUT.relative_to(ROOT)}")
    return 0 if all(item["ok"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
