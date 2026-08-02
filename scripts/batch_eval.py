#!/usr/bin/env python3
"""Batch Evaluator
Run prompt evaluation across all modules and generate aggregate reports.

Usage:
    python3 scripts/batch_eval.py --model qwen2.5:3b --output report.json
    python3 scripts/batch_eval.py --tier foundational --model qwen2.5:3b
    python3 scripts/batch_eval.py --modules 1,2,3 --model qwen2.5:3b
"""

from __future__ import annotations

import sys
import os
import json
import time
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "nanny"))
from prompt_evaluator import PromptEvaluator, ModuleEvalResult
from ollama_client import OllamaClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from modules import MODULES


def filter_modules(tier: str | None = None, module_ids: list[int] | None = None) -> list:
    """Filter modules by tier or specific IDs."""
    if module_ids:
        return [m for m in MODULES if m[0] in module_ids]
    if tier:
        return [m for m in MODULES if m[3] == tier]
    return MODULES


def run_batch_eval(model: str, tier: str | None, module_ids: list[int] | None,
                   verbose: bool = False) -> list[ModuleEvalResult]:
    """Run evaluation on selected modules."""
    evaluator = PromptEvaluator(model=model)

    if not evaluator.client.health_check():
        print(f"ERROR: Ollama not reachable")
        return []

    modules = filter_modules(tier, module_ids)
    results = []

    print(f"Batch evaluation: {len(modules)} modules, model={model}")
    print(f"{'='*60}")

    for number, slug, title, tier_name, age, skill in modules:
        if verbose:
            print(f"Module {number:02d}: {title}")
        result = evaluator.evaluate_module(number, verbose=verbose)
        results.append(result)

        status = "✅" if result.avg_score >= 0.6 else "❌"
        print(f"{status} Module {number:02d} ({tier_name:12s}): {result.avg_score:.0%} ({result.passed_tests}/{result.total_tests})")

    return results


def print_summary(results: list[ModuleEvalResult]):
    if not results:
        print("No results.")
        return

    total_tests = sum(r.total_tests for r in results)
    total_passed = sum(r.passed_tests for r in results)
    avg_score = sum(r.avg_score for r in results) / len(results)

    print(f"\n{'='*60}")
    print(f"BATCH EVALUATION SUMMARY")
    print(f"{'='*60}")
    print(f"Modules evaluated: {len(results)}")
    print(f"Total tests: {total_tests}")
    print(f"Total passed: {total_passed}")
    print(f"Overall score: {avg_score:.0%}")

    # Per-tier breakdown
    tier_scores = {}
    for r in results:
        tier = r.tier
        if tier not in tier_scores:
            tier_scores[tier] = {"count": 0, "total_score": 0, "total_tests": 0, "passed": 0}
        tier_scores[tier]["count"] += 1
        tier_scores[tier]["total_score"] += r.avg_score
        tier_scores[tier]["total_tests"] += r.total_tests
        tier_scores[tier]["passed"] += r.passed_tests

    print(f"\nPer-tier breakdown:")
    for tier, stats in sorted(tier_scores.items(), key=lambda x: x[0]):
        avg = stats["total_score"] / stats["count"]
        print(f"  {tier:12s}: {avg:.0%} ({stats['passed']}/{stats['total_tests']} passed)")


def save_report(results: list[ModuleEvalResult], path: str, model: str):
    data = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "model": model,
        "summary": {
            "total_modules": len(results),
            "total_tests": sum(r.total_tests for r in results),
            "total_passed": sum(r.passed_tests for r in results),
            "avg_score": sum(r.avg_score for r in results) / len(results),
        },
        "modules": [
            {
                "module_id": r.module_id,
                "title": r.module_title,
                "tier": r.tier,
                "score": round(r.avg_score, 2),
                "passed": r.passed_tests,
                "failed": r.failed_tests,
                "time_sec": round(r.total_time, 2),
            }
            for r in results
        ],
    }
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"\nReport saved: {path}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Batch Prompt Evaluator")
    parser.add_argument("--model", type=str, default="qwen2.5:3b")
    parser.add_argument("--tier", type=str, choices=["foundational", "emergent", "developing", "expanding"])
    parser.add_argument("--modules", type=str, help="Comma-separated module IDs (e.g., 1,2,3)")
    parser.add_argument("--output", type=str, help="Save JSON report")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    module_ids = None
    if args.modules:
        module_ids = [int(x.strip()) for x in args.modules.split(",")]

    results = run_batch_eval(
        model=args.model,
        tier=args.tier,
        module_ids=module_ids,
        verbose=args.verbose,
    )

    print_summary(results)

    if args.output:
        save_report(results, args.output, args.model)


if __name__ == "__main__":
    main()
