#!/usr/bin/env python3
"""Nanny Integration Tests
Tests that all nanny components work together with the literacy system.

Usage:
    python3 tests/test_nanny.py
"""

import sys
import os
import unittest
import tempfile
import json

# Add paths
for p in ["../nanny", "../scripts", "../tracker"]:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), p))

from ollama_client import OllamaClient
from literacy_error_db import LiteracyErrorDB
from prompt_loader import PromptLoader
from config import Config


class TestOllamaClient(unittest.TestCase):
    """Test Ollama client (mocked, doesn't require Ollama)."""

    def test_client_init(self):
        client = OllamaClient(model="test-model")
        self.assertEqual(client.model, "test-model")
        self.assertEqual(client.host, "localhost")
        self.assertEqual(client.port, 11434)

    def test_default_config(self):
        client = OllamaClient()
        self.assertEqual(client.model, "qwen2.5:3b")

    def test_max_retries(self):
        client = OllamaClient(max_retries=5)
        self.assertEqual(client.max_retries, 5)


class TestLiteracyErrorDB(unittest.TestCase):
    """Test error detection patterns."""

    def setUp(self):
        self.db = LiteracyErrorDB()

    def test_detect_shaming(self):
        errors = self.db.detect("That is wrong!", tier="foundational")
        ids = [e.id for e in errors]
        self.assertIn("LIT-001", ids)

    def test_detect_no_errors_for_good_response(self):
        good = "Excellent! I heard your strong /m/ sound like maziwa! Say it with me: /mmm/."
        errors = self.db.detect(good, tier="foundational")
        critical = [e for e in errors if e.severity == "critical"]
        self.assertEqual(len(critical), 0, f"Critical errors found: {[e.id for e in critical]}")

    def test_detect_too_long(self):
        long_text = "This is sentence one. This is sentence two. This is sentence three. This is sentence four."
        errors = self.db.detect(long_text, tier="foundational")
        ids = [e.id for e in errors]
        self.assertIn("LIT-002", ids)

    def test_detect_missing_scaffold(self):
        text = "Read this word."
        errors = self.db.detect(text, tier="all")
        ids = [e.id for e in errors]
        self.assertIn("LIT-003", ids)

    def test_detect_generic_praise(self):
        text = "Good job!"
        errors = self.db.detect(text, tier="all")
        ids = [e.id for e in errors]
        self.assertIn("LIT-004", ids)

    def test_detect_missing_local_context(self):
        text = "Say the sound /m/."
        errors = self.db.detect(text, tier="all")
        ids = [e.id for e in errors]
        self.assertIn("LIT-005", ids)

    def test_detect_no_error_recovery(self):
        text = "That's not right."
        errors = self.db.detect(text, tier="all")
        ids = [e.id for e in errors]
        self.assertIn("LIT-006", ids)

    def test_detect_too_abstract(self):
        text = "This is a phoneme."
        errors = self.db.detect(text, tier="foundational")
        ids = [e.id for e in errors]
        self.assertIn("LIT-007", ids)

    def test_auto_fix_shaming(self):
        bad = "That's wrong, you should know this."
        fixed = self.db.auto_fix(bad, tier="foundational")
        self.assertNotIn("wrong", fixed.lower())
        self.assertIn("learning", fixed.lower())

    def test_stats(self):
        responses = [
            "Good job!",
            "That is wrong!",
            "Let's look at this again.",
        ]
        stats = self.db.get_stats(responses, tier="all")
        self.assertEqual(stats["total_responses"], 3)
        self.assertTrue(stats["total_errors"] > 0)
        self.assertIn("LIT-001", stats["error_counts"])


class TestPromptLoader(unittest.TestCase):
    """Test prompt loading."""

    def setUp(self):
        self.loader = PromptLoader()

    def test_loads_all_modules(self):
        self.assertEqual(len(self.loader.prompts), 30)

    def test_extracts_test_cases(self):
        for mid in range(1, 31):
            p = self.loader.get_prompt(mid)
            self.assertEqual(len(p["test_cases"]), 5)

    def test_inject_state(self):
        injected = self.loader.inject_runtime_state(1, "GUIDED_PRACTICE", "Wanjiku")
        self.assertIn("Wanjiku", injected)
        self.assertIn("GUIDED_PRACTICE", injected)


class TestConfig(unittest.TestCase):
    """Test configuration system."""

    def test_default_config(self):
        cfg = Config.load()
        self.assertEqual(cfg.model.name, "qwen2.5:3b")
        self.assertEqual(cfg.scaffolding.error_tolerance, 2)

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "config.json")
            cfg = Config()
            cfg.model.name = "llama3.2:3b"
            cfg.save(path)
            loaded = Config.load(path)
            self.assertEqual(loaded.model.name, "llama3.2:3b")

    def test_db_paths(self):
        cfg = Config()
        self.assertTrue(cfg.db_path.endswith("phrases.db"))
        self.assertTrue(cfg.tracker_db_path.endswith("progress.db"))


class TestKeepAliveState(unittest.TestCase):
    """Test keep-alive state file logic."""

    def test_pid_file_roundtrip(self):
        import importlib.util
        import tempfile
        from pathlib import Path

        # Load keep_alive_daemon module directly
        daemon_path = os.path.join(os.path.dirname(__file__), "..", "scripts", "keep_alive_daemon.py")
        spec = importlib.util.spec_from_file_location("keep_alive_daemon", daemon_path)
        daemon = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(daemon)

        # Temporarily redirect pid file
        orig_pid = daemon.PID_FILE
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_pid = os.path.join(tmpdir, "test.pid")
            daemon.PID_FILE = Path(tmp_pid)
            daemon._write_pid(12345)
            self.assertEqual(daemon._read_pid(), 12345)
            daemon._remove_pid()
            self.assertIsNone(daemon._read_pid())
            daemon.PID_FILE = orig_pid


class TestIntegration(unittest.TestCase):
    """End-to-end integration of nanny components."""

    def test_error_db_with_prompt_loader(self):
        """Verify that sample tutor responses are checked by error DB."""
        db = LiteracyErrorDB()

        # Test a bad response (should find critical errors)
        bad_response = "That is wrong! You should know this by now."
        errors = db.detect(bad_response, tier="foundational")
        critical = [e for e in errors if e.severity == "critical"]
        self.assertIn("LIT-001", [e.id for e in critical])

        # Test a good response (should have no critical errors)
        good_response = ("Listen carefully: /mmm/ like maziwa! "
                        "Say it with me: /mmm/. Now you try!")
        errors = db.detect(good_response, tier="foundational")
        critical = [e for e in errors if e.severity == "critical"]
        self.assertEqual(len(critical), 0,
            f"Good response flagged: {[e.id for e in critical]}")

        # Test that system prompts are loadable
        loader = PromptLoader()
        p = loader.get_prompt(1)
        self.assertTrue(len(p["system_prompt"]) > 100)

    def test_config_integration(self):
        """Verify config loads and provides correct paths."""
        cfg = Config.load()
        self.assertTrue(os.path.isabs(cfg.db_path))
        self.assertTrue(os.path.isabs(cfg.tracker_db_path))


def run_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestOllamaClient))
    suite.addTests(loader.loadTestsFromTestCase(TestLiteracyErrorDB))
    suite.addTests(loader.loadTestsFromTestCase(TestPromptLoader))
    suite.addTests(loader.loadTestsFromTestCase(TestConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestKeepAliveState))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    ok = run_tests()
    sys.exit(0 if ok else 1)
