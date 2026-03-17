from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Mapping, Protocol


@dataclass(slots=True)
class CrewContext:
    """Execution context shared by all crews."""

    tenant_id: str
    namespace: str
    intent: str
    extra: Mapping[str, Any]


@dataclass(slots=True)
class CrewResult:
    """Normalized result envelope returned by every crew."""

    ok: bool
    summary: str
    data: Dict[str, Any]


class BaseCrew(Protocol):
    """Common interface implemented by all system crews."""

    name: str

    async def kickoff(self, context: CrewContext) -> CrewResult:
        """
        High-level entry point for a crew task.

        Implementations should:
        - Validate the context.
        - Coordinate any sub-agents / tools.
        - Return a normalized CrewResult.
        """

