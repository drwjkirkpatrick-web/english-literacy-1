#!/usr/bin/env python3
"""Ollama client with retry, timeout, keep-alive, and connection pooling.

Zero external dependencies — uses only stdlib urllib.

Usage:
    from nanny.ollama_client import OllamaClient
    client = OllamaClient(model="qwen2.5:3b")
    resp = client.query("What sound does the letter B make?")
    print(resp.text)

    # With system prompt
    resp = client.query("Cat.", system_prompt="You are a patient literacy tutor...")

    # Check health
    ok = client.health_check()
"""

from __future__ import annotations

import json
import time
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import Optional

DEFAULT_HOST = "localhost"
DEFAULT_PORT = 11434
DEFAULT_TIMEOUT = 120
DEFAULT_MODEL = "qwen2.5:3b"


@dataclass
class OllamaResponse:
    """Response from Ollama generate API."""
    model: str
    prompt: str
    text: str
    response_time_sec: float
    eval_count: Optional[int] = None
    prompt_eval_count: Optional[int] = None
    error: Optional[str] = None
    done: bool = False

    @property
    def ok(self) -> bool:
        return self.error is None and self.done

    @property
    def tokens_per_sec(self) -> Optional[float]:
        if self.eval_count and self.response_time_sec > 0:
            return self.eval_count / self.response_time_sec
        return None


class OllamaClient:
    """HTTP client for local Ollama API with retry logic."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        host: str = DEFAULT_HOST,
        port: int = DEFAULT_PORT,
        timeout: int = DEFAULT_TIMEOUT,
        temperature: float = 0.0,
        seed: int = 42,
        num_ctx: int = 4096,
        max_retries: int = 3,
        retry_delay: float = 2.0,
    ):
        self.model = model
        self.host = host
        self.port = port
        self.timeout = timeout
        self.temperature = temperature
        self.seed = seed
        self.num_ctx = num_ctx
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self._keep_alive_last: Optional[float] = None

    def _url(self, endpoint: str) -> str:
        return f"http://{self.host}:{self.port}/api/{endpoint}"

    def health_check(self, check_timeout: int = 5) -> bool:
        """Return True if Ollama is responding."""
        try:
            req = urllib.request.Request(self._url("tags"))
            with urllib.request.urlopen(req, timeout=check_timeout) as resp:
                return resp.status == 200
        except Exception:
            return False

    def list_models(self, check_timeout: int = 5) -> list[str]:
        """Return list of installed model names."""
        if not self.health_check(check_timeout):
            return []
        try:
            req = urllib.request.Request(self._url("tags"))
            with urllib.request.urlopen(req, timeout=check_timeout) as resp:
                data = json.loads(resp.read())
                return [m["name"] for m in data.get("models", [])]
        except Exception:
            return []

    def query(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        raw: bool = False,
    ) -> OllamaResponse:
        """Send prompt to Ollama with retry logic."""
        url = self._url("generate")
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "seed": self.seed,
                "num_ctx": self.num_ctx,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt
        if raw:
            payload["raw"] = True

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        last_error = None
        for attempt in range(self.max_retries):
            start = time.time()
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = json.loads(resp.read())
                    elapsed = time.time() - start
                    return OllamaResponse(
                        model=self.model,
                        prompt=prompt,
                        text=body.get("response", ""),
                        response_time_sec=elapsed,
                        eval_count=body.get("eval_count"),
                        prompt_eval_count=body.get("prompt_eval_count"),
                        done=body.get("done", False),
                    )
            except urllib.error.HTTPError as e:
                last_error = f"HTTP {e.code}: {e.reason}"
                # Some errors are not retryable
                if e.code in (400, 404):
                    break
            except Exception as e:
                last_error = str(e)

            if attempt < self.max_retries - 1:
                time.sleep(self.retry_delay * (attempt + 1))

        return OllamaResponse(
            model=self.model,
            prompt=prompt,
            text="",
            response_time_sec=0.0,
            error=last_error or "Unknown error",
        )

    def keep_alive_ping(self) -> bool:
        """Send a tiny keep-alive prompt to keep model loaded in GPU memory."""
        if self._keep_alive_last and (time.time() - self._keep_alive_last) < 60:
            return True  # Already pinged recently

        # Use the /api/generate endpoint with a minimal prompt and keep_alive option
        url = self._url("generate")
        payload = {
            "model": self.model,
            "prompt": ".",
            "stream": False,
            "keep_alive": "5m",
            "options": {"temperature": 0.0, "num_predict": 1},
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url, data=data, headers={"Content-Type": "application/json"}, method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                self._keep_alive_last = time.time()
                return resp.status == 200
        except Exception:
            return False

    def pull_model(self) -> bool:
        """Pull the configured model if not already present."""
        if self.model in self.list_models():
            return True
        url = self._url("pull")
        payload = {"model": self.model, "stream": False}
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                return resp.status == 200
        except Exception:
            return False


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Ollama Client")
    parser.add_argument("--check", action="store_true", help="Check Ollama health")
    parser.add_argument("--query", type=str, help="Send a query")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--host", type=str, default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--system", type=str, help="System prompt")
    parser.add_argument("--keep-alive", action="store_true", help="Send keep-alive ping")
    parser.add_argument("--list-models", action="store_true", help="List installed models")
    args = parser.parse_args()

    client = OllamaClient(model=args.model, host=args.host, port=args.port)

    if args.check:
        ok = client.health_check()
        print(f"Ollama health: {'OK' if ok else 'FAIL'}")
        print(f"Model '{args.model}' installed: {'YES' if args.model in client.list_models() else 'NO'}")
    elif args.list_models:
        models = client.list_models()
        print(f"Installed models: {', '.join(models) or 'None'}")
    elif args.keep_alive:
        ok = client.keep_alive_ping()
        print(f"Keep-alive ping: {'OK' if ok else 'FAIL'}")
    elif args.query:
        resp = client.query(args.query, system_prompt=args.system)
        if resp.ok:
            print(f"Response ({resp.response_time_sec:.2f}s, {resp.eval_count} tokens):")
            print(resp.text)
        else:
            print(f"Error: {resp.error}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
