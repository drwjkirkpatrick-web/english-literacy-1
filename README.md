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

## 200 Engelmann-Method Lesson Plans

The `lessons/` directory contains **200 fully scaffolded lesson plans** built from the *Teach Your Child to Read in 100 Easy Lessons* methodology, expanded and slowed to 200 sessions for maximum reinforcement. Every lesson uses East African wildlife, plants, and ocean animals as reading anchors.

### Curriculum Arc

| Phase | Sessions | Focus | Duration |
|-------|----------|-------|----------|
| **Phase 1: Sound Mastery** | 1–26 | 26 letter sounds, oral blending, CVC words, sight words, sentences | 15–20 min |
| **Phase 2: Blends & Digraphs** | 51–100 | Consonant blends (br, cr, dr…), digraphs (sh, ch, th, wh, ph) | 20 min |
| **Phase 3: Silent E & Sentences** | 101–150 | Long vowel patterns, sentence fluency, comprehension | 20 min |
| **Phase 4: Comprehension & Fluency** | 151–200 | Paragraph reading, retelling, timed fluency, expression | 22–25 min |

### Engelmann Method Features

- **Scripted I do / We do / You do tasks** in every lesson
- **Finger tracking** instruction for left-to-right eye movement
- **Oral blending:** "Say it slow… now say it fast"
- **Warm correction scripts** — no shaming
- **Specific praise** tied to the animal anchor
- **CBE BE/AE/ME/EE assessment** rubric in every lesson
- **Teacher reflection checklist** and **parent home-practice script**

### East African Content Rotation

| Category | Anchors | Examples |
|----------|---------|----------|
| **Wildlife** | 23 animals | simba (lion), twiga (giraffe), tembo (elephant), duma (cheetah), chui (leopard) |
| **Ocean** | 12 animals | pweza (octopus), samaki (fish), dolphin, whale, kasa (turtle) |
| **Plants** | 17 plants | mango, baobab, mnazi (coconut palm), mwarobaini (neem) |

Lessons are deterministically generated from `lessons/lesson_modules.py` and can be rebuilt with:

```bash
python3 -c "
import sys; sys.path.insert(0, 'lessons')
from lesson_modules import build_sessions
sessions = build_sessions()
print(f'200 sessions ready: {sessions[0][\"title\"]} → {sessions[-1][\"title\"]}')
"
```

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

# Run improvement tests (error detector, state machine, tracker, etc.)
python3 tests/test_improvements.py
```

## Quick Start

### 1. Set up the phrase database

```bash
python3 scripts/build_phrase_db.py
```

This creates `assets/phrases.db` with **583 precached phrases**:
- 26 letter sounds (a-z)
- 68 words and sentences
- 128 praise phrases (tiered)
- 120 correction phrases (tiered)
- 68 instructions
- 150 transitions
- Plus a `manifest.json` for offline packaging

### 2. Run the interactive tutor (text-only mode)

```bash
python3 scripts/tutor_cli.py --student Wanjiku_Muthoni --module 1 --no-tts
```

The CLI walks through MODELING → GUIDED_PRACTICE → INDEPENDENT → CHECKING with live error detection.

### 3. Track progress

```bash
# Initialize the database
python3 tracker/progress_tracker.py init

# Add a student
python3 tracker/progress_tracker.py add-student "Wanjiku Muthoni" --age 6 --grade "Grade 1"

# Record attempts from a session
python3 tracker/progress_tracker.py record Wanjiku_Muthoni 1 "cat" "bat" 0 --error-pattern substitution --scaffold-state GUIDED_PRACTICE

# End session and calculate CBE rubric
python3 tracker/progress_tracker.py end-session Wanjiku_Muthoni 1

# View report
python3 tracker/progress_tracker.py report Wanjiku_Muthoni
```

### 4. Generate teacher dashboard

```bash
# Single student report
python3 scripts/teacher_dashboard.py --student Wanjiku_Muthoni --output wanjiku_report.html

# Class-wide report
python3 scripts/teacher_dashboard.py --class --output class_report.html
```

### 5. Load prompts for Ollama

```bash
# Extract system prompt from a module
python3 scripts/prompt_loader.py --module 1 --output system.txt

# With runtime state injection
python3 scripts/prompt_loader.py --module 1 --inject-state GUIDED_PRACTICE --inject-student Wanjiku
```

## TTS (Text-to-Speech)

### Option A: Piper (offline, preferred)

```bash
# Download a Piper model (e.g., en_US-lessac)
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json

# Set environment variables
export PIPER_MODEL=/path/to/en_US-lessac-medium.onnx
export PIPER_EXE=piper

# Generate all audio
python3 scripts/tts_engine.py --batch-from-db
```

### Option B: espeak-ng (lightweight fallback)

```bash
sudo apt-get install espeak-ng
python3 scripts/tts_engine.py --speak "Hello child" --output hello.wav
```

### Option C: No TTS (text-only)

The interactive tutor and all scripts work in `--no-tts` mode. The tutor prints everything to screen.

## Offline Packaging

Package all assets for a zero-internet deployment:

```bash
# Build DB, generate audio, verify, create zip
python3 scripts/package_offline.py --all

# Verify existing package
python3 scripts/package_offline.py --verify
```

Output: `assets/offline_package/english-literacy-offline-v1.zip`

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     INTERACTIVE TUTOR                        │
│                  (scripts/tutor_cli.py)                      │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐ │
│  │   Prompt    │  │   Scaffold   │  │   Error Detector    │ │
│  │   Loader    │  │  State Mach  │  │   (7 patterns)      │ │
│  └─────────────┘  └──────────────┘  └─────────────────────┘ │
│         │                  │                   │              │
│         ▼                  ▼                   ▼              │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐ │
│  │   TTS       │  │  Progress    │  │   Phrase DB         │ │
│  │  Engine     │  │  Tracker     │  │   (583 phrases)     │ │
│  │ Piper/      │  │  (CBE rubric)│  │   SQLite            │ │
│  │ espeak      │  │              │  │                     │ │
│  └─────────────┘  └──────────────┘  └─────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Design Principles

- **Low-resource first** — Works offline on a single device (Raspberry Pi, Jetson, laptop)
- **Testable** — Every prompt has 5 explicit test cases; every subsystem has unit tests
- **Incremental** — No skill assumed; I-do / We-do / You-do scaffolding from zero
- **Culturally grounded** — Kenyan/East African context, Swahili anchors, local scenes
- **CBE aligned** — Strand mapping, BE/AE/ME/EE rubric, competency-based progression
- **Child-safe** — No shame, warm corrections, movement breaks, fatigue detection
- **Precached phonics** — 583 audio phrases guarantee consistent letter/word pronunciation

## Test Suite

| Test File | Tests | Coverage |
|-----------|-------|----------|
| `test_prompts.py` | 30 | Prompt structure, fenced blocks, CBE refs, test tables |
| `test_improvements.py` | 26 | Error detector, state machine, tracker, prompt loader, integration |
| `test_nanny.py` | 22 | Ollama client, literacy error DB, config, keep-alive, integration |
| `test_lessons.py` | 6 | 200 lesson plans: count, sequence, structure, content, Engelmann compliance |

Run all: `python3 tests/test_prompts.py --validate --non-interactive && python3 tests/test_improvements.py && python3 tests/test_nanny.py && python3 tests/test_lessons.py`

## Baby-LLM-Nanny Integration

The **baby-llm-nanny** system provides automated prompt quality assurance:

### Components

| Module | Purpose |
|--------|---------|
| `nanny/ollama_client.py` | Ollama HTTP client with retry, timeout, keep-alive |
| `nanny/prompt_evaluator.py` | Evaluate LLM responses against test cases (warmth, scaffold, cultural anchors) |
| `nanny/literacy_error_db.py` | Detect 10 error patterns: shaming, too long, missing scaffold, generic praise, no local context, no error recovery, too abstract, no Swahili bridge, fatigue without activity, demands without modeling |
| `nanny/prompt_reviewer.py` | Iterative review loop: generate→evaluate→correct→regenerate |
| `nanny/config.py` | Unified JSON config for model, TTS, scaffolding thresholds |
| `nanny/logger.py` | Structured logging with colors and rotation |

### Usage

```bash
# Evaluate a single prompt module against live LLM
python3 nanny/prompt_evaluator.py --module 1 --model qwen2.5:3b

# Batch evaluate all 30 prompts
python3 scripts/batch_eval.py --model qwen2.5:3b --output eval_report.json

# Review and auto-correct a failing prompt
python3 nanny/prompt_reviewer.py --module 1 --model qwen2.5:3b --max-iterations 3

# Detect errors in a tutor response
python3 nanny/literacy_error_db.py --detect "That's wrong!" --tier foundational --auto-fix

# Start keep-alive daemon
python3 scripts/keep_alive_daemon.py --model qwen2.5:3b --interval 120 --daemon

# Check daemon status
python3 scripts/keep_alive_daemon.py --status

# Check Ollama health
python3 nanny/ollama_client.py --check --model qwen2.5:3b
```

### Quality of Life Features

- **Keep-Alive Daemon** — Prevents model unload between sessions (5-15s load time saved)
- **Retry Logic** — 3 retries with exponential backoff on Ollama failures
- **Unified Config** — `~/.config/english-literacy/config.json` controls all components
- **Structured Logging** — Color-coded console output + optional file rotation
- **Offline Mode** — All components work without Ollama (text-only, deterministic)

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        INTERACTIVE TUTOR                           │
│                     (scripts/tutor_cli.py)                        │
├─────────────┬──────────────┬─────────────────┬────────────────────┤
│   Prompt    │   Scaffold   │  Error Pattern  │   Baby-LLM-Nanny   │
│   Loader    │  State Mach  │    Detector     │  Quality Assurance │
├─────────────┼──────────────┼─────────────────┼────────────────────┤
│    TTS      │   Progress   │   Phrase DB      │  Ollama Client     │
│  Piper/     │  Tracker     │   (583 phrases)   │  (retry, keep-alive)│
│  espeak     │  (CBE rubric)│   SQLite          │                    │
├─────────────┴──────────────┴─────────────────┴────────────────────┤
│                     nanny/ — Quality Assurance                        │
│  prompt_evaluator  literacy_error_db  prompt_reviewer  config/logger  │
└─────────────────────────────────────────────────────────────────────┘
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
