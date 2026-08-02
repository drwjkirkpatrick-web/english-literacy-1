# English Literacy Scaffolding - 30 Prompt Modules (Ages 5-9)
# Aligned to Kenya CBE Primary Strands: Literacy, Language, Communication

MODULES = [
    # Tier 1: Foundational (Ages 5-6) — Phonemic awareness, letter-sound mapping
    (1,  "letter-sounds-a-m",         "Letter Sounds: a through m",                  "foundational", "5-6", "phonemic-awareness"),
    (2,  "letter-sounds-n-z",         "Letter Sounds: n through z",                  "foundational", "5-6", "phonemic-awareness"),
    (3,  "rhyme-detection",           "Rhyme Detection and Sound Patterns",            "foundational", "5-6", "phonemic-awareness"),
    (4,  "syllable-clapping",         "Syllable Clapping and Word Beats",              "foundational", "5-6", "phonemic-awareness"),
    (5,  "sight-words-set-1",         "Sight Words: Set 1 (the, and, is, a, I)",        "foundational", "5-6", "word-recognition"),
    (6,  "listening-for-beginning",   "Listening for Beginning Sounds",                "foundational", "5-6", "listening-comprehension"),

    # Tier 2: Emergent (Ages 6-7) — Blending, simple sentences, picture cues
    (7,  "cvc-blending",              "CVC Word Blending",                              "emergent", "6-7", "decoding"),
    (8,  "sight-words-set-2",         "Sight Words: Set 2 (to, in, it, you, that)",    "emergent", "6-7", "word-recognition"),
    (9,  "picture-sentence-match",    "Picture-Sentence Matching",                     "emergent", "6-7", "reading-comprehension"),
    (10, "simple-sentence-reading",   "Simple Sentence Reading",                       "emergent", "6-7", "reading-comprehension"),
    (11, "rhyming-word-families",     "Rhyming Word Families",                         "emergent", "6-7", "phonemic-awareness"),
    (12, "dictation-3-words",         "Dictation: 3-Word Sentences",                   "emergent", "6-7", "writing-foundations"),
    (13, "story-listening-retell",    "Story Listening and Oral Retell",               "emergent", "6-7", "listening-comprehension"),
    (14, "predict-from-picture",      "Predicting from Pictures",                      "emergent", "6-7", "reading-comprehension"),

    # Tier 3: Developing (Ages 7-8) — Multi-syllable, sequencing, sentence building
    (15, "consonant-blends",          "Consonant Blends and Digraphs",                 "developing", "7-8", "decoding"),
    (16, "silent-e-rule",             "Silent-e and Long Vowel Rules",                 "developing", "7-8", "decoding"),
    (17, "sentence-building",         "Building Sentences from Word Cards",             "developing", "7-8", "writing-foundations"),
    (18, "story-sequencing",          "Story Sequencing: First, Next, Last",          "developing", "7-8", "reading-comprehension"),
    (19, "wh-questions",              "Answering Wh- Questions",                     "developing", "7-8", "reading-comprehension"),
    (20, "vocabulary-in-context",     "Vocabulary from Context Clues",                 "developing", "7-8", "vocabulary"),
    (21, "fluency-short-passages",    "Fluency: Short Passage Reading",                "developing", "7-8", "fluency"),
    (22, "compare-contrast",         "Compare and Contrast",                          "developing", "7-8", "critical-thinking"),

    # Tier 4: Expanding (Ages 8-9) — Paragraph comprehension, inference, main idea
    (23, "multi-syllable-decoding",   "Multi-Syllable Word Decoding",                  "expanding", "8-9", "decoding"),
    (24, "main-idea",                 "Finding the Main Idea",                         "expanding", "8-9", "reading-comprehension"),
    (25, "inference-from-text",       "Making Inferences from Text",                   "expanding", "8-9", "critical-thinking"),
    (26, "character-motivation",      "Character Motivation and Feelings",             "expanding", "8-9", "critical-thinking"),
    (27, "paragraph-writing",         "Paragraph Writing with Topic Sentence",           "expanding", "8-9", "writing-foundations"),
    (28, "text-features",             "Text Features: Headings, Captions, Maps",      "expanding", "8-9", "reading-comprehension"),
    (29, "cause-and-effect",          "Cause and Effect in Stories",                   "expanding", "8-9", "critical-thinking"),
    (30, "fluency-longer-passages",   "Fluency: Longer Passages and Expression",       "expanding", "8-9", "fluency"),
]

# Strand mapping for CBE Primary Literacy
def get_cbe_strand(skill):
    mapping = {
        "phonemic-awareness":    "Listening and Speaking",
        "word-recognition":      "Reading — Vocabulary and Fluency",
        "decoding":              "Reading — Phonics and Word Analysis",
        "reading-comprehension": "Reading — Comprehension",
        "listening-comprehension": "Listening and Speaking",
        "writing-foundations":   "Writing — Conventions and Composition",
        "vocabulary":            "Reading — Vocabulary and Fluency",
        "fluency":               "Reading — Vocabulary and Fluency",
        "critical-thinking":     "Critical Thinking and Problem Solving",
    }
    return mapping.get(skill, "Literacy")

# Swahili bridge words for cultural grounding
SWAHILI_BRIDGES = {
    "a": "a (like mama)",
    "b": "b (like baba)",
    "m": "m (like maziwa)",
    "n": "n (like nchi)",
    "r": "r (like rafiki)",
    "s": "s (like simba)",
    "t": "t (like tatu)",
    "w": "w (like watoto)",
    "z": "z (like zebra)",
}

# Local context anchors
LOCAL_CONTEXTS = [
    "a mama cooking ugali in the kitchen",
    "children walking to school on a dusty road",
    "a jiko (cooking stove) warming the house",
    "goats grazing near the homestead",
    "a boda-boda rider passing by",
    "mangoes falling from a tree in the sun",
    "children playing football with a homemade ball",
    "a kanga cloth drying on the line",
    "the chai seller at the roadside",
    "rain clouds gathering over the shamba",
    "a grandmother telling stories under a tree",
    "the market vendor arranging sukuma wiki",
]

# Incremental scaffolding stages (I do / We do / You do)
SCAFFOLD_STAGES = {
    "foundational": [
        "MODEL: Teacher reads aloud, points to each letter, says sound slowly",
        "GUIDED: Student repeats after teacher, traces letter in the air",
        "INDEPENDENT: Student says sound and finds the letter on a card",
    ],
    "emergent": [
        "MODEL: Teacher blends sounds aloud while pointing to letters",
        "GUIDED: Student blends with teacher support, uses picture cues",
        "INDEPENDENT: Student reads the word or sentence aloud alone",
    ],
    "developing": [
        "MODEL: Teacher reads passage, thinks aloud about meaning",
        "GUIDED: Student reads with partner support, answers scaffolded questions",
        "INDEPENDENT: Student reads silently, answers in complete sentences",
    ],
    "expanding": [
        "MODEL: Teacher previews text features, sets purpose for reading",
        "GUIDED: Student reads section, discusses with peer using sentence stems",
        "INDEPENDENT: Student reads full passage, completes written response",
    ],
}
