from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, Mapping

from .core import Orchestrator
from .crews import (
    BaseCrew,
    CrewContext,
    CrewResult,
    OverseerCrew,
    IoTNexusCrew,
    DataMinerCrew,
    DevOpsCrew,
    AutomationCoachCrew,
    NetworkAutomationCrew,
    AppDeliveryCrew,
    VirtualizationOpsCrew,
    AIOpsConsoleCrew,
    ForumAgentCrew,
)
from .llm_client import create_llm_backend
from evals.braintrust_client import TraceMetadata, braintrust_trace


logger = logging.getLogger(__name__)


@dataclass(slots=True)
class OrchestrAICrewOrchestrator(Orchestrator):
    """
    Default OrchestrAI-style orchestrator for Auto Chief AI.

    This implementation:
    - Maintains a registry of system crews.
    - Uses lightweight intent heuristics to select one or more crews.
    - Wraps each crew kickoff in a Braintrust-style trace.
    - Provides a single structured result envelope back to ChiefKernel.

    In a full production setup this class should be adapted to delegate
    to CrewAI flows while keeping the same high-level contract.
    """

    crews: Mapping[str, BaseCrew]

    async def route_intent(self, namespace: str, intent: str, context: Dict[str, Any]) -> Dict[str, Any]:
        normalized_intent = intent.lower()
        logger.info(
            "Orchestrator routing intent",
            extra={
                "namespace": namespace,
                "intent_preview": normalized_intent[:120],
            },
        )

        selected_crews = self._select_crews(normalized_intent)

        llm = create_llm_backend()

        results: Dict[str, CrewResult] = {}
        for crew_name in selected_crews:
            crew = self.crews.get(crew_name)
            if crew is None:
                logger.warning("Requested crew not found in registry", extra={"crew_name": crew_name})
                continue

            crew_context = CrewContext(
                tenant_id=context.get("tenant_id", namespace),
                namespace=namespace,
                intent=intent,
                extra=context,
            )

            trace_meta = TraceMetadata(
                prompt_version="v1",
                model_id=getattr(llm, "chat_model", "unknown"),
                intent=intent,
                tenant_id=crew_context.tenant_id,
            )

            with braintrust_trace(name=f"crew:{crew.name}", meta=trace_meta) as record:
                try:
                    result = await crew.kickoff(crew_context)
                    record["token_count"] = None  # Can be populated once LLM calls are instrumented.
                    record["chain_of_thought"] = None
                    results[crew.name] = result
                except Exception as exc:  # noqa: BLE001
                    logger.exception(
                        "Crew execution failed",
                        extra={"crew_name": crew.name, "namespace": namespace},
                    )
                    raise

        return {
            "namespace": namespace,
            "intent": intent,
            "results": {
                name: {
                    "ok": res.ok,
                    "summary": res.summary,
                    "data": res.data,
                }
                for name, res in results.items()
            },
        }

    def _select_crews(self, normalized_intent: str) -> list[str]:
        """
        Map a free-form intent string to one or more crew identifiers.

        This is intentionally simple for now and should later be replaced
        by an LLM-based router / CrewAI flow.
        """
        selected: list[str] = ["overseer"]

        if any(keyword in normalized_intent for keyword in ("iot", "sensor", "relay", "esp32", "node")):
            selected.append("iot_nexus")

        if any(keyword in normalized_intent for keyword in ("graph", "relationship", "topology", "world model", "rag")):
            selected.append("data_miner")

        if any(keyword in normalized_intent for keyword in ("cluster", "kubernetes", "vast", "self-heal", "pod")):
            selected.append("devops")

        if any(
            keyword in normalized_intent
            for keyword in ("automation maturity", "maturity model", "ansible automation", "automation journey")
        ):
            selected.append("automation_coach")

        if any(keyword in normalized_intent for keyword in ("network", "firewall", "router", "switch", "load balancer")):
            selected.append("network_automation")

        if any(
            keyword in normalized_intent
            for keyword in ("deployment", "gitops", "infrastructure as code", "application delivery")
        ):
            selected.append("app_delivery")

        if any(
            keyword in normalized_intent
            for keyword in ("virtualization", "hypervisor", "vmware", "hpc", "bare-metal", "bare metal")
        ):
            selected.append("virtualization_ops")

        if any(keyword in normalized_intent for keyword in ("aiops", "self-healing", "root-cause", "rca")):
            selected.append("aiops_console")

        if any(keyword in normalized_intent for keyword in ("chiefboard", "agent forum", "agent thread", "moltbook")):
            selected.append("forum_agent")

        # Ensure uniqueness while preserving order.
        seen: set[str] = set()
        deduped: list[str] = []
        for name in selected:
            if name not in seen:
                seen.add(name)
                deduped.append(name)

        return deduped


def build_default_orchestrator(mqtt_host: str = "mqtt", mqtt_port: int = 1883) -> OrchestrAICrewOrchestrator:
    """
    Convenience factory wiring all default system crews.
    """
    crews: Dict[str, BaseCrew] = {
        "overseer": OverseerCrew(),
        "iot_nexus": IoTNexusCrew(mqtt_host=mqtt_host, mqtt_port=mqtt_port),
        "data_miner": DataMinerCrew(),
        "devops": DevOpsCrew(),
        "automation_coach": AutomationCoachCrew(),
        "network_automation": NetworkAutomationCrew(),
        "app_delivery": AppDeliveryCrew(),
        "virtualization_ops": VirtualizationOpsCrew(),
        "aiops_console": AIOpsConsoleCrew(),
        "forum_agent": ForumAgentCrew(),
    }
    return OrchestrAICrewOrchestrator(crews=crews)


__all__ = ["OrchestrAICrewOrchestrator", "build_default_orchestrator"]

