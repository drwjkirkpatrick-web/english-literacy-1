#!/usr/bin/env python3
"""
Precached Phrase Database Builder
Creates assets/phrases.db with every letter sound, word, sentence, praise, correction,
and transition phrase needed across all 30 modules.
Run: python3 scripts/build_phrase_db.py
"""

import sqlite3
import os
import sys
import json
import hashlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from modules import MODULES, SWAHILI_BRIDGES

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "phrases.db")
AUDIO_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")


def ensure_dirs():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    os.makedirs(AUDIO_DIR, exist_ok=True)


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS phrases")
    c.execute("""
        CREATE TABLE phrases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phrase_text TEXT NOT NULL,
            module_id INTEGER,
            tier TEXT,
            phrase_type TEXT NOT NULL,  -- letter_sound, word, sentence, praise, correction, transition, instruction
            audio_path TEXT,
            checksum TEXT,
            duration_estimate_ms INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("DROP TABLE IF EXISTS modules_meta")
    c.execute("""
        CREATE TABLE modules_meta (
            module_id INTEGER PRIMARY KEY,
            slug TEXT,
            title TEXT,
            tier TEXT,
            age_band TEXT,
            skill TEXT,
            cbe_strand TEXT,
            phrase_count INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    return conn


def phrase_checksum(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def insert_phrase(conn, text, module_id, tier, phrase_type, audio_filename=None):
    c = conn.cursor()
    audio_path = os.path.join("assets", "audio", audio_filename) if audio_filename else None
    checksum = phrase_checksum(text)
    # Rough duration estimate: ~150ms per word + 200ms base
    word_count = len(text.split())
    duration = 200 + (word_count * 150)
    c.execute("""
        INSERT INTO phrases (phrase_text, module_id, tier, phrase_type, audio_path, checksum, duration_estimate_ms)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (text, module_id, tier, phrase_type, audio_path, checksum, duration))
    return c.lastrowid


def build_all_phrases(conn):
    """Populate the database with every phrase needed for all 30 modules."""
    c = conn.cursor()
    total = 0

    for number, slug, title, tier, age_band, skill in MODULES:
        # Store module metadata
        from modules import get_cbe_strand
        cbe_strand = get_cbe_strand(skill)
        c.execute("""
            INSERT OR REPLACE INTO modules_meta (module_id, slug, title, tier, age_band, skill, cbe_strand)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (number, slug, title, tier, age_band, skill, cbe_strand))

        module_phrases = 0

        # --- LETTER SOUND MODULES (01, 02) ---
        if number == 1:
            letters = list("abcdefghijklm")
            for letter in letters:
                insert_phrase(conn, letter, number, tier, "letter_sound", f"{number:02d}_letter_{letter}.wav")
                module_phrases += 1
            # Swahili anchors
            for letter, word in [("a", "apple"), ("b", "baba"), ("m", "maziwa"), ("w", "watoto")]:
                insert_phrase(conn, f"/{letter}/ like {word}!", number, tier, "praise", f"{number:02d}_praise_{letter}.wav")
                module_phrases += 1

        elif number == 2:
            letters = list("nopqrstuvwxyz")
            for letter in letters:
                insert_phrase(conn, letter, number, tier, "letter_sound", f"{number:02d}_letter_{letter}.wav")
                module_phrases += 1
            for letter, word in [("s", "simba"), ("z", "zebra"), ("n", "nchi"), ("r", "rafiki")]:
                insert_phrase(conn, f"/{letter}/ like {word}!", number, tier, "praise", f"{number:02d}_praise_{letter}.wav")
                module_phrases += 1

        # --- RHYME DETECTION (03) ---
        elif number == 3:
            rhyme_sets = [
                ("cat", "hat", "sun"),
                ("dog", "log", "cat"),
                ("sun", "fun", "mat"),
                ("hen", "pen", "pig"),
            ]
            for w1, w2, w3 in rhyme_sets:
                insert_phrase(conn, f"{w1}, {w2}, {w3}", number, tier, "word", f"{number:02d}_words_{w1}_{w2}_{w3}.wav")
                module_phrases += 1
            insert_phrase(conn, "Which two words rhyme?", number, tier, "instruction", f"{number:02d}_which_rhyme.wav")
            module_phrases += 1

        # --- SYLLABLE CLAPPING (04) ---
        elif number == 4:
            words = ["mama", "watoto", "ugali", "kenya", "simba", "rafiki", "shamba"]
            for word in words:
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                insert_phrase(conn, f"Clap with me: {word}!", number, tier, "instruction", f"{number:02d}_clap_{word}.wav")
                module_phrases += 2

        # --- SIGHT WORDS (05, 08) ---
        elif number == 5:
            words = ["the", "and", "is", "a", "I"]
            for word in words:
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                module_phrases += 1
            insert_phrase(conn, "Look at this word. Say it fast!", number, tier, "instruction", f"{number:02d}_say_fast.wav")
            module_phrases += 1

        elif number == 8:
            words = ["to", "in", "it", "you", "that"]
            for word in words:
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                module_phrases += 1

        # --- LISTENING FOR BEGINNING SOUNDS (06) ---
        elif number == 6:
            words = ["boda", "goat", "mango", "school", "water", "zebra"]
            for word in words:
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                insert_phrase(conn, f"What is the first sound in {word}?", number, tier, "instruction", f"{number:02d}_first_sound_{word}.wav")
                module_phrases += 2

        # --- CVC BLENDING (07) ---
        elif number == 7:
            cvc_words = ["cat", "hat", "mat", "sat", "dog", "log", "sun", "fun", "pen", "hen"]
            for word in cvc_words:
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                insert_phrase(conn, f"{word[0]}-a-{word[2]}", number, tier, "instruction", f"{number:02d}_blend_{word}.wav")
                module_phrases += 2

        # --- PICTURE SENTENCE MATCH (09) ---
        elif number == 9:
            sentences = [
                "The goat eats grass.",
                "The child drinks water.",
                "Mama cooks ugali.",
                "The sun is hot.",
            ]
            for sent in sentences:
                insert_phrase(conn, sent, number, tier, "sentence", f"{number:02d}_sent_{sent.replace(' ', '_').replace('.', '')}.wav")
                module_phrases += 1

        # --- SIMPLE SENTENCE READING (10) ---
        elif number == 10:
            sentences = [
                "I see a cat.",
                "The sun is big.",
                "Mama and I walk.",
                "It is a hot day.",
            ]
            for sent in sentences:
                insert_phrase(conn, sent, number, tier, "sentence", f"{number:02d}_sent_{sent.replace(' ', '_').replace('.', '')}.wav")
                module_phrases += 1

        # --- RHYMING WORD FAMILIES (11) ---
        elif number == 11:
            families = {
                "-at": ["cat", "hat", "mat", "sat"],
                "-og": ["dog", "log", "frog"],
                "-un": ["sun", "fun", "run"],
            }
            for family, words in families.items():
                insert_phrase(conn, f"The {family} family", number, tier, "instruction", f"{number:02d}_family_{family.replace('-', '')}.wav")
                for word in words:
                    insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                module_phrases += 1 + len(words)

        # --- DICTATION (12) ---
        elif number == 12:
            dictations = [
                "The cat sat.",
                "I see mama.",
                "A big sun.",
                "The dog runs.",
            ]
            for sent in dictations:
                insert_phrase(conn, sent, number, tier, "sentence", f"{number:02d}_dict_{sent.replace(' ', '_').replace('.', '')}.wav")
                module_phrases += 1

        # --- STORY LISTENING (13) ---
        elif number == 13:
            stories = [
                "Mama cooks ugali. The children eat. They go to school. They learn to read.",
                "Simba sleeps under the tree. The sun is hot. Simba wakes up. He walks to the river.",
            ]
            for story in stories:
                insert_phrase(conn, story, number, tier, "sentence", f"{number:02d}_story_{hashlib.md5(story.encode()).hexdigest()[:6]}.wav")
                module_phrases += 1
            insert_phrase(conn, "Tell me the story. What happened first?", number, tier, "instruction", f"{number:02d}_retell_prompt.wav")
            module_phrases += 1

        # --- PREDICT FROM PICTURE (14) ---
        elif number == 14:
            insert_phrase(conn, "Look at the picture. What do you think will happen next?", number, tier, "instruction", f"{number:02d}_predict_prompt.wav")
            module_phrases += 1

        # --- CONSONANT BLENDS (15) ---
        elif number == 15:
            blends = ["br", "st", "fl", "gr", "tr", "cl", "sn", "sw"]
            words = ["bread", "star", "flag", "grass", "tree", "cloud", "snake", "sweet"]
            for blend, word in zip(blends, words):
                insert_phrase(conn, f"/{blend}/ like in {word}", number, tier, "instruction", f"{number:02d}_blend_{blend}.wav")
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                module_phrases += 2

        # --- SILENT E (16) ---
        elif number == 16:
            words = ["cake", "bike", "home", "rope", "cube", "bone", "make", "take"]
            for word in words:
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                insert_phrase(conn, f"The e is silent. The {word[0]} says its name.", number, tier, "instruction", f"{number:02d}_rule_{word}.wav")
                module_phrases += 2

        # --- SENTENCE BUILDING (17) ---
        elif number == 17:
            sentences = [
                "The goat eats grass.",
                "I walk to school.",
                "Mama cooks good food.",
            ]
            for sent in sentences:
                insert_phrase(conn, sent, number, tier, "sentence", f"{number:02d}_sent_{sent.replace(' ', '_').replace('.', '')}.wav")
                module_phrases += 1
            insert_phrase(conn, "Put the words in order.", number, tier, "instruction", f"{number:02d}_order_prompt.wav")
            module_phrases += 1

        # --- STORY SEQUENCING (18) ---
        elif number == 18:
            insert_phrase(conn, "First, the child wakes up. Next, they eat. Last, they go to school.", number, tier, "sentence", f"{number:02d}_sequence_example.wav")
            insert_phrase(conn, "Tell me: What happened first? Next? Last?", number, tier, "instruction", f"{number:02d}_sequence_prompt.wav")
            module_phrases += 2

        # --- WH QUESTIONS (19) ---
        elif number == 19:
            questions = [
                "Who is in the story?",
                "What did they do?",
                "Where did they go?",
                "When did it happen?",
                "Why did they do it?",
            ]
            for q in questions:
                insert_phrase(conn, q, number, tier, "instruction", f"{number:02d}_q_{q.replace(' ', '_').replace('?', '')}.wav")
                module_phrases += 1

        # --- VOCABULARY IN CONTEXT (20) ---
        elif number == 20:
            contexts = [
                ("The mango was ripe and sweet.", "ripe", "ready to eat"),
                ("The road was dusty and long.", "dusty", "covered in dry dirt"),
            ]
            for sent, target, meaning in contexts:
                insert_phrase(conn, sent, number, tier, "sentence", f"{number:02d}_ctx_{target}.wav")
                insert_phrase(conn, f"What does {target} mean?", number, tier, "instruction", f"{number:02d}_ask_{target}.wav")
                module_phrases += 2

        # --- FLUENCY SHORT PASSAGES (21) ---
        elif number == 21:
            passages = [
                "Mama wakes up early. She makes chai. The children wake up. They eat and go to school. The sun is rising. It is a good day.",
            ]
            for p in passages:
                insert_phrase(conn, p, number, tier, "sentence", f"{number:02d}_passage_{hashlib.md5(p.encode()).hexdigest()[:6]}.wav")
                module_phrases += 1

        # --- COMPARE AND CONTRAST (22) ---
        elif number == 22:
            insert_phrase(conn, "How are a goat and a cow the same? How are they different?", number, tier, "instruction", f"{number:02d}_compare_prompt.wav")
            module_phrases += 1

        # --- MULTI-SYLLABLE DECODING (23) ---
        elif number == 23:
            words = ["butterfly", "elephant", "waterfall", "yesterday", "tomorrow"]
            for word in words:
                insert_phrase(conn, word, number, tier, "word", f"{number:02d}_word_{word}.wav")
                syllables = "-".join([word[i:i+2] for i in range(0, len(word), 2)]) if len(word) > 4 else word
                insert_phrase(conn, f"Break it into parts: {syllables}", number, tier, "instruction", f"{number:02d}_break_{word}.wav")
                module_phrases += 2

        # --- MAIN IDEA (24) ---
        elif number == 24:
            insert_phrase(conn, "What is this paragraph mostly about?", number, tier, "instruction", f"{number:02d}_mainidea_prompt.wav")
            module_phrases += 1

        # --- INFERENCE (25) ---
        elif number == 25:
            insert_phrase(conn, "The sky is dark. The wind is strong. What will happen next?", number, tier, "sentence", f"{number:02d}_infer_example.wav")
            insert_phrase(conn, "What do you think? Use clues from the story.", number, tier, "instruction", f"{number:02d}_infer_prompt.wav")
            module_phrases += 2

        # --- CHARACTER MOTIVATION (26) ---
        elif number == 26:
            insert_phrase(conn, "Why did the character feel sad? What happened?", number, tier, "instruction", f"{number:02d}_motive_prompt.wav")
            module_phrases += 1

        # --- PARAGRAPH WRITING (27) ---
        elif number == 27:
            insert_phrase(conn, "Write a paragraph. Start with a topic sentence. Add two detail sentences. End with a closing sentence.", number, tier, "instruction", f"{number:02d}_paragraph_prompt.wav")
            module_phrases += 1

        # --- TEXT FEATURES (28) ---
        elif number == 28:
            insert_phrase(conn, "Look at the heading. What will this part tell us?", number, tier, "instruction", f"{number:02d}_heading_prompt.wav")
            insert_phrase(conn, "Read the caption. What does it explain?", number, tier, "instruction", f"{number:02d}_caption_prompt.wav")
            module_phrases += 2

        # --- CAUSE AND EFFECT (29) ---
        elif number == 29:
            insert_phrase(conn, "It rained hard. The road became muddy. What caused the mud?", number, tier, "instruction", f"{number:02d}_cause_prompt.wav")
            module_phrases += 1

        # --- FLUENCY LONGER PASSAGES (30) ---
        elif number == 30:
            passages = [
                "Every morning, Mama wakes up before the sun. She lights the jiko and makes chai. The smell fills the house. The children hear the sounds and wake up too. They wash their faces and sit at the table. Mama serves ugali and sukuma wiki. After breakfast, the children put on their shoes. They walk down the dusty road to school. Along the way, they see goats grazing and birds singing. At school, they greet their teacher and open their books. It is time to learn.",
            ]
            for p in passages:
                insert_phrase(conn, p, number, tier, "sentence", f"{number:02d}_passage_{hashlib.md5(p.encode()).hexdigest()[:6]}.wav")
                module_phrases += 1

        # --- UNIVERSAL: CORRECTION PHRASES PER TIER ---
        correction_phrases = {
            "foundational": [
                "Let's try again together.",
                "Listen to the sound: ",
                "Watch my mouth.",
                "You are learning. That is good!",
            ],
            "emergent": [
                "Look at this part again.",
                "What sound does this letter make?",
                "Use the picture to help you.",
                "Almost! Say it with me.",
            ],
            "developing": [
                "Read it one more time.",
                "Find the word that gives you a clue.",
                "Think about what makes sense.",
                "Good try. Here is a hint.",
            ],
            "expanding": [
                "What do you already know about this?",
                "Find the evidence in the text.",
                "Reread the sentence carefully.",
                "Explain your thinking.",
            ],
        }
        for phrase in correction_phrases.get(tier, correction_phrases["foundational"]):
            insert_phrase(conn, phrase, number, tier, "correction", f"{number:02d}_corr_{phrase_checksum(phrase)}.wav")
            module_phrases += 1

        # --- UNIVERSAL: PRAISE PHRASES PER TIER ---
        praise_phrases = {
            "foundational": [
                "Good job!",
                "You said it just right!",
                "I heard your strong voice!",
                "That is the sound!",
            ],
            "emergent": [
                "Excellent reading!",
                "You blended those sounds perfectly!",
                "I can see you are thinking!",
                "You did that all by yourself!",
            ],
            "developing": [
                "Great answer! You used the text.",
                "Your sentence is clear and complete.",
                "I like how you explained your thinking.",
                "You are reading with good expression!",
            ],
            "expanding": [
                "Outstanding analysis!",
                "You found the evidence. Well done.",
                "Your paragraph has a strong topic sentence.",
                "You are ready to teach a friend!",
            ],
        }
        for phrase in praise_phrases.get(tier, praise_phrases["foundational"]):
            insert_phrase(conn, phrase, number, tier, "praise", f"{number:02d}_praise_{phrase_checksum(phrase)}.wav")
            module_phrases += 1

        # --- UNIVERSAL: TRANSITION PHRASES ---
        transitions = [
            "Let's try the next one.",
            "Are you ready?",
            "Now it is your turn.",
            "Let's do it together.",
            "Take your time.",
        ]
        for phrase in transitions:
            insert_phrase(conn, phrase, number, tier, "transition", f"{number:02d}_trans_{phrase_checksum(phrase)}.wav")
            module_phrases += 1

        # Update module phrase count
        c.execute("UPDATE modules_meta SET phrase_count = ? WHERE module_id = ?", (module_phrases, number))
        total += module_phrases

    conn.commit()
    print(f"Built phrase database: {total} phrases across {len(MODULES)} modules")
    print(f"Database: {DB_PATH}")


def generate_manifest(conn):
    """Generate a JSON manifest of all phrases for offline packaging."""
    c = conn.cursor()
    c.execute("SELECT phrase_text, module_id, tier, phrase_type, audio_path, checksum FROM phrases ORDER BY module_id, phrase_type")
    rows = c.fetchall()
    manifest = {
        "version": "1.0.0",
        "total_phrases": len(rows),
        "modules": {}
    }
    for text, module_id, tier, ptype, audio_path, checksum in rows:
        mid = str(module_id)
        if mid not in manifest["modules"]:
            manifest["modules"][mid] = {"tier": tier, "phrases": []}
        manifest["modules"][mid]["phrases"].append({
            "text": text,
            "type": ptype,
            "audio": audio_path,
            "checksum": checksum,
        })
    manifest_path = os.path.join(os.path.dirname(__file__), "..", "assets", "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Manifest written: {manifest_path}")


def show_stats(conn):
    c = conn.cursor()
    c.execute("SELECT phrase_type, COUNT(*) FROM phrases GROUP BY phrase_type")
    print("\nPhrase type breakdown:")
    for ptype, count in c.fetchall():
        print(f"  {ptype:20s}: {count:4d}")
    c.execute("SELECT COUNT(DISTINCT module_id) FROM phrases")
    total_modules = c.fetchone()[0]
    print(f"\nTotal modules covered: {total_modules}")


def main():
    ensure_dirs()
    conn = init_db()
    build_all_phrases(conn)
    generate_manifest(conn)
    show_stats(conn)
    conn.close()


if __name__ == "__main__":
    main()
