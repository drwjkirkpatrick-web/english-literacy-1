# 200-Session Curriculum Metadata
# Engelmann-method literacy program with East African wildlife, plants, ocean animals

WILDLIFE = {
    "simba": {"en": "lion", "desc": "big cat, king of the animals", "habitat": "grassland"},
    "twiga": {"en": "giraffe", "desc": "long neck, eats leaves from tall trees", "habitat": "savanna"},
    "tembo": {"en": "elephant", "desc": "big ears, long trunk", "habitat": "grassland and forest"},
    "ndovu": {"en": "elephant", "desc": "big ears, long trunk", "habitat": "grassland and forest"},
    "swara": {"en": "gazelle", "desc": "fast runner, jumps high", "habitat": "savanna"},
    "paka": {"en": "cat", "desc": "small and soft", "habitat": "home"},
    "fisi": {"en": "hyena", "desc": "laughs at night", "habitat": "savanna"},
    "papa": {"en": "shark", "desc": "big fish with sharp teeth", "habitat": "ocean"},
    "nyoka": {"en": "snake", "desc": "long and thin, slides on the ground", "habitat": "grass and trees"},
    "tumbili": {"en": "monkey", "desc": "jumps in trees, eats fruit", "habitat": "forest"},
    "kiboko": {"en": "hippo", "desc": "big and fat, lives in water", "habitat": "river and lake"},
    "kifaru": {"en": "rhino", "desc": "big and strong, has a horn", "habitat": "grassland"},
    "duma": {"en": "cheetah", "desc": "fastest runner, spots on fur", "habitat": "savanna"},
    "chui": {"en": "leopard", "desc": "climbs trees, has spots", "habitat": "forest and savanna"},
    "mamba": {"en": "crocodile", "desc": "big and long, lives in water", "habitat": "river"},
    "ndege": {"en": "bird", "desc": "flies in the sky, has wings", "habitat": "air and trees"},
    "popo": {"en": "bat", "desc": "flies at night", "habitat": "caves and trees"},
    "kobe": {"en": "tortoise", "desc": "slow walker, has a hard shell", "habitat": "land and water"},
    "sungura": {"en": "hare", "desc": "fast runner, long ears", "habitat": "grassland"},
    "bweha": {"en": "fox", "desc": "smart and sly, red fur", "habitat": "grassland"},
    "nguruwe": {"en": "warthog", "desc": "has tusks, digs in mud", "habitat": "savanna"},
    "nyani": {"en": "baboon", "desc": "big monkey, walks on ground", "habitat": "rocky hills"},
    "kerengende": {"en": "antelope", "desc": "fast runner, has horns", "habitat": "plains"},
}

OCEAN = {
    "pweza": {"en": "octopus", "desc": "eight arms, changes color", "habitat": "coral reef"},
    "kasa": {"en": "turtle", "desc": "swims in sea, has hard shell", "habitat": "ocean and beach"},
    "samaki": {"en": "fish", "desc": "swims in the sea", "habitat": "ocean"},
    "dolphin": {"en": "dolphin", "desc": "smart, jumps from water", "habitat": "ocean"},
    "whale": {"en": "whale", "desc": "biggest animal, spouts water", "habitat": "deep ocean"},
    "starfish": {"en": "starfish", "desc": "five arms, on the sand", "habitat": "shore"},
    "crab": {"en": "crab", "desc": "walks sideways, has claws", "habitat": "sand and rock"},
    "jellyfish": {"en": "jellyfish", "desc": "soft and clear, floats", "habitat": "ocean"},
    "seahorse": {"en": "seahorse", "desc": "small, holds tail to coral", "habitat": "reef"},
    "coral": {"en": "coral", "desc": "hard and colorful, home for fish", "habitat": "reef"},
    "shrimp": {"en": "shrimp", "desc": "small and pink, swims fast", "habitat": "ocean"},
    "lobster": {"en": "lobster", "desc": "has big claws, walks on sand", "habitat": "rocky sea floor"},
}

PLANTS = {
    "mango": {"en": "mango", "desc": "sweet fruit, yellow when ripe", "habitat": "orchard and garden"},
    "papai": {"en": "papaya", "desc": "orange fruit, grows on tree", "habitat": "garden"},
    "ndizi": {"en": "banana", "desc": "yellow fruit, peels easy", "habitat": "plantation"},
    "miti": {"en": "tree", "desc": "big and tall, has leaves", "habitat": "forest and savanna"},
    "mmea": {"en": "plant", "desc": "green and growing", "habitat": "garden"},
    "ua": {"en": "flower", "desc": "pretty and smells good", "habitat": "garden and field"},
    "majani": {"en": "leaves", "desc": "green, on the tree", "habitat": "forest"},
    "mchicha": {"en": "spinach", "desc": "green leaves, good to eat", "habitat": "garden"},
    "mchungwa": {"en": "orange", "desc": "round and orange, sweet", "habitat": "grove"},
    "muembe": {"en": "mango tree", "desc": "big tree with sweet fruit", "habitat": "orchard"},
    "mnazi": {"en": "coconut palm", "desc": "tall tree, gives coconut", "habitat": "coast"},
    "aloe": {"en": "aloe vera", "desc": "thick leaves, heals skin", "habitat": "dry land"},
    "baobab": {"en": "baobab", "desc": "big fat trunk, stores water", "habitat": "savanna"},
    "mwarobaini": {"en": "neem tree", "desc": "medicine tree, bitter leaves", "habitat": "village and farm"},
    "mikonge": {"en": "palm tree", "desc": "tall tree, has coconuts", "habitat": "coast"},
    "maua": {"en": "flowers", "desc": "pretty, many colors", "habitat": "garden"},
    "matunda": {"en": "fruits", "desc": "sweet, grow on trees", "habitat": "orchard"},
}

# All letter sounds with Swahili anchors (must be in WILDLIFE, OCEAN, or PLANTS)
ALL_SOUNDS = [
    ("m", "tembo", "mmm"), ("a", "samaki", "aaa"), ("s", "simba", "sss"),
    ("t", "twiga", "ttt"), ("r", "fisi", "rrr"), ("i", "pweza", "ih"),
    ("p", "papa", "ppp"), ("n", "ndege", "nnn"), ("o", "popo", "ooo"),
    ("c", "coral", "kkk"), ("d", "dolphin", "ddd"), ("u", "bweha", "uh"),
    ("g", "swara", "ggg"), ("h", "whale", "hhh"), ("e", "ndege", "eh"),
    ("l", "lobster", "lll"), ("f", "fisi", "fff"), ("b", "bweha", "bbb"),
    ("w", "whale", "www"), ("y", "nyoka", "yyy"), ("j", "jellyfish", "jjj"),
    ("z", "swara", "zzz"), ("x", "sungura", "ks"), ("q", "samaki", "kw"),
    ("v", "ndege", "vvv"), ("k", "kiboko", "kkk"),
]

SIGHT_WORDS = [
    "the", "a", "is", "I", "see", "to", "in", "it", "you", "that",
    "and", "he", "she", "we", "they", "his", "her", "my", "your", "said",
    "was", "for", "on", "as", "are", "with", "at", "be", "this", "have",
    "from", "or", "one", "had", "by", "word", "but", "not", "all", "were",
    "when", "can", "there", "each", "which", "do", "how", "their", "if", "will",
]

# Full 200-session data
def build_sessions():
    sessions = []
    w_keys = list(WILDLIFE.keys())
    o_keys = list(OCEAN.keys())
    p_keys = list(PLANTS.keys())
    
    # Phase 1: Sound Mastery (1-50)
    # Sessions 1-26: Single sound introduction (alphabet)
    for i in range(1, 27):
        letter, anchor, sound = ALL_SOUNDS[i-1]
        sessions.append({
            "number": i, "slug": f"sound-{letter}", "title": f"Sound /{sound}/ ({letter.upper()})",
            "phase": "Phase 1", "block": f"Block {1 + (i-1)//10}",
            "skills": ["phonemic awareness"],
            "new_letters": [letter], "review_letters": [], "type": "sound_intro",
            "animal_anchor": anchor, "duration_min": 15, "phase_num": 1,
            "sound": sound,
        })
    
    # Sessions 27-36: CVC blending with reviewed sounds
    for i in range(27, 37):
        idx = (i - 27) % len(ALL_SOUNDS)
        letter, anchor, sound = ALL_SOUNDS[idx]
        sessions.append({
            "number": i, "slug": f"sound-{letter}-cvc", "title": f"CVC Blending /{sound}/",
            "phase": "Phase 1", "block": "Block 3", "skills": ["CVC blending"],
            "new_letters": [letter], "review_letters": [], "type": "sound_cvc",
            "animal_anchor": anchor, "duration_min": 20, "phase_num": 1,
            "sound": sound,
        })
    
    # Sessions 37-40: Reinforcement
    for i in range(37, 41):
        sessions.append({
            "number": i, "slug": f"reinforce-{i}", "title": f"Reinforcement {i-36}",
            "phase": "Phase 1", "block": "Block 4", "skills": ["review"],
            "new_letters": [], "review_letters": [s[0] for s in ALL_SOUNDS],
            "type": "reinforcement", "animal_anchor": w_keys[i % len(w_keys)],
            "duration_min": 20, "phase_num": 1, "sound": "mmm",
        })
    
    # Sessions 41-50: Sight words
    for i in range(41, 51):
        sessions.append({
            "number": i, "slug": f"sight-{i}", "title": f"Sight Words {i-40}",
            "phase": "Phase 1", "block": "Block 5", "skills": ["sight words"],
            "new_letters": [], "review_letters": [], "type": "sight_word",
            "animal_anchor": w_keys[i % len(w_keys)], "duration_min": 20,
            "phase_num": 1, "sound": "mmm",
        })
    
    # Phase 2: Blends & Digraphs (51-100)
    # Sessions 51-80: Blends
    for i in range(51, 81):
        sessions.append({
            "number": i, "slug": f"blend-{i}", "title": f"Blend {i-50}",
            "phase": "Phase 2", "block": f"Block {(i-1)//10 + 1}",
            "skills": [ ["blends", "digraphs"][(i-51)//25] ],
            "new_letters": [], "review_letters": [], "type": "blend",
            "animal_anchor": o_keys[i % len(o_keys)] if i % 2 == 0 else w_keys[i % len(w_keys)],
            "duration_min": 20, "phase_num": 2, "sound": "mmm",
        })
    
    # Sessions 81-100: Digraphs
    for i in range(81, 101):
        sessions.append({
            "number": i, "slug": f"digraph-{i}", "title": f"Digraph {i-80}",
            "phase": "Phase 2", "block": f"Block {(i-1)//10 + 1}",
            "skills": [ ["blends", "digraphs"][(i-81)//25] ],
            "new_letters": [], "review_letters": [], "type": "digraph",
            "animal_anchor": o_keys[i % len(o_keys)] if i % 2 == 0 else w_keys[i % len(w_keys)],
            "duration_min": 20, "phase_num": 2, "sound": "mmm",
        })
    
    # Phase 3: Silent E & Sentences (101-150)
    # Sessions 101-120: Silent e
    for i in range(101, 121):
        sessions.append({
            "number": i, "slug": f"silent-e-{i}", "title": f"Silent E {i-100}",
            "phase": "Phase 3", "block": f"Block {(i-1)//10 + 1}",
            "skills": ["silent e", "long vowels"],
            "new_letters": [], "review_letters": [], "type": "silent_e",
            "animal_anchor": p_keys[i % len(p_keys)] if i % 2 == 0 else w_keys[i % len(w_keys)],
            "duration_min": 20, "phase_num": 3, "sound": "mmm",
        })
    
    # Sessions 121-150: Sentence reading
    for i in range(121, 151):
        sessions.append({
            "number": i, "slug": f"sentence-{i}", "title": f"Sentences {i-120}",
            "phase": "Phase 3", "block": f"Block {(i-1)//10 + 1}",
            "skills": ["sentence reading", "comprehension"],
            "new_letters": [], "review_letters": [], "type": "sentence",
            "animal_anchor": w_keys[i % len(w_keys)], "duration_min": 20,
            "phase_num": 3, "sound": "mmm",
        })
    
    # Phase 4: Comprehension & Fluency (151-200)
    # Sessions 151-175: Comprehension
    for i in range(151, 176):
        sessions.append({
            "number": i, "slug": f"comprehension-{i}", "title": f"Comprehension {i-150}",
            "phase": "Phase 4", "block": f"Block {(i-1)//10 + 1}",
            "skills": ["comprehension", "retelling"],
            "new_letters": [], "review_letters": [], "type": "comprehension",
            "animal_anchor": w_keys[i % len(w_keys)], "duration_min": 22,
            "phase_num": 4, "sound": "mmm",
        })
    
    # Sessions 176-200: Fluency
    for i in range(176, 201):
        sessions.append({
            "number": i, "slug": f"fluency-{i}", "title": f"Fluency {i-175}",
            "phase": "Phase 4", "block": f"Block {(i-1)//10 + 1}",
            "skills": ["fluency", "expression"],
            "new_letters": [], "review_letters": [], "type": "fluency",
            "animal_anchor": w_keys[i % len(w_keys)], "duration_min": 25,
            "phase_num": 4, "sound": "mmm",
        })
    
    return sessions
