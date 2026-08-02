#!/usr/bin/env python3
"""Test harness for English Literacy prompt modules.
Usage:
    python3 tests/test_prompts.py --list
    python3 tests/test_prompts.py --validate [--non-interactive]
    python3 tests/test_prompts.py --summary
    python3 tests/test_prompts.py --prompt N
"""

import sys
import os
import re
import argparse

sys.path.insert(0, os.path.dirname(__file__))
from modules import MODULES

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")


def get_prompt_files():
    """Return dict mapping module number to file path."""
    mapping = {}
    for number, slug, *_ in MODULES:
        filename = f"{number:02d}-{slug}.md"
        path = os.path.join(PROMPTS_DIR, filename)
        mapping[number] = path
    return mapping


def validate_prompt_file(path):
    """Validate a single prompt file. Returns list of error strings."""
    errors = []
    if not os.path.exists(path):
        errors.append(f"Missing file: {path}")
        return errors
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Must have title
    if not re.search(r"^# Prompt \d+:", content, re.MULTILINE):
        errors.append("Missing or malformed '# Prompt N: Title' header")

    # Must have ## Testable Prompt
    if "## Testable Prompt" not in content:
        errors.append("Missing '## Testable Prompt' section")

    # Must have fenced code block
    if "```" not in content:
        errors.append("Missing fenced code block (```)")

    # Must have ## What to Test
    if "## What to Test" not in content:
        errors.append("Missing '## What to Test' section")

    # Must have table with at least 5 rows (header + 5 data)
    table_rows = [m for m in re.finditer(r"^\|.*\|.*\|", content, re.MULTILINE)]
    if len(table_rows) < 6:
        errors.append(f"Test table has only {len(table_rows)} rows (expected header + 5)")

    # Must mention age group
    if not re.search(r"age[s]?\s+\d", content, re.IGNORECASE):
        errors.append("Missing age group reference")

    # Must mention CBE
    if "CBE" not in content:
        errors.append("Missing CBE reference")

    # Must mention scaffolding or I do / We do / You do
    if not re.search(r"scaffold|I do|We do|You do", content, re.IGNORECASE):
        errors.append("Missing scaffolding reference (I do / We do / You do)")

    return errors


def list_modules():
    print("English Literacy Modules")
    print("=" * 60)
    for number, slug, title, tier, age, skill in MODULES:
        print(f"{number:02d}. [{tier:12s}] ({age}) {title}")


def validate_all(non_interactive=False):
    files = get_prompt_files()
    total = len(files)
    passed = 0
    failed = 0
    missing = 0

    for number, path in sorted(files.items()):
        if not os.path.exists(path):
            print(f"  {number:02d}: MISSING {os.path.basename(path)}")
            missing += 1
            continue
        errs = validate_prompt_file(path)
        if errs:
            print(f"  {number:02d}: FAIL {os.path.basename(path)}")
            for e in errs:
                print(f"         - {e}")
            failed += 1
        else:
            print(f"  {number:02d}: PASS {os.path.basename(path)}")
            passed += 1

    print(f"\nResults: {passed}/{total} passed, {failed} failed, {missing} missing")
    return failed == 0 and missing == 0


def summary():
    files = get_prompt_files()
    total = len(files)
    present = 0
    missing_list = []
    fail_list = []

    for number, path in sorted(files.items()):
        if not os.path.exists(path):
            missing_list.append(number)
            continue
        errs = validate_prompt_file(path)
        if errs:
            fail_list.append((number, errs))
        else:
            present += 1

    print("Summary")
    print("=" * 60)
    print(f"Total modules:   {total}")
    print(f"Valid prompts:   {present}")
    print(f"Failed prompts:  {len(fail_list)}")
    print(f"Missing files:   {len(missing_list)}")
    if missing_list:
        print(f"Missing: {', '.join(f'{n:02d}' for n in missing_list)}")
    if fail_list:
        for n, errs in fail_list:
            print(f"  {n:02d} errors: {', '.join(errs[:3])}")


def show_prompt(number):
    files = get_prompt_files()
    path = files.get(number)
    if not path or not os.path.exists(path):
        print(f"Prompt {number:02d} not found.")
        return
    with open(path, "r", encoding="utf-8") as f:
        print(f.read())


def main():
    parser = argparse.ArgumentParser(description="English Literacy Prompt Test Harness")
    parser.add_argument("--list", action="store_true", help="List all modules")
    parser.add_argument("--validate", action="store_true", help="Validate all prompt files")
    parser.add_argument("--non-interactive", action="store_true", help="Run without prompts")
    parser.add_argument("--summary", action="store_true", help="Show summary")
    parser.add_argument("--prompt", type=int, metavar="N", help="Show prompt N")
    args = parser.parse_args()

    if args.list:
        list_modules()
    elif args.validate:
        ok = validate_all(non_interactive=args.non_interactive)
        sys.exit(0 if ok else 1)
    elif args.summary:
        summary()
    elif args.prompt:
        show_prompt(args.prompt)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
