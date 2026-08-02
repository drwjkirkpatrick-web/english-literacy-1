#!/usr/bin/env python3
"""Keep-Alive Daemon
Prevents Ollama model from unloading from GPU between tutoring sessions.

Sends a tiny keep-alive ping every N seconds to keep the model warm.
Essential for low-latency tutoring on edge devices where model load time
is 5-15 seconds.

Usage:
    # Foreground (useful for testing)
    python3 scripts/keep_alive_daemon.py --model qwen2.5:3b --interval 120

    # Background daemon
    nohup python3 scripts/keep_alive_daemon.py --model qwen2.5:3b --interval 120 > /dev/null 2>&1 &

    # Check daemon status
    python3 scripts/keep_alive_daemon.py --status

    # Stop daemon
    python3 scripts/keep_alive_daemon.py --stop
"""

from __future__ import annotations

import os
import sys
import time
import signal
import argparse
import json
from pathlib import Path

# Import from nanny module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "nanny"))
from ollama_client import OllamaClient

PID_FILE = Path.home() / ".cache" / "english-literacy" / "keep_alive.pid"
STATE_FILE = Path.home() / ".cache" / "english-literacy" / "keep_alive.json"


def _ensure_cache_dir():
    PID_FILE.parent.mkdir(parents=True, exist_ok=True)


def _write_pid(pid: int):
    _ensure_cache_dir()
    PID_FILE.write_text(str(pid))
    # Ensure parent dir for STATE_FILE too
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps({
        "pid": pid,
        "started": time.time(),
        "model": None,
    }))


def _read_pid() -> int | None:
    if not PID_FILE.exists():
        return None
    try:
        return int(PID_FILE.read_text().strip())
    except ValueError:
        return None


def _remove_pid():
    if PID_FILE.exists():
        PID_FILE.unlink()
    if STATE_FILE.exists():
        STATE_FILE.unlink()


def _is_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


class KeepAliveDaemon:
    """Background keep-alive for Ollama models."""

    def __init__(self, model: str, interval: int = 120, host: str = "localhost", port: int = 11434):
        self.model = model
        self.interval = interval
        self.client = OllamaClient(model=model, host=host, port=port)
        self._running = False

    def run(self):
        """Main daemon loop."""
        self._running = True
        _write_pid(os.getpid())

        # Update state file with model info
        if STATE_FILE.exists():
            state = json.loads(STATE_FILE.read_text())
            state["model"] = self.model
            STATE_FILE.write_text(json.dumps(state))

        print(f"Keep-alive daemon started for {self.model}")
        print(f"PID: {os.getpid()} | Interval: {self.interval}s")
        print(f"Log: press Ctrl+C to stop")

        # Set up signal handlers
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)

        last_ping = 0
        while self._running:
            now = time.time()
            if now - last_ping >= self.interval:
                ok = self.client.keep_alive_ping()
                if ok:
                    print(f"[{time.strftime('%H:%M:%S')}] Keep-alive ping: OK")
                else:
                    print(f"[{time.strftime('%H:%M:%S')}] Keep-alive ping: FAIL (checking Ollama...)")
                    if not self.client.health_check():
                        print("  Ollama not reachable! Will retry.")
                last_ping = now
            time.sleep(1)

        _remove_pid()
        print("Keep-alive daemon stopped.")

    def _signal_handler(self, signum, frame):
        print(f"\nReceived signal {signum}, shutting down...")
        self._running = False


def status():
    """Show daemon status."""
    pid = _read_pid()
    if pid is None:
        print("Keep-alive daemon: NOT RUNNING")
        return
    if _is_running(pid):
        if STATE_FILE.exists():
            state = json.loads(STATE_FILE.read_text())
            uptime = time.time() - state.get("started", time.time())
            print(f"Keep-alive daemon: RUNNING (PID {pid})")
            print(f"  Model: {state.get('model', 'unknown')}")
            print(f"  Uptime: {uptime:.0f}s ({uptime/60:.1f}m)")
        else:
            print(f"Keep-alive daemon: RUNNING (PID {pid})")
    else:
        print(f"Keep-alive daemon: STALE PID (process {pid} not found)")
        _remove_pid()


def stop_daemon():
    """Stop the running daemon."""
    pid = _read_pid()
    if pid is None:
        print("Keep-alive daemon: NOT RUNNING")
        return
    if not _is_running(pid):
        print(f"Keep-alive daemon: STALE PID (process {pid} not found)")
        _remove_pid()
        return
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"Sent SIGTERM to daemon (PID {pid})")
        # Wait up to 5 seconds
        for _ in range(50):
            time.sleep(0.1)
            if not _is_running(pid):
                print("Daemon stopped.")
                _remove_pid()
                return
        print("Daemon did not stop gracefully. Forcing...")
        os.kill(pid, signal.SIGKILL)
        _remove_pid()
    except PermissionError:
        print(f"Permission denied. Run with same user as daemon.")
    except ProcessLookupError:
        print(f"Process {pid} already exited.")
        _remove_pid()


def main():
    parser = argparse.ArgumentParser(description="Ollama Keep-Alive Daemon")
    parser.add_argument("--model", type=str, default="qwen2.5:3b")
    parser.add_argument("--interval", type=int, default=120, help="Seconds between pings")
    parser.add_argument("--host", type=str, default="localhost")
    parser.add_argument("--port", type=int, default=11434)
    parser.add_argument("--status", action="store_true", help="Show daemon status")
    parser.add_argument("--stop", action="store_true", help="Stop running daemon")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon (background)")
    args = parser.parse_args()

    if args.status:
        status()
        return
    if args.stop:
        stop_daemon()
        return

    if args.daemon:
        # Fork to background
        pid = os.fork()
        if pid > 0:
            print(f"Daemon started (PID {pid})")
            return
        # Child process
        os.setsid()
        # Redirect stdout/stderr to devnull
        devnull = open(os.devnull, "w")
        os.dup2(devnull.fileno(), sys.stdout.fileno())
        os.dup2(devnull.fileno(), sys.stderr.fileno())

    daemon = KeepAliveDaemon(
        model=args.model,
        interval=args.interval,
        host=args.host,
        port=args.port,
    )
    daemon.run()


if __name__ == "__main__":
    main()
