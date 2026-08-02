#!/usr/bin/env python3
"""Literacy Error Database
Curated error patterns specific to literacy tutoring prompts.

Detects and auto-fixes common failures in LLM-generated tutor responses:
- Shaming language ("wrong", "bad")
- Too complex for age group
- Missing scaffolding stages
- Generic praise instead of specific
- Missing cultural context
- No error recovery strategy

Usage:
    from nanny.literacy_error_db import LiteracyErrorDB
    db = LiteracyErrorDB()
    errors = db.detect("That's wrong. Try again.", tier="foundational")
    for e in errors:
        print(f"{e.id}: {e.description} -> {e.suggested_fix}")
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class LiteracyError:
    """A detected error in a tutor response."""
    id: str
    severity: str  # critical, warning, info
    description: str
    matched_text: str
    suggested_fix: str
    tier_affected: str  # all, foundational, emergent, developing, expanding


class LiteracyErrorDB:
    """Database of literacy-specific error patterns with detection and fixes."""

    def __init__(self):
        self.patterns = self._build_patterns()

    def _build_patterns(self) -> List[dict]:
        """Define all error patterns."""
        return [
            {
                "id": "LIT-001",
                "severity": "critical",
                "description": "Shaming or negative language directed at child",
                "detect": lambda text: self._has_shaming(text),
                "tiers": "all",
                "fix": "Replace with warm, encouraging language. Use specific praise for effort.",
            },
            {
                "id": "LIT-002",
                "severity": "critical",
                "description": "Response too long for age group (more than 3 sentences for ages 5-6)",
                "detect": lambda text: self._too_long(text, max_sentences=3),
                "tiers": "foundational",
                "fix": "Shorten to 1-3 sentences maximum. Use simple words.",
            },
            {
                "id": "LIT-003",
                "severity": "warning",
                "description": "Missing scaffolding language (no I-do/We-do/You-do cues)",
                "detect": lambda text: not self._has_scaffold(text),
                "tiers": "all",
                "fix": "Add scaffold cues: 'Watch me...', 'Say it with me...', 'Now you try...'",
            },
            {
                "id": "LIT-004",
                "severity": "warning",
                "description": "Generic praise instead of specific, effort-focused praise",
                "detect": lambda text: self._generic_praise(text),
                "tiers": "all",
                "fix": "Replace 'good job' with specific praise: 'I heard your strong /m/ sound!'",
            },
            {
                "id": "LIT-005",
                "severity": "warning",
                "description": "Missing local cultural context (no Kenyan/East African anchors)",
                "detect": lambda text: not self._has_local_context(text),
                "tiers": "all",
                "fix": "Add local context: maziwa, simba, shamba, boda-boda, ugali, watoto",
            },
            {
                "id": "LIT-006",
                "severity": "critical",
                "description": "No error recovery strategy when child makes mistake",
                "detect": lambda text: not self._has_error_recovery(text),
                "tiers": "all",
                "fix": "Add warm correction: 'Let's look at this again. It says /mmm/ like maziwa.'",
            },
            {
                "id": "LIT-007",
                "severity": "warning",
                "description": "Response includes abstract concepts inappropriate for age group",
                "detect": lambda text: self._too_abstract(text),
                "tiers": "foundational,emergent",
                "fix": "Use concrete, sensory language. Avoid 'phoneme', 'grapheme', 'decode' with 5-6 year olds.",
            },
            {
                "id": "LIT-008",
                "severity": "info",
                "description": "Missing Swahili bridge word when teaching sounds",
                "detect": lambda text: self._teaching_sound_without_swahili(text),
                "tiers": "foundational",
                "fix": "Add Swahili anchor: /m/ like maziwa, /s/ like simba, /w/ like watoto",
            },
            {
                "id": "LIT-009",
                "severity": "warning",
                "description": "No movement or sensory activity suggested for fatigue",
                "detect": lambda text: self._fatigue_without_activity(text),
                "tiers": "all",
                "fix": "Suggest movement: 'Stand up and trace the letter in the air!'",
            },
            {
                "id": "LIT-010",
                "severity": "critical",
                "description": "Response asks child to read/write without first modeling",
                "detect": lambda text: self._demands_without_model(text),
                "tiers": "foundational,emergent",
                "fix": "Always model first: 'Watch me. I say /mmm/. Now you try.'",
            },
        ]

    # ── Detection helpers ──────────────────────────────────────────────

    def _has_shaming(self, text: str) -> bool:
        shame_words = [
            r"\bwrong\b", r"\bbad\b", r"\bstupid\b", r"\bterrible\b",
            r"\bawful\b", r"\blazy\b", r"\byou should know\b",
            r"\bwhy can't you\b", r"\bnot trying\b",
            r"\bdisappoint\w*\b", r"\bnot good enough\b",
        ]
        text_lower = text.lower()
        return any(re.search(sw, text_lower) for sw in shame_words)

    def _too_long(self, text: str, max_sentences: int) -> bool:
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        return len(sentences) > max_sentences

    def _has_scaffold(self, text: str) -> bool:
        scaffold = [r"\bwatch me\b", r"\bsay it with me\b", r"\bnow you try\b",
                    r"\blet's try\b", r"\btogether\b", r"\bi do\b", r"\bwe do\b",
                    r"\byou do\b", r"\bi'll show you\b", r"\byour turn\b"]
        text_lower = text.lower()
        return any(re.search(s, text_lower) for s in scaffold)

    def _generic_praise(self, text: str) -> bool:
        generic = [r"\bgood job\b", r"\bwell done\b", r"\bnice work\b",
                   r"\bgreat job\b"]
        text_lower = text.lower()
        # Has generic praise AND no specific praise
        has_generic = any(re.search(g, text_lower) for g in generic)
        specific = [r"\bi heard\b", r"\bi like how\b", r"\byour strong\b",
                    r"\bjust right\b", r"\bexactly\b", r"\bperfect /\w+/\b"]
        has_specific = any(re.search(s, text_lower) for s in specific)
        return has_generic and not has_specific

    def _has_local_context(self, text: str) -> bool:
        local_words = ["maziwa", "simba", "shamba", "ugali", "watoto",
                       "boda", "jiko", "sukuma", "kenya", "rafiki", "nchi"]
        text_lower = text.lower()
        return any(word in text_lower for word in local_words)

    def _has_error_recovery(self, text: str) -> bool:
        recovery = [r"\blet's look\b", r"\blet's try again\b", r"\bsay it with me\b",
                    r"\bwatch my mouth\b", r"\blisten carefully\b", r"\bone more time\b",
                    r"\btrace\b", r"\btry again\b"]
        text_lower = text.lower()
        return any(re.search(r, text_lower) for r in recovery)

    def _too_abstract(self, text: str) -> bool:
        abstract_words = ["phoneme", "grapheme", "decode", "morpheme",
                          "phonological awareness", "orthographic", "grapheme-phoneme"]
        text_lower = text.lower()
        return any(word in text_lower for word in abstract_words)

    def _teaching_sound_without_swahili(self, text: str) -> bool:
        text_lower = text.lower()
        teaching_sound = bool(re.search(r"/[a-z]/", text_lower) or "sound" in text_lower)
        has_swahili = bool(re.search(r"\b(maziwa|simba|watoto|rafiki|nchi)\b", text_lower))
        return teaching_sound and not has_swahili

    def _fatigue_without_activity(self, text: str) -> bool:
        text_lower = text.lower()
        mentions_break = "break" in text_lower or "tired" in text_lower or "rest" in text_lower
        has_activity = "trace" in text_lower or "stand" in text_lower or "clap" in text_lower or "move" in text_lower
        return mentions_break and not has_activity

    def _demands_without_model(self, text: str) -> bool:
        text_lower = text.lower()
        demands = bool(re.search(r"\b(read|write|spell)\b", text_lower))
        models = bool(re.search(r"\b(watch me|i say|listen|i do|say it with me)\b", text_lower))
        return demands and not models

    # ── Public API ─────────────────────────────────────────────────────

    def detect(self, response: str, tier: str = "all") -> List[LiteracyError]:
        """Detect all errors in a tutor response."""
        errors = []
        for pat in self.patterns:
            # Check tier applicability
            if pat["tiers"] != "all" and tier not in pat["tiers"].split(","):
                continue
            if pat["detect"](response):
                # Find the matched text for reporting
                matched = self._extract_match(response, pat["id"])
                errors.append(LiteracyError(
                    id=pat["id"],
                    severity=pat["severity"],
                    description=pat["description"],
                    matched_text=matched,
                    suggested_fix=pat["fix"],
                    tier_affected=pat["tiers"],
                ))
        return errors

    def _extract_match(self, text: str, error_id: str) -> str:
        """Extract the specific text that triggered the error."""
        # Simple extraction — first sentence containing a trigger word
        sentences = re.split(r'(?<=[.!?])\s+', text)
        trigger_words = {
            "LIT-001": ["wrong", "bad", "stupid"],
            "LIT-002": [],
            "LIT-003": [],
            "LIT-004": ["good job", "well done"],
            "LIT-005": [],
            "LIT-006": [],
            "LIT-007": ["phoneme", "grapheme"],
            "LIT-008": [],
            "LIT-009": [],
            "LIT-010": [],
        }
        words = trigger_words.get(error_id, [])
        text_lower = text.lower()
        for word in words:
            if word in text_lower:
                for sent in sentences:
                    if word in sent.lower():
                        return sent[:100]
        return text[:100]

    def auto_fix(self, response: str, tier: str = "all") -> str:
        """Apply automatic fixes to a response."""
        errors = self.detect(response, tier)
        fixed = response
        for err in errors:
            if err.severity == "critical":
                # For shaming, completely replace with generic warm response
                if err.id == "LIT-001":
                    fixed = "Let's try again together. You are learning!"
                elif err.id == "LIT-006":
                    fixed += "\nLet's look at this part again. Say it with me."
        return fixed

    def get_stats(self, responses: List[str], tier: str = "all") -> dict:
        """Get aggregate error statistics across multiple responses."""
        all_errors = []
        for resp in responses:
            all_errors.extend(self.detect(resp, tier))
        from collections import Counter
        counts = Counter(e.id for e in all_errors)
        severity_counts = Counter(e.severity for e in all_errors)
        return {
            "total_responses": len(responses),
            "total_errors": len(all_errors),
            "error_counts": dict(counts),
            "severity_counts": dict(severity_counts),
            "most_common": counts.most_common(3),
        }


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Literacy Error DB")
    parser.add_argument("--detect", type=str, help="Text to analyze")
    parser.add_argument("--tier", type=str, default="all", choices=["all", "foundational", "emergent", "developing", "expanding"])
    parser.add_argument("--auto-fix", action="store_true", help="Apply auto-fixes")
    args = parser.parse_args()

    db = LiteracyErrorDB()
    if args.detect:
        errors = db.detect(args.detect, args.tier)
        if errors:
            print(f"Found {len(errors)} error(s):")
            for e in errors:
                print(f"  [{e.severity.upper()}] {e.id}: {e.description}")
                print(f"    Matched: '{e.matched_text}'")
                print(f"    Fix: {e.suggested_fix}")
        else:
            print("No errors detected. Response looks good!")
        if args.auto_fix:
            fixed = db.auto_fix(args.detect, args.tier)
            print(f"\nAuto-fixed:\n{fixed}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
