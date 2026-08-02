# English Literacy 1

> *Locally-hosted English literacy scaffolding for children ages 5–9 in English-speaking African nations. 30 testable LLM prompt modules aligned to Kenya CBE (Competency-Based Education) standards, designed for low-resource environments with incremental I-do / We-do / You-do learning stages.*

## Problem

Many English-speaking African nations face persistently low literacy rates. Traditional resources — textbooks, trained teachers, structured curricula — are scarce. This project provides a **locally hostable, LLM-driven tutoring system** that can run on modest hardware (Raspberry Pi, Jetson, or offline laptop) and scaffold reading skills from letter sounds through paragraph-level fluency.

## Audience

- Ages 5–9 (Lower Primary, Kenya CBE aligned)
- Students with limited prior English exposure
- Schools, community learning centers, or home study with a single device

## Structure

| Tier | Modules | Ages | Focus |
|------|---------|------|-------|
| Foundational | 01–06 | 5–6 | Phonemic awareness, letter sounds, sight words |
| Emergent | 07–14 | 6–7 | CVC blending, simple sentences, picture matching |
| Developing | 15–22 | 7–8 | Consonant blends, sequencing, wh-questions, fluency |
| Expanding | 23–30 | 8–9 | Multi-syllable decoding, inference, main idea, paragraph writing |

## CBE Alignment

All modules map to Kenya CBE Primary strands:

- **Listening and Speaking** — phonemic awareness, oral retell
- **Reading — Phonics and Word Analysis** — letter sounds, blending, digraphs
- **Reading — Vocabulary and Fluency** — sight words, passage reading
- **Reading — Comprehension** — prediction, sequencing, inference, main idea
- **Writing — Conventions and Composition** — dictation, sentence building, paragraphs
- **Critical Thinking and Problem Solving** — compare/contrast, cause/effect, character motivation

## Scaffolding Design

Every module follows the **incremental 3-stage scaffold**:

1. **I do** — Tutor models the skill (sound, word, strategy)
2. **We do** — Tutor and child practice together with support
3. **You do** — Child practices independently; tutor monitors

Error handling is warm and specific. Progression triggers are explicit and data-driven.

## Local Context

Prompts embed culturally familiar anchors:
- Swahili bridge words (maziwa → /m/, simba → /s/)
- Kenyan scenes (jiko, boda-boda, shamba, sukuma wiki)
- Everyday experiences (walking to school, playing football, market visits)

## Prompt Modules

| # | Module | Skill |
|---|--------|-------|
| 01 | Letter Sounds: a through m | Phonemic Awareness |
| 02 | Letter Sounds: n through z | Phonemic Awareness |
| 03 | Rhyme Detection and Sound Patterns | Phonemic Awareness |
| 04 | Syllable Clapping and Word Beats | Phonemic Awareness |
| 05 | Sight Words: Set 1 | Word Recognition |
| 06 | Listening for Beginning Sounds | Listening Comprehension |
| 07 | CVC Word Blending | Decoding |
| 08 | Sight Words: Set 2 | Word Recognition |
| 09 | Picture-Sentence Matching | Reading Comprehension |
| 10 | Simple Sentence Reading | Reading Comprehension |
| 11 | Rhyming Word Families | Phonemic Awareness |
| 12 | Dictation: 3-Word Sentences | Writing Foundations |
| 13 | Story Listening and Oral Retell | Listening Comprehension |
| 14 | Predicting from Pictures | Reading Comprehension |
| 15 | Consonant Blends and Digraphs | Decoding |
| 16 | Silent-e and Long Vowel Rules | Decoding |
| 17 | Building Sentences from Word Cards | Writing Foundations |
| 18 | Story Sequencing: First, Next, Last | Reading Comprehension |
| 19 | Answering Wh- Questions | Reading Comprehension |
| 20 | Vocabulary from Context Clues | Vocabulary |
| 21 | Fluency: Short Passage Reading | Fluency |
| 22 | Compare and Contrast | Critical Thinking |
| 23 | Multi-Syllable Word Decoding | Decoding |
| 24 | Finding the Main Idea | Reading Comprehension |
| 25 | Making Inferences from Text | Critical Thinking |
| 26 | Character Motivation and Feelings | Critical Thinking |
| 27 | Paragraph Writing with Topic Sentence | Writing Foundations |
| 28 | Text Features: Headings, Captions, Maps | Reading Comprehension |
| 29 | Cause and Effect in Stories | Critical Thinking |
| 30 | Fluency: Longer Passages and Expression | Fluency |

## Test Harness

```bash
# List all modules
python3 tests/test_prompts.py --list

# Validate all 30 prompt files
python3 tests/test_prompts.py --validate --non-interactive

# Summary report
python3 tests/test_prompts.py --summary

# View a specific prompt
python3 tests/test_prompts.py --prompt 7
```

## Generating Prompts

The prompt files are deterministically generated from `tests/modules.py` metadata using:

```bash
python3 scripts/generate_prompts.py
```

This allows rapid iteration — edit the metadata and regenerate all 30 files in seconds.

## Local LLM Deployment

Each prompt is a **system prompt** designed to be loaded into a local LLM (Ollama, llama.cpp, etc.):

```bash
# Example with Ollama
ollama create english-literacy-tutor -f prompts/01-letter-sounds-a-m.md
```

In a real deployment, a small application layer:
1. Tracks student progress per module
2. Loads the appropriate system prompt based on current tier
3. Queues pre-cached activities in order
4. Detects progression triggers (80% accuracy across 2 sessions)
5. Handles error states with warm, culturally grounded responses

## Design Principles

- **Low-resource first** — Works offline on a single device
- **Testable** — Every prompt has 5 explicit test cases
- **Incremental** — No skill is assumed; scaffolding builds from zero
- **Culturally grounded** — Kenyan/East African context, not generic Western defaults
- **CBE aligned** — Strand mapping, competency language, and assessment rubrics follow Kenya Ministry of Education standards
- **Child-safe** — No shame, no punishment, movement breaks built in

## License

MIT — freely usable in schools, homes, and community centers across Kenya and beyond.

## Contributing

Add new modules by editing `tests/modules.py` and running `scripts/generate_prompts.py`. Run `tests/test_prompts.py --validate` before committing.
