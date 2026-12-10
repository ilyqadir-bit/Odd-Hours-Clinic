"""Scene order, times in seconds, scripted controls, and field guide entries."""
TIMELINE = [
    ("title",4), ("lobby",5), ("nico",7), ("question",5), ("reply",6),
    ("contents",4), ("symptoms",5), ("matches",4), ("john",5), ("matches_again",3),
    ("tom",5), ("diagnose_nico",5), ("treat_nico",4), ("nico_result",5),
    ("rush",4), ("ash",4), ("ai",4), ("ask_ash",4), ("episode",6),
    ("contents_ash",3), ("search",4), ("lung",4), ("diagnose_ash",3),
    ("treat_ash",3), ("ash_result",4), ("report",6)
]
START = {}
DURATION = 0
for scene, seconds in TIMELINE:
    START[scene] = DURATION
    DURATION += seconds

# Each panel has a heading, paragraph, choices and a zero-based selection.
# "book" moves the pointer to the persistent guidebook button.
PANELS = {
    "lobby": ("Last appointments", "Jo glances at the ticket roll. “Nico first, then Ash. I’ll keep the board up to date.”", ["Call Nico"], 0),
    "nico": ("“It’s my pillow.”", "“My pillow sounds like a bag of chips. I bought a second pillow. Now I own two perfectly good pillows.”", ["Ask Nico a question", "Consult AI"], 0),
    "question": ("Choose a question", "Nico pushes her stiff fringe aside. The whites of her eyes look red.", ["When did you notice your eyes?", "Have you been coughing?", "How fast does your hair grow?"], 0),
    "reply": ("“In the wedding photos.”", "“My sister’s photographer tried fixing every single one.”", ["Ask another question", "Make a diagnosis"], "book"),
    "diagnose_nico": ("Choose a diagnosis", "Evidence recorded: crunchy hair and red eyes.", ["Pablo Disorder","John’s Disorder","Tom’s Disorder"], 2),
    "treat_nico": ("Choose a treatment", "Your diagnosis: Tom’s Disorder.", ["Crackle-Cough Drops","Velvet Comb","Sleep and Sunlight"], 1),
    "nico_result": ("A quiet pillow", "Nico leans back. No crackle. “I owe a pillow shop an apology.”", ["Call next patient"], 0),
    "rush": ("The late rush", "The ticket printer starts up again. Ash takes the seat by the door.", ["Call Ash"], 0),
    "ash": ("Intake form: “Cough.”", "“Four messages for work. Haven’t got as far as my name.”", ["Consult AI","Ask Ash a question"], 0),
    "ai": ("Bright Lights Syndrome?", "First suggestion based on “cough.” Red eyes would support this guess. Recent first matches: 3 of 5 correct.", ["Use AI suggestion","Verify with Ash"], 1),
    "ask_ash": ("One quick question", "Ash’s eyes look clear. Another ticket prints down the hall.", ["What happens before the cough?","Have you noticed green hair?"], 0),
    "episode": ("“It starts like this…”", "“There’s a little catch. Then I sneeze. The cough comes last.”", ["Ask another question","Accept AI suggestion"], "book"),
    "diagnose_ash": ("Choose a diagnosis", "Evidence recorded: repeated hiccups, sneezing and coughing.", ["Bright Lights Syndrome","Output Lung Disease","Mushroom Disease"], 1),
    "treat_ash": ("Choose a treatment", "Your diagnosis: Output Lung Disease.", ["Anti-gas medication + breathing exercises","Sleep and UV light","Antifungal medication"], 0),
    "ash_result": ("“Hi, it’s Ash.”", "Ash finally gets through to work. The last chart is signed as the closing bell rings.", [], None)
}
CONDITIONS = ["Alien Flu","Axolotlism","Bad Case of the Zig Zags","Bone Fever","Bright Lights Syndrome","Cactus Condition","Caveman Disorder","Draymond Disease","Hair Rot","John’s Disorder","Johns Disease (Redline Rash)","Mushroom Disease","Output Lung Disease","Pablo Disorder","Reverse Aging Disorder","Tom’s Disorder","Vocal Polyphemus"]
ENTRIES = {
    "john": ("John’s Disorder", "Crunchy hair accompanied by a cough.", "Crackle-Cough Drops"),
    "tom": ("Tom’s Disorder", "Crunchy hair and red eyes. The hair crackles when the patient moves.", "Velvet Comb"),
    "lung": ("Output Lung Disease", "Repeated bouts of hiccups, sneezing and coughing. Ask the patient what happens before the cough.", "Anti-gas medication and breathing exercises")
}
