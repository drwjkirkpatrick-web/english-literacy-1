#!/usr/bin/env python3
"""
Prompt Loader for LLM Integration
Reads .md prompt files and prepares system prompts for Ollama or other local LLM APIs.

Usage:
    python3 scripts/prompt_loader.py --module 1 --output system.txt
    python3 scripts/prompt_loader.py --module 1 --inject-state MODELING --inject-student Wanjiku
    python3 scripts/prompt_loader.py --list
"""

import os
import sys
import re
import json
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from modules import MODULES

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")


class PromptLoader:
    def __init__(self):
        self.prompts = {}
        self._load_all()

    def _load_all(self):
        for number, slug, title, tier, age, skill in MODULES:
            path = os.path.join(PROMPTS_DIR, f"{number:02d}-{slug}.md")
            if os.path.exists(path):
                with open(path, "r") as f:
                    content = f.read()
                self.prompts[number] = {
                    "slug": slug,
                    "title": title,
                    "tier": tier,
                    "age": age,
                    "skill": skill,
                    "raw_markdown": content,
                    "system_prompt": self._extract_prompt(content),
                    "test_cases": self._extract_tests(content),
                }

    def _extract_prompt(self, markdown: str) -> str:
        """Extract the system prompt from fenced code block."""
        match = re.search(r"```\n?(.*?)```", markdown, re.DOTALL)
        if match:
            return match.group(1).strip()
        return ""

    def _extract_tests(self, markdown: str) -> list:
        """Extract test case table rows."""
        tests = []
        in_table = False
        for line in markdown.split("\n"):
            if "|" in line and not line.strip().startswith("|-"):
                if "Test Case" in line:
                    in_table = True
                    continue
                if in_table and line.count("|") >= 3:
                    parts = [p.strip() for p in line.split("|")]
                    parts = [p for p in parts if p]
                    if len(parts) >= 3 and parts[0] != "Test Case":
                        tests.append({
                            "name": parts[0],
                            "input": parts[1],
                            "expected": parts[2],
                        })
        return tests

    def get_prompt(self, module_id: int) -> dict:
        return self.prompts.get(module_id, {})

    def inject_runtime_state(self, module_id: int, scaffold_state: str, student_name: str = "Child") -> str:
        """Inject current session state into the system prompt."""
        prompt_data = self.get_prompt(module_id)
        prompt = prompt_data.get("system_prompt", "")
        if not prompt:
            return ""

        # Add runtime context block
        runtime = f"""

--- CURRENT SESSION STATE ---
STUDENT NAME: {student_name}
CURRENT SCAFFOLD STAGE: {scaffold_state}
PREVIOUS ATTEMPTS: [see session history]
NEXT ACTION: Follow the {scaffold_state} instructions from the prompt above.
--- END SESSION STATE ---
"""
        return prompt + runtime

    def validate_all(self) -> dict:
        """Validate all loaded prompts."""
        results = {"passed": 0, "failed": 0, "errors": []}
        for mid in sorted(self.prompts.keys()):
            p = self.prompts[mid]
            errors = []
            if not p["system_prompt"]:
                errors.append("Missing system prompt")
            if len(p["test_cases"]) < 5:
                errors.append(f"Only {len(p['test_cases'])} test cases (expected 5)")
            if "CBE" not in p["raw_markdown"]:
                errors.append("Missing CBE reference")
            if not re.search(r"scaffold|I do|We do|You do", p["raw_markdown"], re.IGNORECASE):
                errors.append("Missing scaffolding reference")

            if errors:
                results["failed"] += 1
                results["errors"].append({"module": mid, "errors": errors})
            else:
                results["passed"] += 1
        return results

    def list_modules(self):
        print(f"{'#':<4} {'Module':<40} {'Tier':<14} {'Age':<6} {'Tests':<6}")
        print("-" * 75)
        for mid in sorted(self.prompts.keys()):
            p = self.prompts[mid]
            print(f"{mid:<4} {p['title']:<40} {p['tier']:<14} {p['age']:<6} {len(p['test_cases']):<6}")


def main():
    parser = argparse.ArgumentParser(description="LLM Prompt Loader")
    parser.add_argument("--module", type=int, help="Load specific module")
    parser.add_argument("--output", type=str, help="Write system prompt to file")
    parser.add_argument("--inject-state", type=str, help="Inject scaffold state (MODELING, GUIDED_PRACTICE, etc.)")
    parser.add_argument("--inject-student", type=str, default="Child", help="Student name for injection")
    parser.add_argument("--validate", action="store_true", help="Validate all prompts")
    parser.add_argument("--list", action="store_true", help="List all modules")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    loader = PromptLoader()

    if args.list:
        loader.list_modules()
    elif args.validate:
        results = loader.validate_all()
        print(f"Validation: {results['passed']}/{results['passed'] + results['failed']} passed")
        if results["errors"]:
            for err in results["errors"]:
                print(f"  Module {err['module']}: {', '.join(err['errors'])}")
    elif args.module:
        data = loader.get_prompt(args.module)
        if not data:
            print(f"Module {args.module} not found")
            return

        if args.inject_state:
            prompt = loader.inject_runtime_state(args.module, args.inject_state, args.inject_student)
        else:
            prompt = data["system_prompt"]

        if args.json:
            output = {
                "module_id": args.module,
                "title": data["title"],
                "tier": data["tier"],
                "system_prompt": prompt,
                "test_cases": data["test_cases"],
            }
            print(json.dumps(output, indent=2))
        else:
            print(f"# Module {args.module}: {data['title']}")
            print(f"# Tier: {data['tier']} | Age: {data['age']} | Skill: {data['skill']}")
            print("=" * 60)
            print(prompt)

        if args.output:
            with open(args.output, "w") as f:
                f.write(prompt)
            print(f"\nSaved to: {args.output}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
