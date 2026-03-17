from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Protocol

import psycopg2  # type: ignore[import-untyped]

import paho.mqtt.client as mqtt  # type: ignore[import-untyped]


class McpTool(Protocol):
    """Protocol representing a single MCP tool entry point."""

    def invoke(self, params: Dict[str, Any]) -> Dict[str, Any]:
        ...


@dataclass(slots=True)
class PostgresQueryTool:
    """MCP tool exposing Postgres queries to agents."""

    dsn: str

    def invoke(self, params: Dict[str, Any]) -> Dict[str, Any]:
        sql: str = params.get("sql", "")
        if not sql:
            raise ValueError("Missing 'sql' parameter.")

        with psycopg2.connect(self.dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                if cur.description:
                    columns = [c.name for c in cur.description]
                    rows = cur.fetchall()
                else:
                    columns = []
                    rows = []

        return {"columns": columns, "rows": rows}


@dataclass(slots=True)
class MqttPublishTool:
    """MCP tool that publishes MQTT messages for ESP32 nodes."""

    host: str
    port: int = 1883

    def invoke(self, params: Dict[str, Any]) -> Dict[str, Any]:
        topic: str = params.get("topic", "")
        payload: Dict[str, Any] = params.get("payload", {})
        if not topic:
            raise ValueError("Missing 'topic' parameter.")

        client = mqtt.Client()
        client.connect(self.host, self.port, keepalive=60)
        try:
            client.publish(topic, json.dumps(payload), qos=1)
            client.loop(2.0)
        finally:
            client.disconnect()

        return {"topic": topic, "payload": payload}


__all__ = ["McpTool", "PostgresQueryTool", "MqttPublishTool"]

