#!/usr/bin/env python3
"""
Scaffold State Machine
Manages I-do / We-do / You-do progression per module with error recovery and breaks.

States:
    IDLE             — Module loaded, waiting to start
    MODELING         — Tutor demonstrates (I do)
    GUIDED_PRACTICE  — Tutor and child together (We do)
    INDEPENDENT      — Child practices alone (You do)
    CHECKING         — Tutor evaluates independent attempt
    ERROR_RECOVERY   — Child made error, re-scaffold downward
    BREAK            — Fatigue detected, pause for movement/sensory
    PROMOTION        — Ready for next module
    COMPLETE         — Module finished

Transitions are triggered by student response patterns classified by ErrorPatternDetector.
"""

from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Optional, List, Dict
import json
import time


class ScaffoldState(Enum):
    IDLE = auto()
    MODELING = auto()
    GUIDED_PRACTICE = auto()
    INDEPENDENT = auto()
    CHECKING = auto()
    ERROR_RECOVERY = auto()
    BREAK = auto()
    PROMOTION = auto()
    COMPLETE = auto()


@dataclass
class StateEvent:
    timestamp: float
    from_state: ScaffoldState
    to_state: ScaffoldState
    trigger: str  # What caused the transition (e.g., "correct_response", "fatigue_detected")
    note: str = ""


@dataclass
class ModuleSession:
    module_id: int
    student_id: str
    started_at: float = field(default_factory=time.time)
    current_state: ScaffoldState = ScaffoldState.IDLE
    events: List[StateEvent] = field(default_factory=list)
    correct_count: int = 0
    error_count: int = 0
    fatigue_signals: int = 0
    total_attempts: int = 0
    promotion_ready: bool = False

    def transition(self, new_state: ScaffoldState, trigger: str, note: str = ""):
        event = StateEvent(
            timestamp=time.time(),
            from_state=self.current_state,
            to_state=new_state,
            trigger=trigger,
            note=note
        )
        self.events.append(event)
        self.current_state = new_state

    def record_attempt(self, correct: bool, fatigue: bool = False):
        self.total_attempts += 1
        if correct:
            self.correct_count += 1
        else:
            self.error_count += 1
        if fatigue:
            self.fatigue_signals += 1

    @property
    def accuracy(self) -> float:
        if self.total_attempts == 0:
            return 0.0
        return self.correct_count / self.total_attempts

    def to_dict(self) -> dict:
        return {
            "module_id": self.module_id,
            "student_id": self.student_id,
            "started_at": self.started_at,
            "current_state": self.current_state.name,
            "accuracy": round(self.accuracy, 2),
            "correct_count": self.correct_count,
            "error_count": self.error_count,
            "fatigue_signals": self.fatigue_signals,
            "total_attempts": self.total_attempts,
            "promotion_ready": self.promotion_ready,
            "events": [
                {
                    "timestamp": e.timestamp,
                    "from": e.from_state.name,
                    "to": e.to_state.name,
                    "trigger": e.trigger,
                    "note": e.note,
                }
                for e in self.events
            ],
        }


class ScaffoldStateMachine:
    """Orchestrates I-do / We-do / You-do with error recovery."""

    # Promotion thresholds per tier
    PROMOTION_THRESHOLDS = {
        "foundational": {"accuracy": 0.80, "min_attempts": 10, "consecutive_correct": 4},
        "emergent": {"accuracy": 0.80, "min_attempts": 10, "consecutive_correct": 4},
        "developing": {"accuracy": 0.75, "min_attempts": 12, "consecutive_correct": 3},
        "expanding": {"accuracy": 0.75, "min_attempts": 12, "consecutive_correct": 3},
    }

    # How many errors before dropping to ERROR_RECOVERY
    ERROR_TOLERANCE = 2

    # How many fatigue signals before强制 break
    FATIGUE_TOLERANCE = 2

    def __init__(self, module_id: int, tier: str, student_id: str):
        self.module_id = module_id
        self.tier = tier
        self.student_id = student_id
        self.session = ModuleSession(module_id=module_id, student_id=student_id)
        self._consecutive_correct = 0
        self._consecutive_errors = 0

    def start(self):
        """Begin the module in MODELING state."""
        self.session.transition(ScaffoldState.MODELING, "module_started", "Tutor demonstrates the skill")
        return self.session.current_state

    def handle_response(self, response_text: str, error_pattern: Optional[str] = None, fatigue: bool = False):
        """
        Process a student response and transition state accordingly.

        error_pattern: None (correct), or one of: substitution, omission, insertion, reversal,
                       phonological_gap, comprehension_gap, unknown
        fatigue: True if student shows fatigue signals
        """
        correct = error_pattern is None
        self.session.record_attempt(correct=correct, fatigue=fatigue)

        state = self.session.current_state

        # Check fatigue first — always overrides
        if fatigue or self.session.fatigue_signals >= self.FATIGUE_TOLERANCE:
            self.session.transition(ScaffoldState.BREAK, "fatigue_detected", "Movement/sensory break needed")
            self._consecutive_correct = 0
            self._consecutive_errors = 0
            return self.session.current_state

        if correct:
            self._consecutive_correct += 1
            self._consecutive_errors = 0
            return self._handle_correct(state)
        else:
            self._consecutive_errors += 1
            self._consecutive_correct = 0
            return self._handle_error(state, error_pattern)

    def _handle_correct(self, state: ScaffoldState):
        if state == ScaffoldState.MODELING:
            # After tutor models, move to guided practice
            self.session.transition(ScaffoldState.GUIDED_PRACTICE, "correct_after_model", "Child ready to try with support")
        elif state == ScaffoldState.GUIDED_PRACTICE:
            # After success with help, try independent
            if self._consecutive_correct >= 2:
                self.session.transition(ScaffoldState.INDEPENDENT, "ready_for_independent", "2 correct in guided — try alone")
            else:
                # Stay in guided, do another together
                pass
        elif state == ScaffoldState.INDEPENDENT:
            self.session.transition(ScaffoldState.CHECKING, "independent_complete", "Child finished — tutor checks")
        elif state == ScaffoldState.CHECKING:
            # Check if promotion criteria met
            if self._check_promotion():
                self.session.transition(ScaffoldState.PROMOTION, "promotion_triggered", "Accuracy and consistency met")
            else:
                # More practice needed — loop back to guided
                self.session.transition(ScaffoldState.GUIDED_PRACTICE, "needs_more_practice", "Not yet consistent — try again")
        elif state == ScaffoldState.ERROR_RECOVERY:
            # Recovered from error — try guided again
            self.session.transition(ScaffoldState.GUIDED_PRACTICE, "error_recovered", "Correct after re-modeling")
        elif state == ScaffoldState.BREAK:
            # After break, return to guided (not independent)
            self.session.transition(ScaffoldState.GUIDED_PRACTICE, "break_complete", "Back to practice after break")
        return self.session.current_state

    def _handle_error(self, state: ScaffoldState, error_pattern: str):
        if self._consecutive_errors >= self.ERROR_TOLERANCE:
            # Drop to error recovery / re-modeling
            self.session.transition(ScaffoldState.ERROR_RECOVERY, f"error_pattern:{error_pattern}",
                                      f"{self._consecutive_errors} consecutive errors — re-model")
        elif state == ScaffoldState.INDEPENDENT:
            # One error in independent — drop to guided
            self.session.transition(ScaffoldState.GUIDED_PRACTICE, "error_in_independent",
                                  "Child needs support — dropping to guided")
        elif state == ScaffoldState.GUIDED_PRACTICE:
            # Error in guided — drop to modeling
            self.session.transition(ScaffoldState.MODELING, "error_in_guided",
                                  "Need full re-demonstration")
        elif state == ScaffoldState.CHECKING:
            # Checked work and found error
            self.session.transition(ScaffoldState.GUIDED_PRACTICE, "check_found_error",
                                  "Review and practice together")
        else:
            # MODELING, ERROR_RECOVERY, BREAK, etc.
            self.session.transition(ScaffoldState.ERROR_RECOVERY, f"error_pattern:{error_pattern}",
                                  "Re-modeling the skill")
        return self.session.current_state

    def _check_promotion(self) -> bool:
        threshold = self.PROMOTION_THRESHOLDS.get(self.tier, self.PROMOTION_THRESHOLDS["foundational"])
        if self.session.total_attempts < threshold["min_attempts"]:
            return False
        if self.session.accuracy < threshold["accuracy"]:
            return False
        if self._consecutive_correct < threshold["consecutive_correct"]:
            return False
        self.session.promotion_ready = True
        return True

    def end_break(self):
        """Call when break timer completes."""
        if self.session.current_state == ScaffoldState.BREAK:
            self.session.transition(ScaffoldState.GUIDED_PRACTICE, "break_complete", "Ready to resume")
        return self.session.current_state

    def force_complete(self):
        """End session manually (e.g., time limit reached)."""
        self.session.transition(ScaffoldState.COMPLETE, "forced_complete", "Session ended by tutor")
        return self.session.current_state

    def get_next_action(self) -> Dict[str, str]:
        """Return a human-readable description of what the tutor should do next."""
        state = self.session.current_state
        actions = {
            ScaffoldState.IDLE: {"action": "LOAD_MODULE", "message": "Load the module and prepare materials."},
            ScaffoldState.MODELING: {"action": "DEMONSTRATE", "message": "Say the sound/word/sentence clearly. Point to letters. Use local context."},
            ScaffoldState.GUIDED_PRACTICE: {"action": "SUPPORT", "message": "Invite child to try with you. Give picture cues or first sounds."},
            ScaffoldState.INDEPENDENT: {"action": "OBSERVE", "message": "Child practices alone. Monitor silently."},
            ScaffoldState.CHECKING: {"action": "EVALUATE", "message": "Check the child's work. Calculate accuracy."},
            ScaffoldState.ERROR_RECOVERY: {"action": "REMODEL", "message": "Warm correction. Model again. Use movement or sensory aid."},
            ScaffoldState.BREAK: {"action": "PAUSE", "message": "Movement break. Trace in sand. Stand up. 30-60 seconds."},
            ScaffoldState.PROMOTION: {"action": "PROMOTE", "message": "Celebrate! Move to next module. Record achievement."},
            ScaffoldState.COMPLETE: {"action": "FINISH", "message": "Session complete. Save progress."},
        }
        return actions.get(state, {"action": "UNKNOWN", "message": "Unknown state"})

    def export_session(self) -> dict:
        return self.session.to_dict()


if __name__ == "__main__":
    # Demo
    sm = ScaffoldStateMachine(module_id=1, tier="foundational", student_id="demo_child_001")
    print(f"Start state: {sm.start().name}")
    print(f"Action: {sm.get_next_action()}")

    # Child repeats correctly after model
    sm.handle_response("mmm", error_pattern=None, fatigue=False)
    print(f"After correct: {sm.session.current_state.name}")

    # Another correct in guided
    sm.handle_response("aaa", error_pattern=None, fatigue=False)
    print(f"After 2nd correct: {sm.session.current_state.name}")

    # Now independent
    sm.handle_response("sss", error_pattern=None, fatigue=False)
    print(f"After independent: {sm.session.current_state.name}")

    # Check passes
    sm.handle_response("checked", error_pattern=None, fatigue=False)
    print(f"After check: {sm.session.current_state.name}")

    print("\nSession export:")
    print(json.dumps(sm.export_session(), indent=2))
