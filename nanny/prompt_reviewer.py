#!/usr/bin/env python3
"""Prompt Reviewer
Iterative generate→evaluate→correct→regenerate loop for literacy prompts.

Adapts baby-llm-nanny's review pattern for tutoring quality:
1. Load system prompt from a module
2. Send test case to LLM
3. Evaluate response with literacy_error_db
4. If errors found, construct specific feedback and re-query
5. Repeat until clean or max iterations reached

Usage:
    python3 nanny/prompt_reviewer.py --module 1 --model qwen2.5:3b --max-iterations 3
    python3 nanny/prompt_reviewer.py --module 1 --test-case "frustration"
"""

from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass, field
from typing import List, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from prompt_loader import PromptLoader

from ollama_client import OllamaClient
from literacy_error_db import LiteracyErrorDB


@dataclass
class ReviewIteration:
    iteration: int
    test_input: str
    expected: str
    llm_response: str
    errors: List[dict]
    error_count: int
    critical_count: int
    passed: bool
    feedback: str
    response_time: float


@dataclass
class ReviewResult:
    module_id: int
    module_title: str
    tier: str
    test_case: str
    iterations: List[ReviewIteration] = field(default_factory=list)
    final_passed: bool = False
    final_error_count: int = 0
    total_time: float = 0.0
    improved: bool = False

    @property
    def first_try_passed(self) -> bool:
        return len(self.iterations) > 0 and self.iterations[0].passed

    @property
    def score_progression(self) -> List[float]:
        """Error count reduction across iterations (lower is better)."""
        return [it.error_count for it in self.iterations]


class PromptReviewer:
    """Iterative review loop for literacy prompt quality."""

    def __init__(self, model: str = "qwen2.5:3b"):
        self.client = OllamaClient(model=model)
        self.loader = PromptLoader()
        self.error_db = LiteracyErrorDB()

    def review_test_case(
        self,
        module_id: int,
        test_case_name: str,
        max_iterations: int = 3,
        verbose: bool = False,
    ) -> ReviewResult:
        """Review a specific test case with iterative correction."""
        prompt_data = self.loader.get_prompt(module_id)
        system_prompt = prompt_data.get("system_prompt", "")
        tier = prompt_data.get("tier", "all")
        module_title = prompt_data.get("title", "")

        # Find the test case
        test_cases = prompt_data.get("test_cases", [])
        test_case = next((t for t in test_cases if t["name"] == test_case_name), None)
        if not test_case:
            # Try partial match
            test_case = next((t for t in test_cases if test_case_name.lower() in t["name"].lower()), None)
        if not test_case:
            return ReviewResult(
                module_id=module_id,
                module_title=module_title,
                tier=tier,
                test_case=test_case_name,
            )

        result = ReviewResult(
            module_id=module_id,
            module_title=module_title,
            tier=tier,
            test_case=test_case["name"],
        )

        feedback = ""
        for iteration in range(1, max_iterations + 1):
            if verbose:
                print(f"  Iteration {iteration}...")

            # Build the query
            query = test_case["input"]
            if feedback:
                query = f"{query}\n\n[Previous response had issues. Please improve: {feedback}]"

            start = time.time()
            resp = self.client.query(query, system_prompt=system_prompt)
            elapsed = time.time() - start

            # Detect errors
            errors = self.error_db.detect(resp.text, tier)
            error_count = len(errors)
            critical_count = sum(1 for e in errors if e.severity == "critical")
            passed = error_count == 0

            # Build feedback for next iteration
            if errors:
                fb_parts = []
                for e in errors[:3]:  # Top 3 errors
                    fb_parts.append(f"{e.id}: {e.description} - {e.suggested_fix}")
                feedback = "; ".join(fb_parts)
            else:
                feedback = ""

            it_result = ReviewIteration(
                iteration=iteration,
                test_input=test_case["input"],
                expected=test_case["expected"],
                llm_response=resp.text,
                errors=[{"id": e.id, "severity": e.severity, "description": e.description,
                         "matched": e.matched_text, "fix": e.suggested_fix} for e in errors],
                error_count=error_count,
                critical_count=critical_count,
                passed=passed,
                feedback=feedback,
                response_time=elapsed,
            )
            result.iterations.append(it_result)

            if passed:
                break

        result.final_passed = result.iterations[-1].passed if result.iterations else False
        result.final_error_count = result.iterations[-1].error_count if result.iterations else 0
        result.total_time = sum(it.response_time for it in result.iterations)
        result.improved = (
            len(result.iterations) >= 2 and
            result.iterations[0].error_count > result.iterations[-1].error_count
        )

        return result

    def review_module(self, module_id: int, max_iterations: int = 3, verbose: bool = False) -> List[ReviewResult]:
        """Review all test cases for a module."""
        prompt_data = self.loader.get_prompt(module_id)
        test_cases = prompt_data.get("test_cases", [])
        results = []
        for tc in test_cases:
            if verbose:
                print(f"Reviewing: {tc['name']}")
            result = self.review_test_case(module_id, tc["name"], max_iterations, verbose)
            results.append(result)
        return results

    def print_result(self, result: ReviewResult):
        """Print a formatted review result."""
        print(f"\n{'='*60}")
        print(f"Module {result.module_id}: {result.module_title}")
        print(f"Test: {result.test_case}")
        print(f"Tier: {result.tier}")

        for it in result.iterations:
            status = "✅ PASS" if it.passed else f"❌ FAIL ({it.error_count} errors)"
            print(f"  Iter {it.iteration}: {status} ({it.response_time:.2f}s)")
            if it.errors:
                for e in it.errors:
                    sev = "CRIT" if e["severity"] == "critical" else "WARN"
                    print(f"    [{sev}] {e['id']}: {e['description']}")
            if it.feedback and not it.passed:
                print(f"    Feedback: {it.feedback[:100]}...")

        if result.improved:
            print(f"  📈 Improved from {result.iterations[0].error_count} to {result.final_error_count} errors")
        elif result.first_try_passed:
            print(f"  ✅ First-try pass")
        else:
            print(f"  ❌ Failed after {len(result.iterations)} iterations")

        print(f"  Total time: {result.total_time:.2f}s")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Literacy Prompt Reviewer")
    parser.add_argument("--module", type=int, required=True, help="Module to review")
    parser.add_argument("--test-case", type=str, help="Specific test case name (default: all)")
    parser.add_argument("--model", type=str, default="qwen2.5:3b")
    parser.add_argument("--max-iterations", type=int, default=3)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--output", type=str, help="Save JSON report")
    args = parser.parse_args()

    reviewer = PromptReviewer(model=args.model)

    if not reviewer.client.health_check():
        print("ERROR: Ollama not reachable")
        return

    if args.test_case:
        result = reviewer.review_test_case(
            args.module, args.test_case, args.max_iterations, args.verbose
        )
        reviewer.print_result(result)
    else:
        results = reviewer.review_module(
            args.module, args.max_iterations, args.verbose
        )
        for r in results:
            reviewer.print_result(r)

        # Summary
        passed = sum(1 for r in results if r.final_passed)
        improved = sum(1 for r in results if r.improved)
        first_try = sum(1 for r in results if r.first_try_passed)
        print(f"\n{'='*60}")
        print(f"SUMMARY: {passed}/{len(results)} passed")
        print(f"  First-try pass: {first_try}/{len(results)}")
        print(f"  Self-corrected: {improved}/{len(results)}")

        if args.output:
            data = {
                "module_id": args.module,
                "model": args.model,
                "max_iterations": args.max_iterations,
                "summary": {
                    "total": len(results),
                    "passed": passed,
                    "first_try": first_try,
                    "improved": improved,
                },
                "results": [
                    {
                        "test_case": r.test_case,
                        "final_passed": r.final_passed,
                        "final_error_count": r.final_error_count,
                        "iterations": len(r.iterations),
                        "improved": r.improved,
                        "total_time": r.total_time,
                    }
                    for r in results
                ],
            }
            with open(args.output, "w") as f:
                json.dump(data, f, indent=2)
            print(f"Report saved: {args.output}")


if __name__ == "__main__":
    main()
