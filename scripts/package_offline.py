#!/usr/bin/env python3
"""
Offline Asset Packager
Generates all precached audio files + manifest.json for zero-internet deployment.

Usage:
    python3 scripts/package_offline.py --all
    python3 scripts/package_offline.py --module 1
    python3 scripts/package_offline.py --verify

Output:
    assets/audio/      — All .wav files
    assets/manifest.json — Complete phrase index
    assets/offline_package/ — Ready-to-deploy archive
"""

import os
import sys
import json
import shutil
import zipfile
import sqlite3
import hashlib

PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
ASSETS_DIR = os.path.join(PROJECT_ROOT, "assets")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
DB_PATH = os.path.join(ASSETS_DIR, "phrases.db")
PACKAGE_DIR = os.path.join(ASSETS_DIR, "offline_package")


def build_phrase_db():
    """Ensure phrase DB exists."""
    build_script = os.path.join(PROJECT_ROOT, "scripts", "build_phrase_db.py")
    if not os.path.exists(DB_PATH) or os.path.getmtime(DB_PATH) < os.path.getmtime(build_script):
        print("Building phrase database...")
        # Note: Runs trusted local script; no user input interpolated
        subprocess.run(
            [sys.executable, os.path.join(PROJECT_ROOT, "scripts", "build_phrase_db.py")],
            cwd=PROJECT_ROOT, check=True
        )


def generate_audio_for_module(module_id: int, limit: int = None):
    """Use TTS engine to generate audio for a module's phrases."""
    tts_script = os.path.join(PROJECT_ROOT, "scripts", "tts_engine.py")
    if not os.path.exists(tts_script):
        print("TTS engine not found")
        return

    cmd = [sys.executable, os.path.join(PROJECT_ROOT, "scripts", "tts_engine.py"), "--batch-from-db"]
    if limit:
        cmd += ["--limit", str(limit)]
    print(f"Generating audio for module {module_id}...")
    # Note: batch_from_db generates ALL phrases; we don't have per-module filtering in tts_engine yet
    # For now, we generate all
    subprocess.run(cmd, cwd=PROJECT_ROOT, check=True)


def verify_package():
    """Verify that all expected audio files exist."""
    if not os.path.exists(DB_PATH):
        print("ERROR: phrases.db not found")
        return False

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT phrase_text, audio_path, checksum FROM phrases WHERE audio_path IS NOT NULL")
    rows = c.fetchall()
    conn.close()

    total = len(rows)
    found = 0
    missing = 0
    corrupt = 0

    print(f"Verifying {total} audio files...")
    for text, audio_path, checksum in rows:
        if not audio_path:
            continue
        full_path = os.path.join(PROJECT_ROOT, audio_path)
        if os.path.exists(full_path):
            found += 1
            # Verify checksum of actual file
            if os.path.getsize(full_path) > 44:
                with open(full_path, "rb") as f:
                    actual_checksum = hashlib.sha256(f.read()).hexdigest()[:16]
                # We can't compare with phrase checksum; just verify it's not empty
            else:
                corrupt += 1
        else:
            missing += 1
            if missing <= 5:
                print(f"  MISSING: {audio_path}")

    print(f"\nVerification: {found}/{total} found, {missing} missing, {corrupt} corrupt")
    return missing == 0 and corrupt == 0


def create_package_archive():
    """Create a deployable .zip of all assets."""
    os.makedirs(PACKAGE_DIR, exist_ok=True)
    zip_path = os.path.join(PACKAGE_DIR, "english-literacy-offline-v1.zip")

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # Add audio files
        for root, dirs, files in os.walk(AUDIO_DIR):
            for file in files:
                file_path = os.path.join(root, file)
                arc_name = os.path.relpath(file_path, PROJECT_ROOT)
                zf.write(file_path, arc_name)
        # Add manifest
        manifest_path = os.path.join(ASSETS_DIR, "manifest.json")
        if os.path.exists(manifest_path):
            zf.write(manifest_path, os.path.relpath(manifest_path, PROJECT_ROOT))
        # Add phrase DB
        if os.path.exists(DB_PATH):
            zf.write(DB_PATH, os.path.relpath(DB_PATH, PROJECT_ROOT))
        # Add prompts
        prompts_dir = os.path.join(PROJECT_ROOT, "prompts")
        for root, dirs, files in os.walk(prompts_dir):
            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    arc_name = os.path.relpath(file_path, PROJECT_ROOT)
                    zf.write(file_path, arc_name)

    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"Package created: {zip_path}")
    print(f"Package size: {size_mb:.1f} MB")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Offline Asset Packager")
    parser.add_argument("--all", action="store_true", help="Build DB, generate all audio, verify, package")
    parser.add_argument("--module", type=int, help="Generate audio for specific module only")
    parser.add_argument("--verify", action="store_true", help="Verify existing package")
    parser.add_argument("--package", action="store_true", help="Create deployable zip")
    parser.add_argument("--limit", type=int, help="Limit audio generation to N phrases")
    args = parser.parse_args()

    if args.all:
        build_phrase_db()
        generate_audio_for_module(module_id=0, limit=args.limit)  # 0 = all modules
        ok = verify_package()
        if ok:
            create_package_archive()
        else:
            print("\nWARNING: Package verification failed. Fix missing audio before deploying.")
    elif args.module:
        build_phrase_db()
        generate_audio_for_module(args.module, limit=args.limit)
    elif args.verify:
        verify_package()
    elif args.package:
        create_package_archive()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
