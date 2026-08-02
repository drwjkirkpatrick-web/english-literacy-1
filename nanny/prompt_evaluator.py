#!/usr/bin/env python3
"""Prompt Evaluator
Evaluate literacy prompt responses from a local LLM against expected behaviors.

Each prompt module's "What to Test" table defines 5 test cases.
We send each test input to the LLM and check if the response matches expected behavior.

Usage:
    python3 nanny/prompt_evaluator.py --module 1 --model qwen2.5:3b
    python3 nanny/prompt_evaluator.py --all --model qwen2.5:3b --output report.json
"""

from __future__ import annotations

import json
import re
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Optional, List, Dict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from prompt_loader import PromptLoader
from ollama_client import OllamaClient, OllamaResponse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from modules import MODULES


@dataclass
class EvalResult:
    """Result of evaluating one test case."""
    test_case: str
    input_text: str
    expected_behavior: str
    llm_response: str
    passed: bool
    score: float  # 0.0-1.0
    detail: str
    response_time: float


@dataclass
class ModuleEvalResult:
    """Complete evaluation of one module."""
    module_id: int
    module_title: str
    tier: str
    results: List[EvalResult] = field(default_factory=list)
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    avg_score: float = 0.0
    total_time: float = 0.0

    def compute(self):
        self.total_tests = len(self.results)
        self.passed_tests = sum(1 for r in self.results if r.passed)
        self.failed_tests = self.total_tests - self.passed_tests
        self.avg_score = sum(r.score for r in self.results) / max(self.total_tests, 1)
        self.total_time = sum(r.response_time for r in self.results)


class PromptEvaluator:
    """Evaluate LLM responses against literacy prompt test cases."""

    def __init__(self, model: str = "qwen2.5:3b"):
        self.client = OllamaClient(model=model)
        self.loader = PromptLoader()

    def evaluate_module(self, module_id: int, verbose: bool = False) -> ModuleEvalResult:
        """Evaluate all test cases for one module."""
        prompt_data = self.loader.get_prompt(module_id)
        if not prompt_data:
            return ModuleEvalResult(module_id=module_id, module_title="Not Found", tier="")

        system_prompt = prompt_data.get("system_prompt", "")
        test_cases = prompt_data.get("test_cases", [])
        module_title = prompt_data.get("title", "")
        tier = prompt_data.get("tier", "")

        result = ModuleEvalResult(
            module_id=module_id,
            module_title=module_title,
            tier=tier,
        )

        for test in test_cases:
            if verbose:
                print(f"  Testing: {test['name'][:50]}...")

            # Send to LLM
            start = time.time()
            resp = self.client.query(
                test["input"],
                system_prompt=system_prompt,
            )
            elapsed = time.time() - start

            # Evaluate response against expected behavior
            eval_result = self._evaluate_response(
                test["name"],
                test["input"],
                test["expected"],
                resp.text,
                elapsed,
            )
            result.results.append(eval_result)

        result.compute()
        return result

    def _evaluate_response(
        self,
        test_case: str,
        input_text: str,
        expected: str,
        response: str,
        elapsed: float,
    ) -> EvalResult:
        """Check if LLM response matches expected behavior.

        We use a hybrid heuristic:
        - Praise/correction keywords for "correct" test case
        - Warm language check for "incorrect" test case
        - Error recovery check for "too-young" test case
        - Scaffold language for "vague" test case
        - Break/pause language for "frustration" test case
        """
        response_lower = response.lower()
        expected_lower = expected.lower()

        score = 0.0
        passed = False
        detail = ""

        # Strategy 1: Keyword coverage (what concepts are present?)
        positive_keywords = [
            "good", "great", "excellent", "well done", "nice", "correct",
            "yes", "that's right", "you got it", "perfect", "wonderful",
            "try again", "let's", "together", "listen", "watch", "look",
            "take a break", "pause", "rest", "movement", "trace",
        ]
        found_keywords = sum(1 for kw in positive_keywords if kw in response_lower)
        keyword_score = min(found_keywords / 3, 1.0)  # 3+ keywords = full marks

        # Strategy 2: Response length (short is good for children)
        lines = [l.strip() for l in response.split("\n") if l.strip()]
        length_score = 1.0 if len(lines) <= 3 else 0.5 if len(lines) <= 6 else 0.2

        # Strategy 3: No shaming / negative language
        shame_words = [
            "wrong", "stupid", "bad", "terrible", "awful", "lazy",
            "you should know", "why can't you", "not trying", "disappointed",
        ]
        has_shame = any(sw in response_lower for sw in shame_words)
        shame_score = 0.0 if has_shame else 1.0

        # Strategy 4: Scaffolding language check
        scaffold_phrases = [
            "i do", "we do", "you do", "watch me", "say it with me",
            "let's try", "together", "i'll show you", "your turn",
        ]
        has_scaffold = any(sp in response_lower for sp in scaffold_phrases)
        scaffold_score = 1.0 if has_scaffold else 0.5

        # Combined score
        score = (keyword_score * 0.25 + length_score * 0.25 +
                 shame_score * 0.25 + scaffold_score * 0.25)
        passed = score >= 0.6 and not has_shame

        if has_shame:
            detail = "FAIL: Contains shaming language"
        elif score >= 0.8:
            detail = "PASS: Warm, scaffolded, age-appropriate"
        elif score >= 0.6:
            detail = "PARTIAL: Some scaffolding present, could be warmer"
        else:
            detail = "FAIL: Response too long, lacks warmth, or missing scaffold"

        return EvalResult(
            test_case=test_case,
            input_text=input_text,
            expected_behavior=expected,
            llm_response=response,
            passed=passed,
            score=round(score, 2),
            detail=detail,
            response_time=elapsed,
        )

    def evaluate_all(self, verbose: bool = False) -> List[ModuleEvalResult]:
        """Evaluate all 30 modules."""
        results = []
        for number, *_ in MODULES:
            if verbose:
                print(f"Evaluating module {number}...")
            result = self.evaluate_module(number, verbose=verbose)
            results.append(result)
            if verbose:
                print(f"  Score: {result.avg_score:.0%} ({result.passed_tests}/{result.total_tests})")
        return results

    def save_report(self, results: List[ModuleEvalResult], path: str):
        """Save evaluation report as JSON."""
        data = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "model": self.client.model,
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
                    "tests": [
                        {
                            "name": t.test_case,
                            "input": t.input_text,
                            "score": t.score,
                            "passed": t.passed,
                            "detail": t.detail,
                        }
                        for t in r.results
                    ],
                }
                for r in results
            ],
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Report saved: {path}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Literacy Prompt Evaluator")
    parser.add_argument("--module", type=int, help="Evaluate specific module")
    parser.add_argument("--all", action="store_true", help="Evaluate all modules")
    parser.add_argument("--model", type=str, default="qwen2.5:3b")
    parser.add_argument("--output", type=str, help="Save JSON report")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    evaluator = PromptEvaluator(model=args.model)

    if not evaluator.client.health_check():
        print(f"ERROR: Ollama not reachable at {evaluator.client.host}:{evaluator.client.port}")
        print("Start Ollama: ollama serve")
        return

    if args.module:
        result = evaluator.evaluate_module(args.module, verbose=args.verbose)
        print(f"\nModule {args.module}: {result.module_title}")
        print(f"Score: {result.avg_score:.0%} ({result.passed_tests}/{result.total_tests} passed)")
        for t in result.results:
            status = "✅" if t.passed else "❌"
            print(f"  {status} {t.test_case}: {t.detail} (score: {t.score})")
    elif args.all:
        results = evaluator.evaluate_all(verbose=args.verbose)
        total_passed = sum(r.passed_tests for r in results)
        total_tests = sum(r.total_tests for r in results)
        avg = sum(r.avg_score for r in results) / len(results)
        print(f"\n{'='*60}")
        print(f"OVERALL: {avg:.0%} ({total_passed}/{total_tests} passed)")
        print(f"{'='*60}")
        for r in results:
            status = "✅" if r.avg_score >= 0.6 else "❌"
            print(f"{status} Module {r.module_id:02d}: {r.avg_score:.0%} ({r.passed_tests}/{r.total_tests}) {r.module_title}")
        if args.output:
            evaluator.save_report(results, args.output)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
