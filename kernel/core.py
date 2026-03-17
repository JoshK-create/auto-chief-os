from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Protocol, runtime_checkable


logger = logging.getLogger(__name__)


@runtime_checkable
class Orchestrator(Protocol):
    """
    Abstract interface for the OrchestrAI-style intent router.

    This keeps the kernel decoupled from any specific LLM provider or
    orchestration framework. Production implementations should wrap
    CrewAI, LangGraph, or similar tools.
    """

    async def route_intent(self, namespace: str, intent: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route a high-level natural language intent into one or more
        concrete agent / crew invocations.

        Implementations are responsible for:
        - Parsing the user intent.
        - Selecting the appropriate crew.
        - Executing the crew workflow.

        Returns a structured result payload that can be rendered in the
        UI or forwarded to downstream systems.
        """


@dataclass(slots=True)
class TenantNamespace:
    """
    Logical isolation boundary for one tenant (user, project, or org).

    The namespace is responsible for holding:
    - Configuration
    - Long‑lived agent / crew state
    - Telemetry correlation identifiers
    """

    id: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class ChiefKernel:
    """
    ChiefKernel is the OS entry point for Auto Chief AI.

    Responsibilities:
    - Multi‑tenant namespace management.
    - Intent routing to the Orchestrator layer.
    - Global error handling and observability hooks.
    """

    def __init__(self, orchestrator: Orchestrator) -> None:
        self._orchestrator = orchestrator
        self._namespaces: Dict[str, TenantNamespace] = {}

    # ------------------------------------------------------------------
    # Namespace management
    # ------------------------------------------------------------------
    def get_or_create_namespace(self, tenant_id: str, metadata: Optional[Dict[str, Any]] = None) -> TenantNamespace:
        """
        Ensure a TenantNamespace exists for the given tenant identifier.

        This is the primary multi‑tenancy primitive – every request must
        be associated with exactly one namespace to prevent data leakage.
        """
        if tenant_id in self._namespaces:
            ns = self._namespaces[tenant_id]
            if metadata:
                ns.metadata.update(metadata)
            return ns

        ns = TenantNamespace(id=tenant_id, metadata=metadata or {})
        self._namespaces[tenant_id] = ns
        logger.info("Created new tenant namespace", extra={"tenant_id": tenant_id})
        return ns

    # ------------------------------------------------------------------
    # Intent routing
    # ------------------------------------------------------------------
    async def handle_intent(
        self,
        tenant_id: str,
        intent: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        High‑level OS entry point for user or system intents.

        Example: "Optimize the Smart Farm" or "Self‑heal failed GPU node".
        """
        if not intent or not intent.strip():
            raise ValueError("Intent must be a non‑empty string.")

        namespace = self.get_or_create_namespace(tenant_id)
        effective_context: Dict[str, Any] = {
            "namespace": namespace.id,
            "namespace_metadata": namespace.metadata,
        }
        if context:
            effective_context.update(context)

        logger.info(
            "Routing intent",
            extra={
                "tenant_id": tenant_id,
                "intent_preview": intent[:120],
            },
        )

        try:
            result = await self._orchestrator.route_intent(
                namespace=namespace.id,
                intent=intent,
                context=effective_context,
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception(
                "Kernel failed to route intent",
                extra={
                    "tenant_id": tenant_id,
                    "intent_preview": intent[:120],
                },
            )
            # In production this should integrate with Braintrust / OTEL traces.
            raise RuntimeError("ChiefKernel failed to process intent.") from exc

        return result


__all__ = ["ChiefKernel", "Orchestrator", "TenantNamespace"]

