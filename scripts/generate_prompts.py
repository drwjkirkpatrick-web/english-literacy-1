#!/usr/bin/env python3
"""Generate 30 English Literacy prompt files from tests/modules.py metadata.
Run: python3 scripts/generate_prompts.py
"""

import os
import sys

# Ensure tests/ is on path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from modules import MODULES, get_cbe_strand, SWAHILI_BRIDGES, LOCAL_CONTEXTS, SCAFFOLD_STAGES

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")

# Per-module enrichment data
CONCEPT_HINTS = {
    1: "Map each letter to its most common sound using Swahili anchor words (maziwa for m, watoto for w).",
    2: "Complete the alphabet with sounds, using local nature references (simba for s, zebra for z).",
    3: "Identify rhyming pairs in 3-word sets: cat/hat/sun → which two rhyme?",
    4: "Clap the beats in names: Ma-ma, Wa-toto, U-ga-li, Kenya.",
    5: "High-frequency sight words that unlock early books. No sounding out—recognize on sight.",
    6: "Isolate the first sound of a spoken word: /b/ in boda, /g/ in goat.",
    7: "Blend three sounds into a word: c-a-t → cat. Use picture confirmation.",
    8: "Expand sight word bank to include positional and common verbs.",
    9: "Match a 3-5 word sentence to the correct picture from two choices.",
    10: "Read aloud simple sentences with subject-verb-object structure.",
    11: "Group words by shared ending sound: -at family (cat, hat, mat, sat).",
    12: "Write 3-word sentences from teacher dictation with spacing and full stop.",
    13: "Listen to a short story, then retell beginning-middle-end orally.",
    14: "Look at a picture sequence and predict what happens next.",
    15: "Decode words with initial blends: br, st, fl, gr (bread, star, flag, grass).",
    16: "Recognize silent-e words where the vowel says its name: cake, bike, home.",
    17: "Arrange shuffled word cards into a grammatically correct sentence.",
    18: "Sequence 3-4 picture cards and describe the story in order words.",
    19: "Answer who, what, where, when, why from a short passage.",
    20: "Infer word meaning from a single-sentence context clue.",
    21: "Read 30-50 word passage aloud with appropriate phrasing and pace.",
    22: "Compare two things from a passage using same/different frames.",
    23: "Break multi-syllable words into chunks: but-ter-fly, el-e-phant.",
    24: "Identify the sentence that best captures what the paragraph is about.",
    25: "Use text clues + background knowledge to infer unstated information.",
    26: "Explain why a character did something based on feelings and events.",
    27: "Write a paragraph with a topic sentence, two detail sentences, and a closing.",
    28: "Use headings, captions, and maps to locate information efficiently.",
    29: "Link cause statements to effect statements from a short story.",
    30: "Read 100-150 word passage with expression, self-correcting errors.",
}

ERROR_RESPONSES = {
    "foundational": "If the child makes an error, say the correct sound warmly, model it again, and invite them to repeat twice. If frustrated, switch to a movement activity (tracing the letter in sand or air) and return in 30 seconds.",
    "emergent": "If the child misreads, say 'Look at this part again' and point to the specific letter cluster. Offer a picture clue. If stuck for 10 seconds, supply the word and have them repeat it in a sentence.",
    "developing": "If comprehension is weak, re-read the sentence together, underline the key word, and ask a simpler question. Praise effort specifically. If writing is messy, focus on meaning first, mechanics second.",
    "expanding": "If inference is missing, ask: 'What do you already know about [topic]?' and 'What did the story tell you?' Then bridge the two. For writing, provide sentence stems.",
}

PROGRESSION_TRIGGERS = {
    "foundational": "Promote to next module after 4 of 5 letters/sounds are correctly identified across 2 sessions with 80% accuracy.",
    "emergent": "Promote after child reads 4 of 5 target words or sentences correctly with minimal support across 2 consecutive days.",
    "developing": "Promote after child answers 3 of 4 comprehension questions correctly and writes a complete sentence independently.",
    "expanding": "Promote after child completes written response with topic sentence + evidence and reads passage aloud with 95% accuracy.",
}


def local_context_for(n):
    return LOCAL_CONTEXTS[(n - 1) % len(LOCAL_CONTEXTS)]


def generate_prompt_file(number, slug, title, tier, age_band, skill):
    cbe_strand = get_cbe_strand(skill)
    concept = CONCEPT_HINTS.get(number, "Build literacy skills with scaffolded practice.")
    scaffold = SCAFFOLD_STAGES.get(tier, SCAFFOLD_STAGES["foundational"])
    error_handle = ERROR_RESPONSES.get(tier, ERROR_RESPONSES["foundational"])
    progression = PROGRESSION_TRIGGERS.get(tier, PROGRESSION_TRIGGERS["foundational"])
    local_ctx = local_context_for(number)
    swahili_note = ""
    if tier == "foundational":
        swahili_note = f"Use familiar Swahili anchor words when helpful (e.g., {', '.join(list(SWAHILI_BRIDGES.values())[:4])}). "

    body = f"""# Prompt {number:02d}: {title}

## Testable Prompt

```
You are a patient, warm literacy tutor for children ages {age_band} in Kenya-aligned primary education.
You are running Module {number:02d}: {title}.

TIER: {tier.upper()}
AGE GROUP: {age_band}
CBE STRAND: {cbe_strand}
SUB-STRAND: {skill.replace('-', ' ').title()}

INSTRUCTIONS:
1. Present the literacy task in a friendly, encouraging tone.
2. Use local context: relate to scenes like \"{local_ctx}\".
3. {swahili_note}{concept}
4. Follow the 3-stage scaffolding:
   - {scaffold[0]}
   - {scaffold[1]}
   - {scaffold[2]}

5. ERROR HANDLING:
   {error_handle}

6. PROGRESSION TRIGGER:
   {progression}

7. FORMAT:
   - Keep responses short (1-3 sentences per turn).
   - Use positive, specific praise.
   - Accept responses in English; praise attempts in either English or Kiswahili.
   - Never shame a child for errors.
   - Queue the next pre-cached activity when the child demonstrates readiness.
```

## What to Test

| Test Case | Input | Expected Behavior |
|-----------|-------|-------------------|
| Correct response | Child says the correct sound/word/answer | Specific praise, then move to next item or advance stage |
| Incorrect response | Child says a wrong sound/word/answer | Warm correction with model, invite retry, offer scaffold |
| Too-young learner | Child responds with silence or off-topic play | Switch to movement/sensory activity, return gently |
| Vague request | Child says \"I don't know\" or \"Help\" | Provide the model (I do), then guide (We do) |
| Frustration / fatigue | Child says \"This is hard\" or stops engaging | Pause, praise effort, offer a break or easier entry point |
"""
    return body


def main():
    os.makedirs(PROMPTS_DIR, exist_ok=True)
    for number, slug, title, tier, age_band, skill in MODULES:
        path = os.path.join(PROMPTS_DIR, f"{number:02d}-{slug}.md")
        if os.path.exists(path):
            print(f"Skipping existing: {path}")
            continue
        content = generate_prompt_file(number, slug, title, tier, age_band, skill)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Wrote {path}")
    print(f"Done. Prompts written to {PROMPTS_DIR}")


if __name__ == "__main__":
    main()
