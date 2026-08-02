#!/usr/bin/env python3
"""
TTS Engine Wrapper
Supports Piper (offline, preferred) and espeak-ng (fallback).
Caches generated audio to assets/audio/ for reuse.

Usage:
    python3 scripts/tts_engine.py --speak "Hello child" --output hello.wav
    python3 scripts/tts_engine.py --batch-from-db
"""

import os
import sys
import subprocess
import argparse
import sqlite3
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))

PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
ASSETS_DIR = os.path.join(PROJECT_ROOT, "assets")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
DB_PATH = os.path.join(ASSETS_DIR, "phrases.db")

# Piper config — user overrides via env
PIPER_MODEL = os.environ.get("PIPER_MODEL", "")
PIPER_EXE = os.environ.get("PIPER_EXE", "piper")
ESPEAK_EXE = os.environ.get("ESPEAK_EXE", "espeak-ng")


def ensure_audio_dir():
    os.makedirs(AUDIO_DIR, exist_ok=True)


def piper_available():
    try:
        subprocess.run([PIPER_EXE, "--help"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def espeak_available():
    try:
        subprocess.run([ESPEAK_EXE, "--version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


class TTSEngine:
    """Offline TTS with Piper primary and espeak-ng fallback."""

    def __init__(self):
        ensure_audio_dir()
        self.mode = "none"
        if piper_available() and PIPER_MODEL and os.path.exists(PIPER_MODEL):
            self.mode = "piper"
            print(f"TTS: Piper mode (model: {PIPER_MODEL})")
        elif espeak_available():
            self.mode = "espeak"
            print("TTS: espeak-ng fallback mode")
        else:
            print("TTS: NO ENGINE AVAILABLE. Audio will not be generated.")
            print("      Install Piper: https://github.com/rhasspy/piper")
            print("      Or install espeak-ng: sudo apt-get install espeak-ng")

    def speak(self, text, output_path, speed=1.0):
        """Generate audio file for text. Returns path or None on failure."""
        output_path = os.path.join(AUDIO_DIR, output_path)
        if os.path.exists(output_path):
            return output_path  # Already cached

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        if self.mode == "piper":
            return self._speak_piper(text, output_path, speed)
        elif self.mode == "espeak":
            return self._speak_espeak(text, output_path, speed)
        else:
            # No TTS — write a placeholder text file so the system knows it tried
            placeholder = output_path.replace(".wav", ".no_tts.txt")
            with open(placeholder, "w") as f:
                f.write(text)
            return None

    def _speak_piper(self, text, output_path, speed):
        try:
            # Piper reads text from stdin, outputs raw audio to stdout
            # We pipe to ffmpeg or use raw output
            with open(output_path, "wb") as f:
                proc = subprocess.Popen(
                    [PIPER_EXE, "--model", PIPER_MODEL, "--output_file", output_path, "--sentence-silence", "0.2"],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                stdout, stderr = proc.communicate(text.encode("utf-8"), timeout=30)
                if proc.returncode == 0 and os.path.exists(output_path) and os.path.getsize(output_path) > 44:
                    return output_path
        except Exception as e:
            print(f"Piper error: {e}")
        # Fall through to espeak
        if espeak_available():
            self.mode = "espeak"
            return self._speak_espeak(text, output_path, speed)
        return None

    def _speak_espeak(self, text, output_path, speed):
        try:
            # espeak-ng -w output.wav -s 150 "text"
            speed_val = int(150 * speed)
            proc = subprocess.run(
                [ESPEAK_EXE, "-w", output_path, "-s", str(speed_val), text],
                capture_output=True, text=True, timeout=30
            )
            if proc.returncode == 0 and os.path.exists(output_path) and os.path.getsize(output_path) > 44:
                return output_path
        except Exception as e:
            print(f"espeak error: {e}")
        return None

    def play(self, audio_path):
        """Play audio file. Tries aplay, then paplay, then ffplay."""
        audio_path = os.path.join(AUDIO_DIR, audio_path) if not os.path.isabs(audio_path) else audio_path
        if not os.path.exists(audio_path):
            print(f"[AUDIO NOT FOUND: {audio_path}]")
            return False
        for cmd in [
            ["aplay", "-q", audio_path],
            ["paplay", audio_path],
        ]:
            try:
                subprocess.run(cmd, capture_output=True, timeout=10)
                return True
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        print(f"[Cannot play audio: {audio_path} — install alsa-utils or pulseaudio]")
        return False


def batch_generate_from_db(engine, limit=None):
    """Generate audio for all phrases in the database."""
    if not os.path.exists(DB_PATH):
        print(f"Database not found: {DB_PATH}")
        print("Run: python3 scripts/build_phrase_db.py")
        return

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, phrase_text, audio_path FROM phrases WHERE audio_path IS NOT NULL")
    rows = c.fetchall()
    if limit:
        rows = rows[:limit]

    generated = 0
    skipped = 0
    failed = 0
    for row_id, text, audio_path in rows:
        if not audio_path:
            continue
        full_path = os.path.join(AUDIO_DIR, os.path.basename(audio_path))
        if os.path.exists(full_path) and os.path.getsize(full_path) > 44:
            skipped += 1
            continue
        result = engine.speak(text, os.path.basename(audio_path))
        if result:
            generated += 1
        else:
            failed += 1
            print(f"  FAIL: {text[:50]}")
        if (generated + failed) % 50 == 0:
            print(f"  Progress: {generated} generated, {skipped} skipped, {failed} failed")

    print(f"\nBatch complete: {generated} generated, {skipped} skipped, {failed} failed")
    conn.close()


def main():
    parser = argparse.ArgumentParser(description="English Literacy TTS Engine")
    parser.add_argument("--speak", type=str, help="Text to speak")
    parser.add_argument("--output", type=str, default="output.wav", help="Output filename")
    parser.add_argument("--batch-from-db", action="store_true", help="Generate all phrases from DB")
    parser.add_argument("--limit", type=int, help="Limit batch to N phrases")
    parser.add_argument("--play", type=str, help="Play an existing audio file")
    args = parser.parse_args()

    engine = TTSEngine()

    if args.play:
        engine.play(args.play)
    elif args.speak:
        path = engine.speak(args.speak, args.output)
        if path:
            print(f"Generated: {path}")
            engine.play(args.output)
        else:
            print("Generation failed.")
    elif args.batch_from_db:
        batch_generate_from_db(engine, limit=args.limit)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
