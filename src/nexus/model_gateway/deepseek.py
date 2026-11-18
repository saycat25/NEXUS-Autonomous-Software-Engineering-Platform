"""Centralized asynchronous DeepSeek API adapter."""

from __future__ import annotations

import json
from typing import Any

from openai import AsyncOpenAI
from pydantic import BaseModel, ValidationError

from nexus.core.config import Settings


class DeepSeekNotConfigured(RuntimeError):
    """Raised when model-backed functionality is requested without an API key."""


class ModelResponseError(RuntimeError):
    """Raised when the provider response is empty or violates the expected contract."""


class DeepSeekGateway:
    """Single integration boundary for DeepSeek; callers never create SDK clients."""

    def __init__(self, settings: Settings, client: AsyncOpenAI | None = None) -> None:
        if client is None and (
            settings.deepseek_api_key is None
            or not settings.deepseek_api_key.get_secret_value().strip()
        ):
            raise DeepSeekNotConfigured("Set DEEPSEEK_API_KEY in your local .env file")
        self._settings = settings
        self._client = client or AsyncOpenAI(
            api_key=settings.deepseek_api_key.get_secret_value(),  # type: ignore[union-attr]
            base_url=settings.deepseek_base_url,
            timeout=settings.deepseek_timeout_seconds,
            max_retries=settings.deepseek_max_retries,
        )

    async def complete(self, *, system: str, user: str, reasoning: bool = False) -> str:
        model = (
            self._settings.deepseek_model_reasoning
            if reasoning else self._settings.deepseek_model_fast
        )
        response = await self._client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        content = response.choices[0].message.content
        if not content or not content.strip():
            raise ModelResponseError("DeepSeek returned an empty response")
        return content

    async def complete_json(
        self,
        *,
        system: str,
        user: str,
        schema: type[BaseModel],
        reasoning: bool = False,
    ) -> BaseModel:
        """Request JSON mode and validate the result locally against a Pydantic schema."""
        model = (
            self._settings.deepseek_model_reasoning
            if reasoning else self._settings.deepseek_model_fast
        )
        response = await self._client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system + "\nReturn only valid JSON."},
                {"role": "user", "content": user},
            ],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        if not content:
            raise ModelResponseError("DeepSeek returned an empty JSON response")
        try:
            payload: Any = json.loads(content)
            return schema.model_validate(payload)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise ModelResponseError("DeepSeek response did not match the required schema") from exc

    async def close(self) -> None:
        await self._client.close()
