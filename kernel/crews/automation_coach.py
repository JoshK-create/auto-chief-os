from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Literal, TypedDict

from .base import BaseCrew, CrewContext, CrewResult


logger = logging.getLogger(__name__)

AutomationStage = Literal["aware", "standardized", "proactive", "institutionalized", "optimized"]


class StageAssessment(TypedDict):
    stage: AutomationStage
    rationale: str


class StageActionPlan(TypedDict):
    from_stage: AutomationStage
    to_stage: AutomationStage
    outcomes: List[str]
    key_activities: List[str]
    metrics: List[str]


@dataclass(slots=True)
class AutomationCoachCrew(BaseCrew):
    """
    AutomationCoachCrew: guides organizations through the 5 stages of
    automation maturity (aware → optimized).

    This crew interprets high-level intents such as "assess our
    automation maturity" or "help us reach stage 3" and returns a
    structured assessment plus a step-by-step roadmap.

    In a future iteration, this crew can delegate deeper reasoning to
    an LLM via vLLM, but it already provides a deterministic scaffold
    suitable for UI dashboards and Braintrust evals.
    """

    name: str = "automation_coach"

    async def kickoff(self, context: CrewContext) -> CrewResult:
        logger.info(
            "AutomationCoachCrew kickoff",
            extra={"tenant_id": context.tenant_id, "intent": context.intent},
        )

        current_stage_hint = (context.extra.get("current_stage") or "").strip().lower()
        assessment = self._assess_stage_from_hint(current_stage_hint)
        roadmap = self._build_stage_roadmap(assessment["stage"])

        summary = (
            f"Assessed automation maturity as '{assessment['stage']}' and generated "
            f"a roadmap toward '{roadmap['to_stage']}'."
        )

        return CrewResult(
            ok=True,
            summary=summary,
            data={
                "assessment": assessment,
                "roadmap": roadmap,
            },
        )

    def _assess_stage_from_hint(self, hint: str) -> StageAssessment:
        if "stage 5" in hint or "optimized" in hint:
            stage: AutomationStage = "optimized"
            rationale = "Hint indicates the organization already targets or claims stage 5 (optimized)."
        elif "stage 4" in hint or "institutionalized" in hint:
            stage = "institutionalized"
            rationale = "Hint suggests cross-functional orchestration and an established automation culture."
        elif "stage 3" in hint or "proactive" in hint:
            stage = "proactive"
            rationale = "Hint references planned automation with standards and a defined strategy."
        elif "stage 2" in hint or "standardized" in hint:
            stage = "standardized"
            rationale = "Hint suggests team-centric, reactive automation with some shared content."
        elif hint:
            stage = "aware"
            rationale = "Hint is present but does not clearly match stages 2-5; defaulting to stage 1 (aware)."
        else:
            stage = "aware"
            rationale = "No explicit stage hint provided; defaulting to stage 1 (aware) for conservative planning."

        return StageAssessment(stage=stage, rationale=rationale)

    def _build_stage_roadmap(self, current: AutomationStage) -> StageActionPlan:
        order: List[AutomationStage] = ["aware", "standardized", "proactive", "institutionalized", "optimized"]
        idx = order.index(current)
        target = order[min(idx + 1, len(order) - 1)]

        if current == "aware":
            outcomes = [
                "Team-level quick wins with simple, repeatable automation.",
                "Initial shared playbooks and reduced manual toil for common tasks.",
            ]
            key_activities = [
                "Identify 3-5 repetitive tasks per team and automate them using a common platform.",
                "Consolidate overlapping automation tools where possible.",
                "Create a lightweight internal documentation page for basic playbooks and how to run them.",
            ]
            metrics = [
                "Number of tasks run via automation per week.",
                "Time saved per task compared to manual execution.",
            ]
        elif current == "standardized":
            outcomes = [
                "Shared automation standards and governance across teams.",
                "A functioning automation community of practice (CoP).",
            ]
            key_activities = [
                "Launch an automation CoP with champions from networking, cloud, and operations.",
                "Define coding standards, review process, and a central content repository.",
                "Introduce basic access controls and audit logging for automation runs.",
            ]
            metrics = [
                "Number of contributors to shared automation repositories.",
                "Percentage of changes executed via approved playbooks.",
            ]
        elif current == "proactive":
            outcomes = [
                "Cross-functional orchestrated workflows instead of siloed scripts.",
                "Automation strategy aligned with key business objectives.",
            ]
            key_activities = [
                "Design 2-3 end-to-end workflows that span multiple domains (e.g., app + infra + network).",
                "Integrate automation with ticketing/ITSM for event-triggered runs.",
                "Harden security: role-based access, approvals, and change windows.",
            ]
            metrics = [
                "Mean time to resolve (MTTR) for incidents involving automation.",
                "Share of incidents where automation handled remediation steps.",
            ]
        elif current == "institutionalized":
            outcomes = [
                "Organization-wide automation-first culture.",
                "Event-driven and policy-as-code enforcement in production.",
            ]
            key_activities = [
                "Expand event-driven automation for health checks and remediations.",
                "Codify policies as code and integrate with CI/CD and deployment gates.",
                "Provide self-service automation catalogs to internal teams.",
            ]
            metrics = [
                "Percentage of policy checks enforced automatically before changes.",
                "Number of self-service automation runs per month.",
            ]
        else:  # optimized
            outcomes = [
                "Self-healing infrastructure with AI-assisted decision making.",
                "Continuous optimization of cost, risk, and performance.",
            ]
            key_activities = [
                "Integrate AI/ML signals (AIOps) with event-driven automation.",
                "Perform periodic audits to identify redundant tools and flows.",
                "Expand fully automated workflows with no human intervention where safe.",
            ]
            metrics = [
                "Number of incidents auto-resolved without manual intervention.",
                "Hours of staff time reclaimed and reallocated to strategic work.",
            ]

        return StageActionPlan(
            from_stage=current,
            to_stage=target,
            outcomes=outcomes,
            key_activities=key_activities,
            metrics=metrics,
        )


