from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any, Dict

import paho.mqtt.client as mqtt  # type: ignore[import-untyped]

from .base import BaseCrew, CrewContext, CrewResult

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class IoTNexusCrew(BaseCrew):
    """
    IoT-Nexus Crew: translates natural language into MQTT payloads for
    the ESP32 fleet.
    """

    mqtt_host: str
    mqtt_port: int = 1883
    name: str = "iot_nexus"

    def _build_client(self) -> mqtt.Client:
        client = mqtt.Client()
        client.connect(self.mqtt_host, self.mqtt_port, keepalive=60)
        return client

    async def kickoff(self, context: CrewContext) -> CrewResult:
        logger.info(
            "IoTNexusCrew kickoff",
            extra={"tenant_id": context.tenant_id, "intent": context.intent},
        )

        # NOTE: This is a thin placeholder. In the full system, an LLM
        # agent would parse context.intent into a structured command.
        command = {
            "node_id": context.extra.get("node_id", "Node_1"),
            "action": "set_relay",
            "relay_channel": 1,
            "state": "on",
            "reason": context.intent,
        }

        topic = f"autochief/{context.namespace}/commands"
        payload = json.dumps(command)

        client = self._build_client()
        try:
            client.publish(topic, payload, qos=1)
            client.loop(2.0)
        finally:
            client.disconnect()

        return CrewResult(
            ok=True,
            summary=f"Published IoT command to topic '{topic}'.",
            data={"topic": topic, "payload": command},
        )

