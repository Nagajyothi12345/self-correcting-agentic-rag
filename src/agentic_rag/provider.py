from __future__ import annotations

import os

import httpx


class ChatProvider:
    def __init__(self) -> None:
        self.base_url = os.getenv("RAG_BASE_URL", "").rstrip("/")
        self.model = os.getenv("RAG_MODEL", "")
        self.api_key = os.getenv("RAG_API_KEY", "")
        self.timeout = float(os.getenv("RAG_TIMEOUT_SECONDS", "45"))

    @property
    def configured(self) -> bool:
        return bool(self.base_url and self.model)

    async def complete(self, system: str, user: str) -> str:
        if not self.configured:
            raise RuntimeError("RAG model endpoint is not configured")
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json={
                    "model": self.model,
                    "temperature": 0.1,
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                },
            )
        response.raise_for_status()
        return str(response.json()["choices"][0]["message"]["content"])
