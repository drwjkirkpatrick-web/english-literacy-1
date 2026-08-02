#!/usr/bin/env python3
"""
Generate 200 Engelmann-method lesson plans with East African wildlife content.
Reads curriculum metadata from lessons/lesson_modules.py and writes .md files.

Usage:
    python3 scripts/generate_lessons.py
"""

import os
import sys
import random

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lessons"))
from lesson_modules import build_sessions, WILDLIFE, OCEAN, PLANTS, ALL_SOUNDS, SIGHT_WORDS

LESSONS_DIR = os.path.join(os.path.dirname(__file__), "..", "lessons")
random.seed(42)

sessions = build_sessions()
w_keys = list(WILDLIFE.keys())
o_keys = list(OCEAN.keys())
p_keys = list(PLANTS.keys())

def make_paragraph(idx):
    a1 = w_keys[idx % len(w_keys)]
    a2 = w_keys[(idx+3) % len(w_keys)]
    p1 = p_keys[idx % len(p_keys)]
    p2 = p_keys[(idx+2) % len(p_keys)]
    o1 = o_keys[idx % len(o_keys)]
    return (f"The {a1} is a big animal. It lives in the {p1}. "
            f"The {a1} can run fast. It eats {p2}s. "
            f"The {a2} is small. It can jump. "
            f"The {o1} lives in the sea. It can swim. "
            f"The sea is big and blue.")

def make_sentence(idx, s_type="simple"):
    a = w_keys[idx % len(w_keys)]
    p = p_keys[idx % len(p_keys)]
    o = o_keys[idx % len(o_keys)]
    templates = {
        "simple": [f"I see a {a}.", f"The {a} is big.", f"A {a} can run.", f"I see the {p}.", f"The {p} is green."],
        "compound": [f"The {a} and the {o}.", f"I see a big {a} and a small {o}.",
                     f"The {a} can run but the {o} can swim.", f"The {p} and the {a} are in the sun."],
        "descriptive": [f"The big {a} is in the {p}.", f"A fast {a} runs on the sand.",
                        f"The {o} swims in the blue sea.", f"I see a tall {p}."],
    }
    return random.choice(templates.get(s_type, templates["simple"]))

def generate_lesson_file(session):
    number = session["number"]
    slug = session["slug"]
    title = session["title"]
    phase = session["phase"]
    block = session["block"]
    skills = ", ".join(session.get("skills", []))
    duration = session.get("duration_min", 20)
    animal = session.get("animal_anchor", "simba")

    data = WILDLIFE.get(animal) or OCEAN.get(animal) or PLANTS.get(animal) or {}
    animal_en = data.get("en", animal)
    animal_desc = data.get("desc", "")
    animal_habitat = data.get("habitat", "")
    sound = session.get("sound", "mmm")
    s_type = session.get("type", "sound_intro")

    if animal in WILDLIFE:
        connection = f"Children in East Africa grow up seeing {animal_en}s on the savanna, hearing their calls, and knowing their behaviors."
    elif animal in OCEAN:
        connection = f"Children in coastal East Africa know the {animal_en} from the Indian Ocean. This lesson brings the ocean into reading practice."
    else:
        connection = f"Children in East Africa see {animal_en}s every day in their villages, gardens, and markets."

    body_parts = []

    if s_type == "sound_intro":
        letter, anchor, snd = ALL_SOUNDS[number-1] if number <= len(ALL_SOUNDS) else ALL_SOUNDS[-1]
        swahili = (WILDLIFE.get(anchor) or OCEAN.get(anchor) or PLANTS.get(anchor) or {}).get("en", anchor)
        body_parts.append("### Task 1: Sound Introduction (I do)")
        body_parts.append(f'**Script:** "Listen to me. This sound is /{snd}/. Say it with me: /{snd}/."')
        body_parts.append(f'**Anchor:** "Like {anchor}! {swahili} says /{snd}/."')
        body_parts.append("**Action:** Model the sound clearly. Child repeats 3 times.")
        body_parts.append("")
        body_parts.append("### Task 2: Sound Discrimination (We do)")
        body_parts.append(f'**Script:** "Touch your ear when you hear /{snd}/."')
        body_parts.append("**Correction:** Warm correction if child misses.")
        body_parts.append("")
        body_parts.append("### Task 3: Sound in Words (You do)")
        body_parts.append(f'**Script:** "Say it slow: /{snd}/ - /a/ - /t/. Now say it fast: {letter}at!"')
        body_parts.append(f'**Praise:** "I heard your strong /{snd}/! Just like {anchor}!"')

    elif s_type == "sound_cvc":
        letter, anchor, snd = ALL_SOUNDS[number-1] if number <= len(ALL_SOUNDS) else ALL_SOUNDS[-1]
        body_parts.append("### Task 1: Review Sound (I do)")
        body_parts.append(f'**Script:** "Remember /{snd}/? Like {anchor}. Say it: /{snd}/."')
        body_parts.append("")
        body_parts.append("### Task 2: Sound to Print (We do)")
        body_parts.append(f'**Script:** "This letter says /{snd}/. Point to it. Say /{snd}/."')
        body_parts.append("**Action:** Show letter card. Child points and says sound.")
        body_parts.append("")
        body_parts.append("### Task 3: CVC Blending (You do)")
        body_parts.append(f'**Script:** "Say it slow: /{letter}/ - /a/ - /t/. Now say it fast: {letter}at!"')
        body_parts.append("**Tracking:** Child touches under each letter with finger.")
        body_parts.append('**Correction:** "Say it slow first. Now fast!"')
        body_parts.append("")
        body_parts.append("### Task 4: Word Reading (Independent)")
        body_parts.append('**Script:** "Read these words by yourself."')
        body_parts.append(f"**Words:** {letter}at, {letter}an, {letter}am, {letter}ap")

    elif s_type == "sight_word":
        word = SIGHT_WORDS[(number - 41) % len(SIGHT_WORDS)]
        body_parts.append("### Task 1: Sight Word Introduction (I do)")
        body_parts.append(f'**Script:** "This word is {word}. It is a sight word. You know it by looking."')
        body_parts.append("**Action:** Show word card. Model reading it fast.")
        body_parts.append("")
        body_parts.append("### Task 2: Sight Word Practice (We do)")
        body_parts.append(f'**Script:** "Say it with me: {word}. Again: {word}. Now you: {word}."')
        body_parts.append("**Action:** Choral reading, then individual.")
        body_parts.append("")
        body_parts.append("### Task 3: Sentence Reading (You do)")
        body_parts.append("**Sentences:**")
        for i in range(number, number+3):
            body_parts.append(f"- {make_sentence(i)}")
        body_parts.append("**Tracking:** Finger under each word.")

    elif s_type == "sentence":
        body_parts.append("### Task 1: Review Words (I do)")
        body_parts.append('**Script:** "Let us warm up. Read these words fast."')
        rw = SIGHT_WORDS[:min(10 + (number - 121), len(SIGHT_WORDS))]
        body_parts.append(f"**Words:** {', '.join(rw[-8:])}")
        body_parts.append("")
        body_parts.append("### Task 2: Sentence Modeling (We do)")
        body_parts.append('**Script:** "I will read this sentence. You follow with your finger."')
        body_parts.append(f"**Sentence:** {make_sentence(number, 'descriptive')}")
        body_parts.append("**Action:** Tutor reads slowly, child tracks.")
        body_parts.append("")
        body_parts.append("### Task 3: Choral Reading (We do)")
        body_parts.append('**Script:** "Read it with me."')
        body_parts.append("")
        body_parts.append("### Task 4: Independent Reading (You do)")
        body_parts.append("**Sentences:**")
        for i in range(number, number+3):
            body_parts.append(f"- {make_sentence(i)}")
        body_parts.append('**Comprehension:** "Who is in the story? What are they doing?"')

    elif s_type == "blend":
        blends = ["br","cr","dr","fr","gr","pr","tr","st","sp","sw",
                  "bl","cl","fl","gl","pl","sl","sm","sn","sk","sc"]
        b = blends[(number - 51) % len(blends)]
        body_parts.append("### Task 1: Blend Introduction (I do)")
        body_parts.append(f'**Script:** "Listen: /{b}/. Like in {b}at. Say it: /{b}/."')
        body_parts.append("**Action:** Model blend sound.")
        body_parts.append("")
        body_parts.append("### Task 2: Blend to Word (We do)")
        body_parts.append(f'**Script:** "Say it slow: /{b}/ - /at/. Now fast: {b}at!"')
        body_parts.append(f"**Words:** {b}at, {b}ip, {b}ap, {b}og")
        body_parts.append("")
        body_parts.append("### Task 3: Word Reading (You do)")
        body_parts.append('**Script:** "Read these words. Remember: say it slow, then fast."')

    elif s_type == "digraph":
        digraphs = ["sh", "ch", "th", "wh", "ph"]
        d = digraphs[(number - 81) % len(digraphs)]
        words_map = {"sh": ["ship","fish","shell"], "ch": ["chin","chat","chip"],
                     "th": ["math","bath","thin"], "wh": ["whip","when","whale"],
                     "ph": ["phone","photo","dolphin"]}
        words = words_map.get(d, [f"{d}at"])
        body_parts.append("### Task 1: Digraph Introduction (I do)")
        body_parts.append(f'**Script:** "These two letters make one sound: /{d}/. Like in {words[0]}. Say it: /{d}/."')
        body_parts.append("")
        body_parts.append("### Task 2: Word Building (We do)")
        body_parts.append(f'**Script:** "Say it slow: /{d}/ - /ip/. Now fast: {words[1] if len(words)>1 else words[0]}!"')
        body_parts.append(f"**Words:** {', '.join(words)}")
        body_parts.append("")
        body_parts.append("### Task 3: Sentence Reading (You do)")
        body_parts.append("**Sentences:**")
        body_parts.append(f"- The {words[1] if len(words)>1 else words[0]} can swim.")
        body_parts.append(f"- I see a {words[2] if len(words)>2 else words[0]} on the sand.")

    elif s_type == "silent_e":
        patterns = [("a_e", ["make","cake","lake","take","wake"]),
                    ("i_e", ["like","bike","hike","kite","white"]),
                    ("o_e", ["home","bone","cone","rose","nose"]),
                    ("u_e", ["cute","mute","flute","chute","cube"]),
                    ("e_e", ["these","Pete","complete","athlete","scene"])]
        pat, words = patterns[(number - 101) % len(patterns)]
        v = pat[0].upper()
        body_parts.append("### Task 1: Silent E Rule (I do)")
        body_parts.append('**Script:** "This word has a silent e. The e is quiet, but it makes the other vowel say its name."')
        body_parts.append(f"**Example:** {words[0]}")
        body_parts.append(f'**Action:** Point to vowel, then silent e. "{v} says its name because of e."')
        body_parts.append("")
        body_parts.append("### Task 2: Word Practice (We do)")
        body_parts.append('**Script:** "Read these words. Remember: the e is silent."')
        body_parts.append(f"**Words:** {', '.join(words[:5])}")
        body_parts.append("")
        body_parts.append("### Task 3: Sentence Reading (You do)")
        body_parts.append("**Sentences:**")
        a = w_keys[number % len(w_keys)]
        p = p_keys[number % len(p_keys)]
        body_parts.append(f"- I like to make a {a}.")
        body_parts.append(f"- The {p} is home to a {w_keys[(number+2) % len(w_keys)]}.")
        body_parts.append('**Comprehension:** "What is the main idea?"')

    elif s_type == "comprehension":
        para = make_paragraph(number)
        body_parts.append("### Task 1: Paragraph Modeling (I do)")
        body_parts.append('**Script:** "Listen to me read this paragraph. Follow with your finger."')
        body_parts.append("**Paragraph:**")
        body_parts.append(para)
        body_parts.append("**Tracking:** Child follows with finger while tutor reads.")
        body_parts.append("")
        body_parts.append("### Task 2: Choral Reading (We do)")
        body_parts.append('**Script:** "Read it with me."')
        body_parts.append("**Paragraph:**")
        body_parts.append(para)
        body_parts.append("")
        body_parts.append("### Task 3: Independent Paragraph Reading (You do)")
        body_parts.append('**Script:** "Now you read it by yourself."')
        body_parts.append("**Paragraph:**")
        body_parts.append(para)
        body_parts.append("**Tracking:** Finger under each line.")
        body_parts.append("")
        body_parts.append("### Task 4: Comprehension Questions (We do)")
        body_parts.append("**Questions:**")
        a = w_keys[number % len(w_keys)]
        body_parts.append(f"- Who is in the story? (The {a})")
        body_parts.append("- Where does the story happen?")
        body_parts.append("- What does the animal eat?")
        body_parts.append("- Can the animal run fast?")
        body_parts.append("**Scaffold:** If child struggles, reread relevant sentence together.")
        body_parts.append("")
        body_parts.append("### Task 5: Retell (You do)")
        body_parts.append('**Script:** "Tell me the story in your own words."')
        body_parts.append("**Action:** Child retells beginning, middle, end.")

    elif s_type == "reinforcement":
        body_parts.append("### Task 1: Mixed Review (I do)")
        body_parts.append('**Script:** "Let us review sounds we know."')
        sounds = [s[2] for s in ALL_SOUNDS[:min(number, 26)]]
        body_parts.append(f"**Sounds:** {', '.join(sounds[:10])}")
        body_parts.append("")
        body_parts.append("### Task 2: Word Reading (We do)")
        body_parts.append('**Script:** "Read these words. Some are old, some are new."')
        body_parts.append("")
        body_parts.append("### Task 3: Sentence Fluency (You do)")
        body_parts.append("**Sentences:**")
        for i in range(number, number+3):
            body_parts.append(f"- {make_sentence(i)}")
        body_parts.append('**Praise:** "You are reading like a real reader!"')

    elif s_type == "fluency":
        para = make_paragraph(number)
        wc = len(para.split())
        body_parts.append("### Task 1: Warm-Up (I do)")
        body_parts.append('**Script:** "Let us practice reading smoothly, like talking."')
        body_parts.append("**Paragraph:**")
        body_parts.append(para)
        body_parts.append("**Action:** Tutor models fluent reading with expression.")
        body_parts.append("")
        body_parts.append("### Task 2: Choral Reading (We do)")
        body_parts.append('**Script:** "Read it with me, with expression."')
        body_parts.append("")
        body_parts.append("### Task 3: Independent Fluency (You do)")
        body_parts.append('**Script:** "Now you read it. Make it sound like a story."')
        body_parts.append(f"**Timing:** Time the reading. Celebrate improvement.")
        body_parts.append(f'**Celebration:** "You read {wc} words! Amazing!"')

    body = "\n".join(body_parts)

    lines = [
        f"# Lesson {number:03d}: {title}",
        "",
        "## Overview",
        "",
        f"- **Phase:** {phase}",
        f"- **Block:** {block}",
        f"- **Duration:** {duration} minutes",
        f"- **Skills:** {skills}",
        "- **Age:** 5-9 years",
        "- **CBE Strand:** Reading -- Phonics and Word Analysis (Primary)",
        "- **Sub-strand:** Sound-to-print correspondence, word reading, sentence fluency",
        "",
        "## East African Context",
        "",
        f"**Todays animal:** {animal.title()} ({animal_en})",
        f"- Description: {animal_desc}",
        f"- Habitat: {animal_habitat}",
        "",
        f"**Connection:** {connection}",
        "",
        "## Engelmann Method Tasks",
        "",
        body,
        "",
        "## CBE Competency Alignment",
        "",
        "| Competency | How This Lesson Builds It |",
        "|------------|---------------------------|",
        "| Communication | Oral blending, sentence reading, retelling |",
        "| Critical Thinking | Sound discrimination, word analysis |",
        "| Creativity | Story retelling in own words |",
        "| Learning to Learn | Daily routine, self-correction strategies |",
        "",
        "## Assessment (BE/AE/ME/EE)",
        "",
        "| Level | Criteria |",
        "|-------|----------|",
        "| **BE** (Below Expectation) | Child cannot isolate or blend sounds with support |",
        "| **AE** (Approaching) | Child blends with teacher support, 50% accuracy |",
        "| **ME** (Meeting) | Child blends independently, 80% accuracy |",
        "| **EE** (Exceeding) | Child reads sentences fluently, retells story |",
        "",
        "## Materials Needed",
        "",
        "- Letter/sound cards (lowercase)",
        "- Word cards for todays words",
        f"- Animal picture of {animal_en}",
        "- Finger-tracking guide (line under words)",
        "- Praise stickers or tokens",
        "",
        "## Differentiation",
        "",
        "**Support:**",
        "- Slow down pace. Repeat modeling 3+ times.",
        "- Use larger letter cards.",
        "- Allow child to trace letters in sand or air.",
        "",
        "**Extension:**",
        "- Child reads additional sentences independently.",
        "- Child writes 1-2 sentences using todays words.",
        "- Child teaches a younger sibling the sound.",
        "",
        "## Teacher Reflection",
        "",
        "- [ ] Did the child track under words with finger?",
        "- [ ] Did the child blend sounds without prompting?",
        "- [ ] Did I use specific praise (not just good job)?",
        "- [ ] Did I include movement when child showed fatigue?",
        "- [ ] Did I connect to todays animal anchor?",
        "",
        "## Home Practice",
        "",
        f"**Parent script:** Ask your child to show you the sound /{sound}/ and tell you what animal says it. Read the sentences together.",
        "",
        f"**Suggested reading:** Look for {animal_en} pictures in books or outside. Point to words and say them together.",
    ]
    return "\n".join(lines)


def main():
    os.makedirs(LESSONS_DIR, exist_ok=True)
    sessions = build_sessions()

    generated = 0
    for session in sessions:
        filename = f"{session['number']:03d}-{session['slug']}.md"
        filepath = os.path.join(LESSONS_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(generate_lesson_file(session))
        generated += 1
        if generated % 50 == 0:
            print(f"  Generated {generated} lessons...")

    print(f"Done. Generated {generated} lesson plans in {LESSONS_DIR}")


if __name__ == "__main__":
    main()
