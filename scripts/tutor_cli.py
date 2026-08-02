#!/usr/bin/env python3
"""
Interactive CLI Tutor
Loads prompt modules, uses TTS for precached phrases, manages scaffold state,
and records progress to the tracker database.

Usage:
    python3 scripts/tutor_cli.py --student Wanjiku_Muthoni --module 1
    python3 scripts/tutor_cli.py --student Wanjiku_Muthoni --module 1 --no-tts
    python3 scripts/tutor_cli.py --student Wanjiku_Muthoni --next
"""

import os
import sys
import argparse
import sqlite3
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from modules import MODULES

# Import our subsystems
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from error_detector import ErrorDetector
from scaffold_state_machine import ScaffoldStateMachine
from tts_engine import TTSEngine

TRACKER_DIR = os.path.join(os.path.dirname(__file__), "..", "tracker")
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")


class InteractiveTutor:
    """Main tutoring session orchestrator."""

    def __init__(self, student_slug: str, module_id: int, use_tts: bool = True):
        self.student_slug = student_slug
        self.module_id = module_id
        self.use_tts = use_tts
        self.detector = ErrorDetector()
        self.tts = TTSEngine() if use_tts else None
        self._load_module_info()

    def _load_module_info(self):
        for number, slug, title, tier, age, skill in MODULES:
            if number == self.module_id:
                self.module_slug = slug
                self.module_title = title
                self.tier = tier
                self.age_band = age
                self.skill = skill
                return
        raise ValueError(f"Module {self.module_id} not found")

    def _load_system_prompt(self) -> str:
        path = os.path.join(PROMPTS_DIR, f"{self.module_id:02d}-{self.module_slug}.md")
        if not os.path.exists(path):
            return f"Module {self.module_id} system prompt not found."
        with open(path, "r") as f:
            content = f.read()
        # Extract fenced code block
        import re
        match = re.search(r"```(.*?)```", content, re.DOTALL)
        if match:
            return match.group(1).strip()
        return content

    def _get_precached_phrases(self) -> list:
        """Load phrases from SQLite for this module."""
        db_path = os.path.join(ASSETS_DIR, "phrases.db")
        if not os.path.exists(db_path):
            return []
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("""
            SELECT phrase_text, phrase_type, audio_path
            FROM phrases
            WHERE module_id = ?
            ORDER BY phrase_type, id
        """, (self.module_id,))
        rows = c.fetchall()
        conn.close()
        return rows

    def _speak(self, text: str, audio_filename: str = None):
        """Speak text via TTS or print."""
        if self.use_tts and self.tts and audio_filename:
            path = self.tts.speak(text, audio_filename)
            if path:
                self.tts.play(os.path.basename(path))
            else:
                print(f"[TTS: {text}]")
        else:
            print(f"[Tutor says]: {text}")

    def run_session(self):
        """Run an interactive tutoring session."""
        print(f"\n{'='*60}")
        print(f"  English Literacy Tutor")
        print(f"  Student: {self.student_slug}")
        print(f"  Module {self.module_id}: {self.module_title}")
        print(f"  Tier: {self.tier} | Age: {self.age_band}")
        print(f"{'='*60}\n")

        # Initialize state machine
        sm = ScaffoldStateMachine(self.module_id, self.tier, self.student_slug)
        sm.start()

        # Load precached phrases
        phrases = self._get_precached_phrases()
        instruction_phrases = [p for p in phrases if p[1] == "instruction"]
        word_phrases = [p for p in phrases if p[1] in ("word", "letter_sound")]
        praise_phrases = [p for p in phrases if p[1] == "praise"]
        correction_phrases = [p for p in phrases if p[1] == "correction"]
        transition_phrases = [p for p in phrases if p[1] == "transition"]

        # Session loop
        current_word_idx = 0
        fatigue_count = 0
        recent_responses = []

        while sm.session.current_state.name not in ("PROMOTION", "COMPLETE"):
            action = sm.get_next_action()
            print(f"\n--- State: {sm.session.current_state.name} ---")
            print(f"Action: {action['message']}")

            state = sm.session.current_state.name

            if state == "MODELING":
                # Tutor demonstrates
                if word_phrases and current_word_idx < len(word_phrases):
                    text, ptype, audio = word_phrases[current_word_idx]
                    print(f"[Modeling] Listen to this: '{text}'")
                    self._speak(text, os.path.basename(audio) if audio else None)
                    print("(Press Enter when ready to try together)")
                    input()
                else:
                    print("[No more words in this module]")
                    break

            elif state == "GUIDED_PRACTICE":
                if word_phrases and current_word_idx < len(word_phrases):
                    text, ptype, audio = word_phrases[current_word_idx]
                    print(f"\n[Guided] Let's try together: '{text}'")
                    self._speak(text, os.path.basename(audio) if audio else None)
                    user_input = input("Your turn (type what you hear, or 'help'): ").strip()
                    recent_responses.append(user_input)

                    if user_input.lower() in ("help", "i don't know", "?"):
                        sm.handle_response(user_input, error_pattern=None, fatigue=False)
                        print("[Tutor repeats the model]")
                        continue

                    # Check fatigue
                    is_fatigued = self.detector.detect_fatigue(user_input, recent_responses)
                    if is_fatigued:
                        fatigue_count += 1
                        print("[Fatigue detected — offering a break]")

                    # Classify error
                    result = self.detector.classify(text, user_input)
                    print(f"  Result: {result.pattern} (confidence: {result.confidence:.2f})")

                    if result.pattern == "correct":
                        sm.handle_response(user_input, error_pattern=None, fatigue=is_fatigued)
                        # Praise
                        if praise_phrases:
                            praise = praise_phrases[current_word_idx % len(praise_phrases)]
                            print(f"  [Praise]: {praise[0]}")
                    else:
                        sm.handle_response(user_input, error_pattern=result.pattern, fatigue=is_fatigued)
                        # Correction
                        if correction_phrases:
                            corr = correction_phrases[current_word_idx % len(correction_phrases)]
                            print(f"  [Correction]: {corr[0]}")
                        print(f"  [Suggestion]: {result.suggestion}")
                else:
                    break

            elif state == "INDEPENDENT":
                if word_phrases and current_word_idx < len(word_phrases):
                    text, ptype, audio = word_phrases[current_word_idx]
                    print(f"\n[Independent] Now YOU try: '{text}'")
                    user_input = input("Your answer: ").strip()
                    recent_responses.append(user_input)

                    result = self.detector.classify(text, user_input)
                    is_fatigued = self.detector.detect_fatigue(user_input, recent_responses)

                    if result.pattern == "correct":
                        sm.handle_response(user_input, error_pattern=None, fatigue=is_fatigued)
                    else:
                        sm.handle_response(user_input, error_pattern=result.pattern, fatigue=is_fatigued)
                        if correction_phrases:
                            corr = correction_phrases[current_word_idx % len(correction_phrases)]
                            print(f"  [Correction]: {corr[0]}")
                else:
                    break

            elif state == "CHECKING":
                # Evaluate whether to promote or loop
                print(f"\n[Checking] Current accuracy: {sm.session.accuracy:.0%}")
                print(f"  Correct: {sm.session.correct_count}, Errors: {sm.session.error_count}")
                # Auto-check
                if sm.session.promotion_ready or sm._check_promotion():
                    print("  [Promotion criteria MET!]")
                    sm.session.transition(sm.session.current_state.__class__(9), "promotion_triggered", "Ready for next module")
                else:
                    print("  [Needs more practice — looping back]")
                    sm.handle_response("checked", error_pattern=None)

            elif state == "ERROR_RECOVERY":
                print("\n[Re-modeling]")
                if word_phrases and current_word_idx < len(word_phrases):
                    text, ptype, audio = word_phrases[current_word_idx]
                    print(f"  Let's look at '{text}' again.")
                    self._speak(text, os.path.basename(audio) if audio else None)
                print("(Press Enter when ready to try)")
                input()
                # After re-modeling, treat as a guided practice attempt
                sm.handle_response("remodeled", error_pattern=None)

            elif state == "BREAK":
                print("\n[BREAK TIME]")
                print("  Stand up! Trace a letter in the air.")
                print("  Count to 10 together.")
                print("  (Press Enter when ready to continue)")
                input()
                sm.end_break()

            # Advance word index if we were correct in independent or promotion
            if sm.session.current_state.name in ("CHECKING", "PROMOTION") and result.pattern == "correct":
                current_word_idx += 1
                recent_responses = []  # Reset fatigue window

            # Safety: max attempts
            if sm.session.total_attempts > 30:
                print("\n[Maximum attempts reached. Ending session.]")
                sm.force_complete()
                break

        # Session summary
        print(f"\n{'='*60}")
        print(f"  SESSION COMPLETE")
        print(f"  Final state: {sm.session.current_state.name}")
        print(f"  Accuracy: {sm.session.accuracy:.0%}")
        print(f"  Correct: {sm.session.correct_count} | Errors: {sm.session.error_count}")
        print(f"{'='*60}")

        # Save to tracker
        self._save_session(sm)

    def _save_session(self, sm: ScaffoldStateMachine):
        """Export session data to progress tracker."""
        tracker_path = os.path.join(TRACKER_DIR, "progress_tracker.py")
        if not os.path.exists(tracker_path):
            print("[Tracker not found — session not saved to DB]")
            return

        sys.path.insert(0, TRACKER_DIR)
        from progress_tracker import ProgressTracker

        tracker = ProgressTracker()
        # Record each event as an attempt
        for event in sm.session.events:
            if event.trigger in ("module_started", "forced_complete", "promotion_triggered"):
                continue
            # Simplified: we don't have per-event target/response, but we save the session summary
            pass

        # End session with summary
        result = tracker.end_session(
            self.student_slug,
            self.module_id,
            json.dumps(sm.export_session())
        )
        print(f"  Saved to tracker: accuracy={result['accuracy']:.0%}, rubric={result['rubric']}")
        tracker.close()


def get_student_next_module(student_slug: str) -> int:
    """Look up student's current module from tracker DB."""
    db_path = os.path.join(TRACKER_DIR, "progress.db")
    if not os.path.exists(db_path):
        return 1
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT current_module FROM students WHERE slug = ?", (student_slug,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else 1


def main():
    parser = argparse.ArgumentParser(description="English Literacy Interactive Tutor")
    parser.add_argument("--student", type=str, required=True, help="Student slug (e.g., Wanjiku_Muthoni)")
    parser.add_argument("--module", type=int, help="Module number (1-30)")
    parser.add_argument("--next", action="store_true", help="Use student's next module from tracker")
    parser.add_argument("--no-tts", action="store_true", help="Disable TTS (text-only mode)")
    args = parser.parse_args()

    module_id = args.module
    if args.next:
        module_id = get_student_next_module(args.student)
        print(f"Resuming student at module {module_id}")

    if not module_id:
        print("--module or --next required")
        return

    tutor = InteractiveTutor(
        student_slug=args.student,
        module_id=module_id,
        use_tts=not args.no_tts
    )
    tutor.run_session()


if __name__ == "__main__":
    main()
