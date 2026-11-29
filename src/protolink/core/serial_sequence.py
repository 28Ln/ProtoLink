"""Serial send sequence: ordered steps, optional wait-for-response, failure policy.

This is *not* a "timer that fires N times". A sequence is a real ordered list of
steps, each of which may wait for a device response before the next one starts,
and each of which can retry / stop / continue on timeout or error.

The runner is transport-agnostic: the caller supplies ``send`` and an optional
``await_response`` callable plus a clock/scheduler, which keeps it trivially
testable without real hardware.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field

# failure policies per step
RETRY = "retry"          # retry up to ``retries`` then fall through to stop
STOP = "stop"            # stop the whole sequence, keep现场
CONTINUE = "continue"    # skip to the next step


@dataclass(slots=True)
class SequenceStep:
    payload: bytes
    interval_ms: int = 0
    wait_response: bool = False
    response_timeout_ms: int = 500
    failure_policy: str = STOP
    retries: int = 2
    label: str = ""


@dataclass(slots=True)
class SequenceConfig:
    steps: list[SequenceStep] = field(default_factory=list)
    loops: int = 1
    step_interval_ms: int = 0
    default_response_timeout_ms: int = 500
    default_failure_policy: str = STOP


@dataclass(slots=True)
class StepResult:
    index: int
    ok: bool
    attempts: int
    timed_out: bool = False
    error: str | None = None


@dataclass(slots=True)
class SequenceReport:
    executed: list[StepResult] = field(default_factory=list)
    stopped: bool = False
    exhausted: bool = False  # a step failed and the policy stopped the run

    @property
    def ok(self) -> bool:
        return not self.stopped and not self.exhausted


class SequenceRunner:
    """Run a :class:`SequenceConfig` step by step.

    ``send(payload)`` writes a frame. ``await_response(timeout_ms)`` returns
    ``True`` when a response arrived in time (or ``None`` to skip waiting). For
    tests, pass ``sleep=lambda ms: None`` and a deterministic ``await_response``.
    """

    def __init__(
        self,
        *,
        send: Callable[[bytes], None],
        await_response: Callable[[int], bool] | None = None,
        sleep: Callable[[int], None] | None = None,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._send = send
        self._await_response = await_response
        self._sleep = sleep or (lambda ms: time.sleep(ms / 1000.0))
        self._clock = clock or time.monotonic
        self._stopped = False

    def stop(self) -> None:
        self._stopped = True

    @property
    def stopped(self) -> bool:
        return self._stopped

    def run(self, config: SequenceConfig) -> SequenceReport:
        report = SequenceReport()
        if not config.steps:
            return report
        for _loop in range(max(1, config.loops)):
            for index, step in enumerate(config.steps):
                if self._stopped:
                    report.stopped = True
                    return report
                if config.step_interval_ms:
                    self._sleep(config.step_interval_ms)
                if step.interval_ms:
                    self._sleep(step.interval_ms)
                result = self._run_step(index, step, config)
                report.executed.append(result)
                if not result.ok:
                    policy = step.failure_policy or config.default_failure_policy
                    if policy == CONTINUE:
                        continue
                    # STOP and exhausted RETRY both stop the run and keep 现场
                    report.exhausted = True
                    return report
        return report

    def _run_step(self, index: int, step: SequenceStep, config: SequenceConfig) -> StepResult:
        attempts = 0
        max_attempts = (step.retries + 1) if step.failure_policy == RETRY else 1
        last_timed_out = False
        last_error: str | None = None
        while attempts < max_attempts:
            if self._stopped:
                return StepResult(index=index, ok=False, attempts=attempts, error="stopped")
            attempts += 1
            try:
                self._send(step.payload)
            except Exception as exc:  # transport raised
                last_error = str(exc)
                continue
            if not step.wait_response or self._await_response is None:
                return StepResult(index=index, ok=True, attempts=attempts)
            timeout = step.response_timeout_ms or config.default_response_timeout_ms
            try:
                arrived = self._await_response(timeout)
            except Exception as exc:
                last_error = str(exc)
                continue
            if arrived:
                return StepResult(index=index, ok=True, attempts=attempts)
            last_timed_out = True
            last_error = "响应超时"
        return StepResult(
            index=index,
            ok=False,
            attempts=attempts,
            timed_out=last_timed_out,
            error=last_error,
        )


def example_sequence() -> SequenceConfig:
    """Three-step Modbus read/write/read example backing the UI drawer."""
    return SequenceConfig(
        steps=[
            SequenceStep(
                payload=bytes.fromhex("01030000000A"),
                wait_response=True,
                response_timeout_ms=500,
                failure_policy=RETRY,
                label="读保持寄存器",
            ),
            SequenceStep(
                payload=bytes.fromhex("0106000200FF"),
                wait_response=True,
                response_timeout_ms=500,
                failure_policy=STOP,
                label="写单寄存器",
            ),
            SequenceStep(
                payload=bytes.fromhex("010400000001"),
                wait_response=True,
                response_timeout_ms=500,
                failure_policy=CONTINUE,
                label="读输入寄存器",
            ),
        ],
        loops=1,
        step_interval_ms=20,
        default_response_timeout_ms=500,
        default_failure_policy=STOP,
    )
