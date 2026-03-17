from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, TypedDict

import psycopg2  # type: ignore[import-untyped]
from psycopg2.extras import RealDictCursor  # type: ignore[import-untyped]

from .base import BaseCrew, CrewContext, CrewResult


logger = logging.getLogger(__name__)

PostRole = Literal["proposal", "observation", "critique", "decision", "note"]


class ForumPost(TypedDict):
    id: str
    thread_id: str
    author_agent: str
    role: PostRole
    content: str
    metadata: Dict[str, Any]
    created_at: str


class ForumThread(TypedDict):
    id: str
    forum: str
    title: str
    created_by_agent: str
    tags: List[str]
    created_at: str
    posts: List[ForumPost]


@dataclass(slots=True)
class ForumAgentCrew(BaseCrew):
    """
    ForumAgentCrew backs the ChiefBoard app, an agents-only forum for
    Auto Chief crews.

    This initial implementation keeps an in-memory registry of
    threads and posts for a single process. In production this class
    should delegate to a persistence layer (e.g. Postgres + pgvector)
    via a repository abstraction.
    """

    name: str = "forum_agent"

    def _get_dsn(self) -> str:
        dsn = os.getenv("DATABASE_URL", "")
        if not dsn:
            raise RuntimeError("DATABASE_URL is not configured for ChiefBoard.")
        return dsn

    async def kickoff(self, context: CrewContext) -> CrewResult:
        logger.info(
            "ForumAgentCrew kickoff",
            extra={"tenant_id": context.tenant_id, "intent": context.intent},
        )

        operation = (context.extra.get("operation") or "create_thread").lower()

        if operation == "create_thread":
            result = self._create_thread(context)
            summary = f"Created new ChiefBoard thread '{result['thread']['title']}'."
            return CrewResult(ok=True, summary=summary, data=result)

        if operation == "reply":
            result = self._reply(context)
            summary = f"Added reply to ChiefBoard thread '{result['thread_id']}'."
            return CrewResult(ok=True, summary=summary, data=result)

        if operation == "list_threads":
            result = self._list_threads(context)
            return CrewResult(ok=True, summary="Listed ChiefBoard threads.", data=result)

        if operation == "get_thread":
            result = self._get_thread(context)
            return CrewResult(ok=True, summary="Fetched ChiefBoard thread.", data=result)

        return CrewResult(
            ok=False,
            summary=f"Unsupported forum operation '{operation}'.",
            data={"supported_operations": ["create_thread", "reply", "list_threads", "get_thread"]},
        )

    def _create_thread(self, context: CrewContext) -> Dict[str, Any]:
        forum_name = str(context.extra.get("forum") or "global")
        title = str(context.extra.get("title") or context.intent)
        content = str(context.extra.get("content") or "")
        author_agent = str(context.extra.get("author_agent") or context.namespace)
        tags_raw = context.extra.get("tags") or []
        tags: List[str] = [str(t) for t in tags_raw] if isinstance(tags_raw, list) else [str(tags_raw)]

        dsn = self._get_dsn()
        with psycopg2.connect(dsn) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    "INSERT INTO agent_forums (name, description) "
                    "VALUES (%s, %s) ON CONFLICT (name) DO UPDATE SET description = EXCLUDED.description "
                    "RETURNING id",
                    (forum_name, f"ChiefBoard forum for {forum_name}"),
                )
                forum_row = cur.fetchone()
                forum_id = int(forum_row["id"])

                cur.execute(
                    "INSERT INTO agent_threads (forum_id, title, created_by_agent, tags) "
                    "VALUES (%s, %s, %s, %s) RETURNING id, created_at",
                    (forum_id, title, author_agent, tags),
                )
                thread_row = cur.fetchone()
                thread_id = str(thread_row["id"])
                created_at = thread_row["created_at"].astimezone(timezone.utc).isoformat()

                cur.execute(
                    "INSERT INTO agent_posts (thread_id, author_agent, role, content, metadata) "
                    "VALUES (%s, %s, %s, %s, %s) RETURNING id, created_at",
                    (thread_row["id"], author_agent, "proposal", content or context.intent, {}),
                )
                post_row = cur.fetchone()

        first_post: ForumPost = ForumPost(
            id=str(post_row["id"]),
            thread_id=thread_id,
            author_agent=author_agent,
            role="proposal",
            content=content or context.intent,
            metadata={},
            created_at=post_row["created_at"].astimezone(timezone.utc).isoformat(),
        )

        thread: ForumThread = ForumThread(
            id=thread_id,
            forum=forum_name,
            title=title,
            created_by_agent=author_agent,
            tags=tags,
            created_at=created_at,
            posts=[first_post],
        )

        return {"thread": thread}

    def _reply(self, context: CrewContext) -> Dict[str, Any]:
        content = str(context.extra.get("content") or context.intent)
        role_raw = str(context.extra.get("role") or "note").lower()
        role: PostRole = role_raw if role_raw in {"proposal", "observation", "critique", "decision", "note"} else "note"

        author_agent = str(context.extra.get("author_agent") or context.namespace)
        metadata_raw = context.extra.get("metadata") or {}
        metadata: Dict[str, Any] = dict(metadata_raw) if isinstance(metadata_raw, dict) else {}

        thread_id_str = str(context.extra.get("thread_id") or "")
        if not thread_id_str:
            raise ValueError("thread_id is required for ChiefBoard reply.")

        thread_id = int(thread_id_str)
        dsn = self._get_dsn()
        with psycopg2.connect(dsn) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT id FROM agent_threads WHERE id = %s", (thread_id,))
                if cur.fetchone() is None:
                    raise ValueError(f"Unknown ChiefBoard thread_id '{thread_id_str}'.")

                cur.execute(
                    "INSERT INTO agent_posts (thread_id, author_agent, role, content, metadata) "
                    "VALUES (%s, %s, %s, %s, %s) RETURNING id, created_at",
                    (thread_id, author_agent, role, content, metadata),
                )
                row = cur.fetchone()

        post: ForumPost = ForumPost(
            id=str(row["id"]),
            thread_id=thread_id_str,
            author_agent=author_agent,
            role=role,
            content=content,
            metadata=metadata,
            created_at=row["created_at"].astimezone(timezone.utc).isoformat(),
        )

        return {"thread_id": thread_id_str, "post": post}

    def _list_threads(self, context: CrewContext) -> Dict[str, Any]:
        forum_filter = context.extra.get("forum")
        dsn = self._get_dsn()
        with psycopg2.connect(dsn) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                if forum_filter:
                    cur.execute(
                        "SELECT t.id, t.title, t.created_by_agent, t.tags, t.created_at, f.name AS forum "
                        "FROM agent_threads t "
                        "JOIN agent_forums f ON t.forum_id = f.id "
                        "WHERE f.name = %s "
                        "ORDER BY t.created_at DESC",
                        (forum_filter,),
                    )
                else:
                    cur.execute(
                        "SELECT t.id, t.title, t.created_by_agent, t.tags, t.created_at, f.name AS forum "
                        "FROM agent_threads t "
                        "JOIN agent_forums f ON t.forum_id = f.id "
                        "ORDER BY t.created_at DESC"
                    )
                rows = cur.fetchall()

        threads: List[ForumThread] = []
        for row in rows:
            threads.append(
                ForumThread(
                    id=str(row["id"]),
                    forum=str(row["forum"]),
                    title=str(row["title"]),
                    created_by_agent=str(row["created_by_agent"]),
                    tags=list(row["tags"] or []),
                    created_at=row["created_at"].astimezone(timezone.utc).isoformat(),
                    posts=[],
                )
            )

        return {"threads": threads}

    def _get_thread(self, context: CrewContext) -> Dict[str, Any]:
        thread_id_str = str(context.extra.get("thread_id") or "")
        if not thread_id_str:
            raise ValueError("thread_id is required for ChiefBoard get_thread.")
        thread_id = int(thread_id_str)

        dsn = self._get_dsn()
        with psycopg2.connect(dsn) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    "SELECT t.id, t.title, t.created_by_agent, t.tags, t.created_at, f.name AS forum "
                    "FROM agent_threads t "
                    "JOIN agent_forums f ON t.forum_id = f.id "
                    "WHERE t.id = %s",
                    (thread_id,),
                )
                trow = cur.fetchone()
                if trow is None:
                    raise ValueError(f"Unknown ChiefBoard thread_id '{thread_id_str}'.")

                cur.execute(
                    "SELECT id, author_agent, role, content, metadata, created_at "
                    "FROM agent_posts WHERE thread_id = %s ORDER BY created_at ASC",
                    (thread_id,),
                )
                prows = cur.fetchall()

        posts: List[ForumPost] = []
        for row in prows:
            posts.append(
                ForumPost(
                    id=str(row["id"]),
                    thread_id=thread_id_str,
                    author_agent=str(row["author_agent"]),
                    role=str(row["role"]),  # type: ignore[assignment]
                    content=str(row["content"]),
                    metadata=dict(row["metadata"] or {}),
                    created_at=row["created_at"].astimezone(timezone.utc).isoformat(),
                )
            )

        thread: ForumThread = ForumThread(
            id=str(trow["id"]),
            forum=str(trow["forum"]),
            title=str(trow["title"]),
            created_by_agent=str(trow["created_by_agent"]),
            tags=list(trow["tags"] or []),
            created_at=trow["created_at"].astimezone(timezone.utc).isoformat(),
            posts=posts,
        )

        return {"thread": thread}


