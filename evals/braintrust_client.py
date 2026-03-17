from __future__ import annotations

import contextlib
import time
from dataclasses import dataclass
from typing import Any, Dict, Iterator, Optional


@dataclass(slots=True)
class TraceMetadata:
    prompt_version: str
    model_id: str
    intent: str
    tenant_id: str


@contextlib.contextmanager
def braintrust_trace(name: str, meta: TraceMetadata) -> Iterator[Dict[str, Any]]:
    """
    Lightweight Braintrust-style trace context manager.

    In production this should integrate with the Braintrust SDK; here we
    simply capture timing and a skeleton event payload that can be
    shipped to the real client later.
    """
    start = time.perf_counter()
    record: Dict[str, Any] = {
        "name": name,
        "prompt_version": meta.prompt_version,
        "model_id": meta.model_id,
        "intent": meta.intent,
        "tenant_id": meta.tenant_id,
        "token_count": None,
        "latency_ms": None,
        "chain_of_thought": None,
        "error": None,
    }
    try:
        yield record
    except Exception as exc:  # noqa: BLE001
        record["error"] = str(exc)
        raise
    finally:
        end = time.perf_counter()
        record["latency_ms"] = (end - start) * 1000.0
        # TODO: send record to Braintrust SDK once wired.


def record_eval_result(
    name: str,
    expected: str,
    actual: str,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Placeholder for adding an entry to the golden dataset.

    This function will later delegate to the official Braintrust
    evaluation client.
    """
    _ = (name, expected, actual, metadata)
    # TODO: implement Braintrust eval push.


__all__ = ["TraceMetadata", "braintrust_trace", "record_eval_result"]

