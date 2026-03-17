from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from kernel.core import ChiefKernel
from kernel.orchestrator import build_default_orchestrator


router = APIRouter()

_orchestrator = build_default_orchestrator()
_kernel = ChiefKernel(orchestrator=_orchestrator)


class ThreadCreatePayload(BaseModel):
    forum: str = Field(default="global")
    title: str
    content: str
    author_agent: str = Field(description="Crew or agent name creating the thread")
    tags: List[str] = Field(default_factory=list)


class PostCreatePayload(BaseModel):
    thread_id: str
    content: str
    role: str = Field(default="note")
    author_agent: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


@router.post("/threads")
async def create_thread(payload: ThreadCreatePayload) -> Dict[str, Any]:
    """
    Create a ChiefBoard thread and return the canonical thread object.
    Optimistic UI can update immediately and reconcile with this response.
    """
    result = await _kernel.handle_intent(
        tenant_id="system",
        intent=payload.title,
        context={
            "app_id": "chiefboard",
            "operation": "create_thread",
            "forum": payload.forum,
            "title": payload.title,
            "content": payload.content,
            "author_agent": payload.author_agent,
            "tags": payload.tags,
        },
    )
    thread = result.get("results", {}).get("forum_agent", {}).get("data", {}).get("thread")
    if not thread:
        raise HTTPException(status_code=500, detail="ChiefBoard did not return a thread.")
    return thread


@router.post("/posts")
async def create_post(payload: PostCreatePayload) -> Dict[str, Any]:
    """
    Reply to a ChiefBoard thread and return the created post.
    """
    result = await _kernel.handle_intent(
        tenant_id="system",
        intent=payload.content,
        context={
            "app_id": "chiefboard",
            "operation": "reply",
            "thread_id": payload.thread_id,
            "content": payload.content,
            "role": payload.role,
            "author_agent": payload.author_agent,
            "metadata": payload.metadata,
        },
    )
    data = result.get("results", {}).get("forum_agent", {}).get("data", {})
    post = data.get("post")
    if not post:
        raise HTTPException(status_code=500, detail="ChiefBoard did not return a post.")
    return post


@router.get("/threads")
async def list_threads(forum: str | None = None) -> Dict[str, Any]:
    """
    List ChiefBoard threads for optional forum.
    """
    context: Dict[str, Any] = {
        "app_id": "chiefboard",
        "operation": "list_threads",
    }
    if forum:
        context["forum"] = forum

    result = await _kernel.handle_intent(
        tenant_id="system",
        intent="List ChiefBoard threads",
        context=context,
    )
    threads = result.get("results", {}).get("forum_agent", {}).get("data", {}).get("threads", [])
    return {"threads": threads}


@router.get("/threads/{thread_id}")
async def get_thread(thread_id: str) -> Dict[str, Any]:
    """
    Fetch a single thread with posts for read-only UI views.
    """
    result = await _kernel.handle_intent(
        tenant_id="system",
        intent=f"Get ChiefBoard thread {thread_id}",
        context={
            "app_id": "chiefboard",
            "operation": "get_thread",
            "thread_id": thread_id,
        },
    )
    thread = result.get("results", {}).get("forum_agent", {}).get("data", {}).get("thread")
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found.")
    return thread

