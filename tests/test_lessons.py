#!/usr/bin/env python3
"""
Test suite for 200 generated lesson plans.

Usage:
    python3 tests/test_lessons.py          # Full validation
    python3 tests/test_lessons.py --quick  # Quick count check
"""

import os
import sys
import glob
import re
import argparse

# Add lessons dir to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lessons"))
from lesson_modules import build_sessions, WILDLIFE, OCEAN, PLANTS

LESSONS_DIR = os.path.join(os.path.dirname(__file__), "..", "lessons")

def get_all_lesson_files():
    return sorted(glob.glob(os.path.join(LESSONS_DIR, "[0-9][0-9][0-9]-*.md")))

def parse_lesson(filepath):
    """Parse a lesson file and return its sections."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Extract title
    title_match = re.search(r"^# Lesson (\d+): (.+)$", content, re.MULTILINE)
    number = int(title_match.group(1)) if title_match else None
    title = title_match.group(2) if title_match else ""
    
    # Check required sections
    sections = {
        "overview": "## Overview" in content,
        "context": "## East African Context" in content,
        "tasks": "## Engelmann Method Tasks" in content,
        "cbe": "## CBE Competency Alignment" in content,
        "assessment": "## Assessment (BE/AE/ME/EE)" in content,
        "materials": "## Materials Needed" in content,
        "differentiation": "## Differentiation" in content,
        "reflection": "## Teacher Reflection" in content,
        "home": "## Home Practice" in content,
    }
    
    # Check East African content
    has_animal = bool(re.search(r"Todays animal:", content))
    has_description = bool(re.search(r"- Description:", content))
    has_habitat = bool(re.search(r"- Habitat:", content))
    has_connection = bool(re.search(r"Connection:", content))
    
    # Check Engelmann tasks
    has_i_do = "(I do)" in content
    has_we_do = "(We do)" in content
    has_you_do = "(You do)" in content
    
    # CBE check
    has_be = "BE" in content and "Below" in content
    has_ae = "AE" in content and "Approaching" in content
    has_me = "ME" in content and "Meeting" in content
    has_ee = "EE" in content and "Exceeding" in content
    
    return {
        "number": number,
        "title": title,
        "filepath": filepath,
        "sections": sections,
        "has_animal": has_animal,
        "has_description": has_description,
        "has_habitat": has_habitat,
        "has_connection": has_connection,
        "has_i_do": has_i_do,
        "has_we_do": has_we_do,
        "has_you_do": has_you_do,
        "has_be": has_be,
        "has_ae": has_ae,
        "has_me": has_me,
        "has_ee": has_ee,
        "content": content,
    }

def test_lesson_count():
    files = get_all_lesson_files()
    assert len(files) == 200, f"Expected 200 lessons, found {len(files)}"
    print(f"PASS: Found {len(files)} lesson files")
    return True

def test_lesson_sequence():
    sessions = build_sessions()
    files = get_all_lesson_files()
    
    errors = []
    for i, (session, filepath) in enumerate(zip(sessions, files)):
        basename = os.path.basename(filepath)
        expected = f"{session['number']:03d}-{session['slug']}.md"
        if basename != expected:
            errors.append(f"#{i+1}: Expected {expected}, got {basename}")
    
    if errors:
        for e in errors[:5]:
            print(f"FAIL: {e}")
        print(f"Total errors: {len(errors)}")
        return False
    
    print(f"PASS: All 200 lesson filenames match session metadata")
    return True

def test_lesson_structure():
    files = get_all_lesson_files()
    errors = []
    
    for filepath in files:
        parsed = parse_lesson(filepath)
        
        # Check all required sections
        for section, present in parsed["sections"].items():
            if not present:
                errors.append(f"Lesson {parsed['number']:03d}: Missing section '{section}'")
        
        # Check East African context
        if not parsed["has_animal"]:
            errors.append(f"Lesson {parsed['number']:03d}: Missing 'Todays animal'")
        if not parsed["has_description"]:
            errors.append(f"Lesson {parsed['number']:03d}: Missing 'Description'")
        if not parsed["has_habitat"]:
            errors.append(f"Lesson {parsed['number']:03d}: Missing 'Habitat'")
        if not parsed["has_connection"]:
            errors.append(f"Lesson {parsed['number']:03d}: Missing 'Connection'")
        
        # Check Engelmann tasks
        if not parsed["has_i_do"]:
            errors.append(f"Lesson {parsed['number']:03d}: Missing '(I do)' task")
        if not parsed["has_we_do"]:
            errors.append(f"Lesson {parsed['number']:03d}: Missing '(We do)' task")
        if not parsed["has_you_do"]:
            errors.append(f"Lesson {parsed['number']:03d}: Missing '(You do)' task")
        
        # Check CBE assessment
        if not (parsed["has_be"] and parsed["has_ae"] and parsed["has_me"] and parsed["has_ee"]):
            errors.append(f"Lesson {parsed['number']:03d}: Incomplete CBE assessment")
    
    if errors:
        for e in errors[:10]:
            print(f"FAIL: {e}")
        print(f"Total errors: {len(errors)}")
        return False
    
    print(f"PASS: All 200 lessons have complete structure")
    return True

def test_east_african_content():
    files = get_all_lesson_files()
    all_animals = set()
    wildlife_count = 0
    ocean_count = 0
    plant_count = 0
    
    for filepath in files:
        parsed = parse_lesson(filepath)
        content = parsed["content"]
        
        # Find which animal/plant is used
        match = re.search(r"\*\*Todays animal:\*\*\s+(\w+)", content)
        if match:
            swahili = match.group(1).lower()
            all_animals.add(swahili)
            if swahili in WILDLIFE:
                wildlife_count += 1
            elif swahili in OCEAN:
                ocean_count += 1
            elif swahili in PLANTS:
                plant_count += 1
    
    total = len(files)
    print(f"PASS: East African content distribution:")
    print(f"      Wildlife: {wildlife_count}/{total}")
    print(f"      Ocean: {ocean_count}/{total}")
    print(f"      Plants: {plant_count}/{total}")
    print(f"      Unique anchors used: {len(all_animals)}")
    
    assert wildlife_count + ocean_count + plant_count == total
    assert len(all_animals) >= 10, f"Expected variety of anchors, found only {len(all_animals)}"
    
    return True

def test_engelmann_method_compliance():
    files = get_all_lesson_files()
    
    # Phase 1 should have sound intro tasks
    phase1 = [f for f in files if os.path.basename(f).startswith("00") or os.path.basename(f).startswith("0")]
    
    # Count tasks by type
    i_do_count = 0
    tracking_count = 0
    correction_count = 0
    praise_count = 0
    
    for filepath in files:
        with open(filepath, "r") as f:
            content = f.read()
        if "(I do)" in content:
            i_do_count += 1
        if "Tracking" in content:
            tracking_count += 1
        if "Correction" in content:
            correction_count += 1
        if "Praise" in content:
            praise_count += 1
    
    print(f"PASS: Engelmann method compliance:")
    print(f"      I do / We do / You do: {i_do_count}/{len(files)}")
    print(f"      Finger tracking: {tracking_count}/{len(files)}")
    print(f"      Correction scripts: {correction_count}/{len(files)}")
    print(f"      Praise language: {praise_count}/{len(files)}")
    
    assert i_do_count == len(files), "Not all lessons have I do tasks"
    return True

def test_lesson_duration():
    sessions = build_sessions()
    
    durations = [s["duration_min"] for s in sessions]
    avg = sum(durations) / len(durations)
    
    print(f"PASS: Duration range: {min(durations)}-{max(durations)} min (avg: {avg:.1f})")
    assert min(durations) >= 15, "Some lessons too short"
    assert max(durations) <= 30, "Some lessons too long"
    return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="Quick count check only")
    args = parser.parse_args()
    
    tests = [
        ("Lesson Count", test_lesson_count),
        ("Lesson Sequence", test_lesson_sequence),
        ("Lesson Structure", test_lesson_structure),
        ("East African Content", test_east_african_content),
        ("Engelmann Compliance", test_engelmann_method_compliance),
        ("Duration Range", test_lesson_duration),
    ]
    
    passed = 0
    failed = 0
    
    print("=" * 50)
    print("LESSON PLAN TEST SUITE (200 sessions)")
    print("=" * 50)
    
    if args.quick:
        test_lesson_count()
        return
    
    for name, test_fn in tests:
        print(f"\n--- {name} ---")
        try:
            if test_fn():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"FAIL: {e}")
            failed += 1
    
    print("\n" + "=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50)
    
    if failed > 0:
        sys.exit(1)
    
    print("All lesson plan tests PASS!")

if __name__ == "__main__":
    main()
