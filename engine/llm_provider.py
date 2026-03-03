"""
LLM Provider Abstraction — OpenAI + Google Gemini

Provides a unified interface for generating DevOps infrastructure code
using large language models. Supports automatic fallback between providers.

Author: Ram Chandra Chintala
"""

import json
import os
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Generator

# ============================================================
# Base Provider
# ============================================================

class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, model: str, temperature: float = 0.2, max_tokens: int = 4096):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate a response from the LLM."""
        pass

    @abstractmethod
    def generate_stream(self, system_prompt: str, user_prompt: str) -> Generator[str, None, None]:
        """Stream a response from the LLM."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is configured and available."""
        pass


# ============================================================
# OpenAI Provider
# ============================================================

class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider (GPT-4o, GPT-4-turbo, etc.)."""

    def __init__(
        self,
        model: str = "gpt-4o",
        temperature: float = 0.2,
        max_tokens: int = 4096,
        api_key: str | None = None,
    ):
        super().__init__(model, temperature, max_tokens)
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package not installed. Run: pip install openai")
        return self._client

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.choices[0].message.content or ""

    def generate_stream(self, system_prompt: str, user_prompt: str) -> Generator[str, None, None]:
        client = self._get_client()
        stream = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            stream=True,
        )
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def chat(self, system_prompt: str, messages: list[dict]) -> str:
        """Multi-turn chat with conversation history."""
        client = self._get_client()
        all_messages = [{"role": "system", "content": system_prompt}] + messages
        response = client.chat.completions.create(
            model=self.model,
            messages=all_messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.choices[0].message.content or ""


# ============================================================
# Google Gemini Provider
# ============================================================

class GeminiProvider(LLMProvider):
    """Google Gemini provider (gemini-1.5-pro, gemini-2.0-flash, etc.)."""

    def __init__(
        self,
        model: str = "gemini-2.0-flash",
        temperature: float = 0.2,
        max_tokens: int = 4096,
        api_key: str | None = None,
    ):
        super().__init__(model, temperature, max_tokens)
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY", "")
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._client = genai.GenerativeModel(
                    self.model,
                    generation_config=genai.GenerationConfig(
                        temperature=self.temperature,
                        max_output_tokens=self.max_tokens,
                    ),
                )
            except ImportError:
                raise ImportError(
                    "google-generativeai package not installed. Run: pip install google-generativeai"
                )
        return self._client

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        model = self._get_client()
        full_prompt = f"{system_prompt}\n\n---\n\nUser Request:\n{user_prompt}"
        response = model.generate_content(full_prompt)
        return response.text or ""

    def generate_stream(self, system_prompt: str, user_prompt: str) -> Generator[str, None, None]:
        model = self._get_client()
        full_prompt = f"{system_prompt}\n\n---\n\nUser Request:\n{user_prompt}"
        response = model.generate_content(full_prompt, stream=True)
        for chunk in response:
            if chunk.text:
                yield chunk.text

    def chat(self, system_prompt: str, messages: list[dict]) -> str:
        """Multi-turn chat with conversation history."""
        model = self._get_client()
        # Build conversation
        parts = [f"System Instructions:\n{system_prompt}\n\n---\n\n"]
        for msg in messages:
            role = "User" if msg["role"] == "user" else "Assistant"
            parts.append(f"{role}:\n{msg['content']}\n\n")
        response = model.generate_content("".join(parts))
        return response.text or ""


# ============================================================
# Provider Factory
# ============================================================

def get_provider(
    provider_name: str = "auto",
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 4096,
) -> LLMProvider:
    """
    Get an LLM provider by name, or auto-detect the best available one.

    Args:
        provider_name: 'openai', 'gemini', or 'auto' (detect from env)
        model: Model name override
        temperature: Generation temperature
        max_tokens: Max output tokens

    Returns:
        Configured LLMProvider instance
    """
    providers = {
        "openai": lambda: OpenAIProvider(
            model=model or "gpt-4o",
            temperature=temperature,
            max_tokens=max_tokens,
        ),
        "gemini": lambda: GeminiProvider(
            model=model or "gemini-2.0-flash",
            temperature=temperature,
            max_tokens=max_tokens,
        ),
    }

    if provider_name == "auto":
        # Try providers in priority order
        for name in ["openai", "gemini"]:
            provider = providers[name]()
            if provider.is_available():
                return provider
        raise ValueError(
            "No LLM provider configured. Set OPENAI_API_KEY or GOOGLE_API_KEY environment variable.\n"
            "  export OPENAI_API_KEY='sk-...'\n"
            "  export GOOGLE_API_KEY='AI...'"
        )

    if provider_name not in providers:
        raise ValueError(f"Unknown provider: {provider_name}. Choose from: {list(providers.keys())}")

    provider = providers[provider_name]()
    if not provider.is_available():
        env_var = "OPENAI_API_KEY" if provider_name == "openai" else "GOOGLE_API_KEY"
        raise ValueError(f"Provider '{provider_name}' not configured. Set {env_var} environment variable.")

    return provider


# ============================================================
# Code Extractor — Parse LLM output into files
# ============================================================

def extract_code_blocks(llm_output: str) -> list[dict[str, str]]:
    """
    Extract code blocks from LLM output.

    Expects format:
    ### FILE: path/to/file.tf
    ```hcl
    <code>
    ```

    Returns list of {"path": "...", "content": "...", "language": "..."}
    """
    files = []
    lines = llm_output.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        # Look for file markers
        if line.startswith("### FILE:") or line.startswith("## FILE:") or line.startswith("# FILE:"):
            filepath = line.split(":", 1)[1].strip().strip("`")

            # Find the next code block
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                i += 1

            if i < len(lines):
                lang_line = lines[i].strip()
                language = lang_line.replace("```", "").strip() or "text"
                i += 1

                # Collect code until closing ```
                code_lines = []
                while i < len(lines) and not lines[i].strip() == "```":
                    code_lines.append(lines[i])
                    i += 1

                files.append({
                    "path": filepath,
                    "content": "\n".join(code_lines),
                    "language": language,
                })
        i += 1

    return files


def save_code_blocks(blocks: list[dict[str, str]], output_dir: Path):
    """Save extracted code blocks to the output directory."""
    for block in blocks:
        filepath = output_dir / block["path"]
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", newline="\n") as f:
            f.write(block["content"])
            if not block["content"].endswith("\n"):
                f.write("\n")
