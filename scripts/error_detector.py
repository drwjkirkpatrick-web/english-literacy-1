#!/usr/bin/env python3
"""
Error Pattern Detector
Classifies student literacy errors for targeted scaffold responses.

Patterns:
    substitution        — Replaced a sound/letter/word with another (e.g., /b/ for /d/)
    omission            — Left out a sound/letter/word
    insertion           — Added an extra sound/letter/word
    reversal            — Reversed letter order or sound order
    phonological_gap  — Doesn't know the sound-letter correspondence
    comprehension_gap — Can decode but doesn't understand meaning
    unknown             — Cannot classify
    correct             — No error (special value)

Usage:
    from scripts.error_detector import ErrorDetector
    detector = ErrorDetector()
    pattern = detector.classify(target="cat", response="bat")
    # Returns: {"pattern": "substitution", "confidence": 0.9, "details": "First sound /c/ → /b/"}
"""

import re
from difflib import SequenceMatcher
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class ErrorResult:
    pattern: str
    confidence: float  # 0.0 - 1.0
    details: str
    suggestion: str  # What the tutor should do


class ErrorDetector:
    """Heuristic-based error classification for early literacy."""

    def __init__(self):
        # Common confusable letters (visual or phonological)
        self.confusable_pairs = {
            "b": ["d", "p"],
            "d": ["b", "p"],
            "p": ["b", "d"],
            "m": ["n"],
            "n": ["m"],
            "u": ["n", "v"],
            "v": ["u"],
            "w": ["v", "m"],
            "f": ["v"],
            "s": ["z", "c"],
            "c": ["s", "k"],
            "k": ["c"],
            "g": ["j"],
            "j": ["g"],
            "e": ["i"],
            "i": ["e", "l"],
            "a": ["e", "o"],
            "o": ["a", "u"],
        }

        # Common word confusions (phonological neighbors)
        self.word_confusions = {
            "the": ["they", "then", "there"],
            "and": ["an", "ant"],
            "is": ["it", "in", "as"],
            "to": ["too", "two", "do"],
            "go": ["no", "so"],
            "cat": ["bat", "hat", "mat", "cut"],
            "dog": ["log", "dig", "dug"],
            "sun": ["son", "sin", "fun"],
        }

    def classify(self, target: str, response: str, context: Optional[str] = None) -> ErrorResult:
        """Classify the error pattern between target and response."""
        target_lower = target.strip().lower()
        response_lower = response.strip().lower()

        # Exact match = correct
        if target_lower == response_lower:
            return ErrorResult(
                pattern="correct",
                confidence=1.0,
                details="Exact match",
                suggestion="Continue to next item."
            )

        # Single letter sound
        if len(target_lower) == 1 and len(response_lower) == 1:
            return self._classify_single_letter(target_lower, response_lower)

        # CVC or short word
        if len(target_lower) <= 5:
            return self._classify_short_word(target_lower, response_lower)

        # Longer word or sentence
        return self._classify_longer(target_lower, response_lower)

    def _classify_single_letter(self, target: str, response: str) -> ErrorResult:
        """Classify errors in single letter sound naming."""
        if response in self.confusable_pairs.get(target, []):
            return ErrorResult(
                pattern="reversal",
                confidence=0.85,
                details=f"Letter {target} confused with {response} (visual similarity)",
                suggestion=f"Trace {target} in sand. Say '{target}' while looking at it."
            )
        # Named the letter name instead of sound (e.g., "bee" for /b/)
        if response == target + "ee" or response == target + "i":
            return ErrorResult(
                pattern="phonological_gap",
                confidence=0.80,
                details=f"Said letter name '{response}' instead of sound /{target}/",
                suggestion=f"Remember: we say the SOUND, not the name. /{target}/ like 'baba'."
            )
        # Random wrong sound
        return ErrorResult(
            pattern="phonological_gap",
            confidence=0.70,
            details=f"Letter {target} sound was not known",
            suggestion=f"Let's look at {target} together. It says /{target}/."
        )

    def _classify_short_word(self, target: str, response: str) -> ErrorResult:
        """Classify errors in CVC or short words."""
        # Check for reversal of letters
        if len(target) == len(response) and response[::-1] == target:
            return ErrorResult(
                pattern="reversal",
                confidence=0.90,
                details="Letters completely reversed",
                suggestion="Point to each letter left-to-right. Sound out together."
            )

        # Find differences
        sm = SequenceMatcher(None, target, response)
        ops = sm.get_opcodes()
        diffs = [op for op in ops if op[0] != 'equal']

        if not diffs:
            # Should have been caught by exact match
            return ErrorResult("correct", 1.0, "Match", "Continue.")

        # Check substitution (replace one letter)
        replace_ops = [op for op in diffs if op[0] == 'replace']
        if len(replace_ops) == 1 and len(target) == len(response):
            i, j = replace_ops[0][1], replace_ops[0][2]
            wrong = response[i:j]
            correct = target[i:j]
            if len(correct) == 1 and len(wrong) == 1:
                return ErrorResult(
                    pattern="substitution",
                    confidence=0.90,
                    details=f"Letter {i+1}: /{correct}/ replaced with /{wrong}/",
                    suggestion=f"Listen: {target[0]}-{target[1]}-{target[2]}. Say it with me."
                )

        # Check omission
        delete_ops = [op for op in diffs if op[0] == 'delete']
        if delete_ops:
            i, j = delete_ops[0][1], delete_ops[0][2]
            missing = target[i:j]
            return ErrorResult(
                pattern="omission",
                confidence=0.85,
                details=f"Sound / letter '{missing}' was left out",
                suggestion=f"Don't forget the /{missing}/ sound. Let's say it: {target}."
            )

        # Check insertion
        insert_ops = [op for op in diffs if op[0] == 'insert']
        if insert_ops:
            i, j = insert_ops[0][3], insert_ops[0][4]
            extra = response[i:j]
            return ErrorResult(
                pattern="insertion",
                confidence=0.85,
                details=f"Extra sound / letter '{extra}' was added",
                suggestion=f"You said '{extra}' extra. Let's try again: {target}."
            )

        # Phonological neighbor word confusion
        if target in self.word_confusions and response in self.word_confusions[target]:
            return ErrorResult(
                pattern="phonological_gap",
                confidence=0.80,
                details=f"Confused with phonological neighbor '{response}'",
                suggestion=f"Listen carefully: {target[0]}-{target[1]}-{target[2] if len(target) > 2 else ''}."
            )

        # General phonological gap
        return ErrorResult(
            pattern="phonological_gap",
            confidence=0.65,
            details=f"Response '{response}' does not match target '{target}'",
            suggestion="Sound out each letter together, then blend."
        )

    def _classify_longer(self, target: str, response: str) -> ErrorResult:
        """Classify errors in sentences or longer words."""
        target_words = target.split()
        response_words = response.split()

        # Check for comprehension gap — words are there but don't make sense
        if len(target_words) == len(response_words):
            # Might be reading with poor comprehension — check if words are similar
            word_matches = sum(1 for t, r in zip(target_words, response_words)
                               if self._fuzzy_match(t, r))
            if word_matches / len(target_words) > 0.5:
                # Mostly correct words but maybe not understanding
                return ErrorResult(
                    pattern="comprehension_gap",
                    confidence=0.60,
                    details="Words decoded but meaning may be unclear",
                    suggestion="Tell me: what does that sentence mean?"
                )

        # Multiple word errors — likely fluency or phonological gap
        return ErrorResult(
            pattern="phonological_gap",
            confidence=0.60,
            details="Multiple word errors in longer text",
            suggestion="Let's read it together. Point to each word as we say it."
        )

    def _fuzzy_match(self, a: str, b: str, threshold: float = 0.7) -> bool:
        return SequenceMatcher(None, a.lower(), b.lower()).ratio() >= threshold

    def detect_fatigue(self, response: str, recent_history: list) -> bool:
        """Detect fatigue signals in student response."""
        fatigue_indicators = [
            "i don't know", "idk", "hard", "difficult", "tired",
            "bored", "stop", "no more", "too hard", "give up",
            "this is hard", "i can't", "i cannot",
        ]
        response_lower = response.lower().strip()
        if any(ind in response_lower for ind in fatigue_indicators):
            return True

        # Repeated non-responses or very short responses after several attempts
        if len(recent_history) >= 3:
            last_three = recent_history[-3:]
            if all(len(r.strip()) < 3 for r in last_three):
                return True

        return False

    def classify_comprehension(self, question: str, answer: str, expected_keywords: list) -> ErrorResult:
        """Classify comprehension errors (for reading comprehension modules)."""
        answer_lower = answer.lower()
        matched = sum(1 for kw in expected_keywords if kw.lower() in answer_lower)
        if len(expected_keywords) == 0:
            confidence = 0.5
        else:
            confidence = matched / len(expected_keywords)

        if confidence >= 0.7:
            return ErrorResult(
                pattern="correct",
                confidence=confidence,
                details="Comprehension demonstrated",
                suggestion="Excellent! Can you tell me more?"
            )
        elif confidence >= 0.3:
            return ErrorResult(
                pattern="comprehension_gap",
                confidence=1.0 - confidence,
                details="Partial comprehension",
                suggestion="You're on the right track. Let's find the answer in the story."
            )
        else:
            return ErrorResult(
                pattern="comprehension_gap",
                confidence=1.0,
                details="No comprehension demonstrated",
                suggestion="Let's reread the story together. Find the part that answers the question."
            )


if __name__ == "__main__":
    d = ErrorDetector()

    test_cases = [
        ("cat", "bat"),
        ("dog", "dg"),
        ("sun", "soon"),
        ("m", "n"),
        ("the", "they"),
    ]

    print("Error Detector Demo")
    print("=" * 50)
    for target, response in test_cases:
        result = d.classify(target, response)
        print(f"Target: '{target}' | Response: '{response}'")
        print(f"  Pattern: {result.pattern} (confidence: {result.confidence:.2f})")
        print(f"  Details: {result.details}")
        print(f"  Suggest: {result.suggestion}")
        print()
