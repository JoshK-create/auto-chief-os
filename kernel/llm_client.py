from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import os

from openai import AsyncOpenAI


@dataclass(slots=True)
class VllmClient:
    """
    Thin wrapper around a vLLM server exposing an OpenAI-compatible API.

    This client is responsible for:
    - Chat-style completions (assistant / intent)
    - Config / code generation
    - Embeddings

    It uses environment variables configured in .env / docker-compose:
    - LLM_BACKEND
    - VLLM_BASE_URL
    - VLLM_API_KEY
    - VLLM_CHAT_MODEL
    - VLLM_CONFIG_MODEL
    - VLLM_EMBED_MODEL
    """

    base_url: str
    api_key: str
    chat_model: str
    config_model: str
    embed_model: str
    reasoning_model: str
    coder_model: str
    vision_model: str
    ops_model: str

    def __post_init__(self) -> None:
        self._client = AsyncOpenAI(
            base_url=self.base_url,
            api_key=self.api_key,
        )

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 1024,
        stream: bool = False,
        model_override: Optional[str] = None,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """
        High-level chat API used for assistant-style interactions.
        """
        params: Dict[str, Any] = {
            "model": model_override or self.chat_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if extra_params:
            params.update(extra_params)

        if stream:
            # Caller is expected to iterate over the returned async iterator.
            return self._client.chat.completions.create(stream=True, **params)

        return await self._client.chat.completions.create(**params)

    async def generate_config(
        self,
        prompt: str,
        temperature: float = 0.1,
        max_tokens: int = 2048,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Convenience wrapper for config / code generation flows.
        """
        params: Dict[str, Any] = {
            "model": self.config_model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a configuration and code generator for IT automation.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if extra_params:
            params.update(extra_params)

        resp = await self._client.chat.completions.create(**params)
        return resp.choices[0].message.content or ""

    async def chat_reasoning(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 1024,
        stream: bool = False,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        return await self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
            model_override=self.reasoning_model,
            extra_params=extra_params,
        )

    async def chat_coder(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        max_tokens: int = 2048,
        stream: bool = False,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        return await self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
            model_override=self.coder_model,
            extra_params=extra_params,
        )

    async def chat_vision(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 1024,
        stream: bool = False,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        return await self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
            model_override=self.vision_model,
            extra_params=extra_params,
        )

    async def chat_ops(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 1024,
        stream: bool = False,
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        return await self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
            model_override=self.ops_model,
            extra_params=extra_params,
        )

    async def embed(
        self,
        inputs: List[str],
        extra_params: Optional[Dict[str, Any]] = None,
    ) -> List[List[float]]:
        """
        Batch embedding generation for RAG / similarity search.
        """
        params: Dict[str, Any] = {
            "model": self.embed_model,
            "input": inputs,
        }
        if extra_params:
            params.update(extra_params)

        resp = await self._client.embeddings.create(**params)
        return [item.embedding for item in resp.data]


def create_llm_backend() -> VllmClient:
    """
    Factory for the LLM backend.

    Today this only returns a VllmClient configured from environment
    variables, but it is intentionally shaped so it can later switch on
    LLM_BACKEND (e.g. vllm / localai / ollama).
    """
    backend = os.getenv("LLM_BACKEND", "vllm").lower()
    if backend != "vllm":
        # For now we only support vLLM here; other backends can be added
        # later without changing call sites.
        raise RuntimeError(f"Unsupported LLM_BACKEND: {backend!r}. Expected 'vllm'.")

    base_url = os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")
    api_key = os.getenv("VLLM_API_KEY", "dummy-key")

    chat_model = os.getenv("VLLM_CHAT_MODEL", "meta-llama-3-8b-instruct")
    config_model = os.getenv("VLLM_CONFIG_MODEL", chat_model)
    embed_model = os.getenv("VLLM_EMBED_MODEL", "all-minilm")

    reasoning_model = os.getenv("VLLM_REASONING_MODEL", "meta-llama-3.1-8b-instruct")
    coder_model = os.getenv("VLLM_CODER_MODEL", "qwen2.5-coder-14b-instruct")
    vision_model = os.getenv("VLLM_VISION_MODEL", "llama-3.2-vision-11b")
    ops_model = os.getenv("VLLM_OPS_MODEL", "meta-llama-3.1-8b-instruct")

    return VllmClient(
        base_url=base_url,
        api_key=api_key,
        chat_model=chat_model,
        config_model=config_model,
        embed_model=embed_model,
        reasoning_model=reasoning_model,
        coder_model=coder_model,
        vision_model=vision_model,
        ops_model=ops_model,
    )


__all__ = ["VllmClient", "create_llm_backend"]

