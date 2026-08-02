#!/usr/bin/env python3
"""
Test Suite for All Improvements
Validates that TTS, state machine, error detector, tracker, and tutor work together.

Usage:
    python3 tests/test_improvements.py
"""

import sys
import os
import unittest
import tempfile
import json

# Add paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tracker"))

from error_detector import ErrorDetector, ErrorResult
from scaffold_state_machine import ScaffoldStateMachine, ScaffoldState
from progress_tracker import ProgressTracker, init_db, get_rubric_level
from prompt_loader import PromptLoader


class TestErrorDetector(unittest.TestCase):
    def setUp(self):
        self.d = ErrorDetector()

    def test_correct_match(self):
        r = self.d.classify("cat", "cat")
        self.assertEqual(r.pattern, "correct")

    def test_substitution(self):
        r = self.d.classify("cat", "bat")
        self.assertEqual(r.pattern, "substitution")
        self.assertGreater(r.confidence, 0.8)

    def test_omission(self):
        r = self.d.classify("dog", "dg")
        self.assertEqual(r.pattern, "omission")

    def test_insertion(self):
        r = self.d.classify("sun", "sune")
        self.assertEqual(r.pattern, "insertion")

    def test_substitution_longer(self):
        r = self.d.classify("sun", "soon")
        self.assertIn(r.pattern, ["substitution", "phonological_gap"])

    def test_reversal(self):
        r = self.d.classify("m", "n")
        self.assertEqual(r.pattern, "reversal")

    def test_fatigue_detection(self):
        self.assertTrue(self.d.detect_fatigue("this is hard", []))
        self.assertFalse(self.d.detect_fatigue("cat", []))
        self.assertTrue(self.d.detect_fatigue("x", ["a", "b", "c"]))


class TestScaffoldStateMachine(unittest.TestCase):
    def setUp(self):
        self.sm = ScaffoldStateMachine(module_id=1, tier="foundational", student_id="test_001")

    def test_initial_state(self):
        self.assertEqual(self.sm.session.current_state, ScaffoldState.IDLE)

    def test_start_transitions_to_modeling(self):
        self.sm.start()
        self.assertEqual(self.sm.session.current_state, ScaffoldState.MODELING)

    def test_correct_in_modeling_goes_to_guided(self):
        self.sm.start()
        self.sm.handle_response("a", error_pattern=None)
        self.assertEqual(self.sm.session.current_state, ScaffoldState.GUIDED_PRACTICE)

    def test_two_correct_in_guided_goes_to_independent(self):
        self.sm.start()
        self.sm.handle_response("a", error_pattern=None)  # MODELING -> GUIDED
        self.sm.handle_response("a", error_pattern=None)  # GUIDED -> INDEPENDENT (2 consecutive correct)
        self.assertEqual(self.sm.session.current_state, ScaffoldState.INDEPENDENT)

    def test_correct_in_independent_goes_to_checking(self):
        self.sm.start()
        self.sm.handle_response("a", error_pattern=None)  # MODELING -> GUIDED
        self.sm.handle_response("a", error_pattern=None)  # GUIDED -> INDEPENDENT
        self.sm.handle_response("a", error_pattern=None)  # INDEPENDENT -> CHECKING
        self.assertEqual(self.sm.session.current_state, ScaffoldState.CHECKING)

    def test_fatigue_goes_to_break(self):
        self.sm.start()
        self.sm.handle_response("i don't know", error_pattern=None, fatigue=True)
        self.assertEqual(self.sm.session.current_state, ScaffoldState.BREAK)

    def test_break_returns_to_guided(self):
        self.sm.start()
        self.sm.handle_response("tired", error_pattern=None, fatigue=True)
        self.sm.end_break()
        self.assertEqual(self.sm.session.current_state, ScaffoldState.GUIDED_PRACTICE)

    def test_promotion_threshold(self):
        self.sm.start()
        # Simulate many correct responses
        for _ in range(12):
            self.sm.handle_response("a", error_pattern=None)
        # After checking, should eventually hit promotion or complete
        # We need to handle the state transitions through GUIDED -> INDEPENDENT -> CHECKING
        states = [e.to_state.name for e in self.sm.session.events]
        self.assertIn("PROMOTION", states)


class TestProgressTracker(unittest.TestCase):
    def setUp(self):
        # Use temp DB
        import progress_tracker as pt
        self.orig_db = pt.DB_PATH
        self.temp_dir = tempfile.mkdtemp()
        pt.DB_PATH = os.path.join(self.temp_dir, "test_progress.db")
        os.makedirs(os.path.dirname(pt.DB_PATH), exist_ok=True)
        init_db()
        self.tracker = ProgressTracker()

    def tearDown(self):
        self.tracker.close()
        import progress_tracker as pt
        pt.DB_PATH = self.orig_db

    def test_add_student(self):
        slug = self.tracker.add_student("Test Child", age=7, grade="Grade 1", school="Test School")
        self.assertEqual(slug, "test_child")

    def test_record_attempt(self):
        self.tracker.add_student("Test Child", age=7)
        self.tracker.record_attempt("test_child", 1, "cat", "bat", False, "substitution", "GUIDED_PRACTICE")
        report = self.tracker.get_student_report("test_child")
        self.assertEqual(report["total_attempts"], 1)

    def test_end_session_calculates_accuracy(self):
        self.tracker.add_student("Test Child", age=7)
        self.tracker.record_attempt("test_child", 1, "cat", "cat", True, None, "GUIDED_PRACTICE")
        self.tracker.record_attempt("test_child", 1, "hat", "bat", False, "substitution", "GUIDED_PRACTICE")
        result = self.tracker.end_session("test_child", 1, "{}")
        self.assertEqual(result["accuracy"], 0.5)
        self.assertEqual(result["rubric"], "AE")

    def test_rubric_levels(self):
        self.assertEqual(get_rubric_level(0.85), "EE")
        self.assertEqual(get_rubric_level(0.70), "ME")
        self.assertEqual(get_rubric_level(0.45), "AE")
        self.assertEqual(get_rubric_level(0.20), "BE")

    def test_badge_awarded(self):
        self.tracker.add_student("Test Child", age=7)
        # Simulate ME/EE sessions
        for _ in range(2):
            self.tracker.record_attempt("test_child", 1, "cat", "cat", True, None, "GUIDED_PRACTICE")
            self.tracker.record_attempt("test_child", 1, "hat", "hat", True, None, "GUIDED_PRACTICE")
            self.tracker.record_attempt("test_child", 1, "mat", "mat", True, None, "INDEPENDENT")
            self.tracker.end_session("test_child", 1, "{}")
        report = self.tracker.get_student_report("test_child")
        self.assertTrue(len(report["badges"]) > 0)


class TestPromptLoader(unittest.TestCase):
    def setUp(self):
        self.loader = PromptLoader()

    def test_loads_all_modules(self):
        self.assertEqual(len(self.loader.prompts), 30)

    def test_extracts_system_prompts(self):
        for mid in range(1, 31):
            p = self.loader.get_prompt(mid)
            self.assertTrue(len(p["system_prompt"]) > 100, f"Module {mid} prompt too short")

    def test_extracts_test_cases(self):
        for mid in range(1, 31):
            p = self.loader.get_prompt(mid)
            self.assertEqual(len(p["test_cases"]), 5, f"Module {mid} has {len(p['test_cases'])} tests")

    def test_inject_runtime_state(self):
        injected = self.loader.inject_runtime_state(1, "GUIDED_PRACTICE", "Wanjiku")
        self.assertIn("Wanjiku", injected)
        self.assertIn("GUIDED_PRACTICE", injected)

    def test_validation(self):
        results = self.loader.validate_all()
        self.assertEqual(results["failed"], 0)
        self.assertEqual(results["passed"], 30)


class TestIntegration(unittest.TestCase):
    """Test that all subsystems work together in a simulated session."""

    def test_full_session_flow(self):
        import tempfile
        import progress_tracker as pt
        orig_db = pt.DB_PATH
        temp_dir = tempfile.mkdtemp()
        pt.DB_PATH = os.path.join(temp_dir, "integration.db")
        os.makedirs(os.path.dirname(pt.DB_PATH), exist_ok=True)
        init_db()

        try:
            tracker = ProgressTracker()
            tracker.add_student("Wanjiku", age=6)

            detector = ErrorDetector()
            sm = ScaffoldStateMachine(module_id=1, tier="foundational", student_id="wanjiku")
            sm.start()

            # Simulate a session with mixed correct and errors
            responses = [
                ("mmm", None),      # correct after model
                ("aaa", None),      # correct in guided
                ("bbb", None),      # correct in guided -> independent
                ("d", "substitution"),  # error in independent -> guided
                ("bbb", None),      # correct in guided
                ("bbb", None),      # correct -> independent
                ("bbb", None),      # correct in independent -> checking
            ]

            for resp, err in responses:
                result = detector.classify("b" if err else resp, resp) if err else None
                pattern = result.pattern if result and result.pattern != "correct" else None
                sm.handle_response(resp, error_pattern=pattern, fatigue=False)

            # Save to tracker
            for event in sm.session.events:
                if event.trigger == "module_started":
                    continue
                is_correct = "error" not in event.trigger and "fatigue" not in event.trigger
                tracker.record_attempt("wanjiku", 1, "sample", "sample", is_correct, event.trigger, event.from_state.name)

            result = tracker.end_session("wanjiku", 1, json.dumps(sm.export_session()))
            report = tracker.get_student_report("wanjiku")

            self.assertGreater(report["total_attempts"], 0)
            tracker.close()
        finally:
            pt.DB_PATH = orig_db


def run_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestErrorDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestScaffoldStateMachine))
    suite.addTests(loader.loadTestsFromTestCase(TestProgressTracker))
    suite.addTests(loader.loadTestsFromTestCase(TestPromptLoader))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    ok = run_tests()
    sys.exit(0 if ok else 1)
