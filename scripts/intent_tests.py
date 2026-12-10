from answers import Assistant

TESTS = [
    ("How many people are in the room?", "count"), ("how many folks are here", "count"),
    ("What's the headcount?", "count"), ("Can you tell me the number of people?", "count"),
    ("How many humans are in this room", "count"), ("count the people in here", "count"),
    ("Is anyone here?", "presence"), ("Is there anybody in the room?", "presence"),
    ("Is the room empty?", "presence"), ("Is somebody in there?", "presence"),
    ("Are we alone?", "presence"), ("Do you see anyone?", "presence"),
    ("Is the room occupied?", "presence"), ("Is there a person in the room?", "presence"),
    ("Scan the room.", "scan"), ("Look around.", "scan"), ("Take another look.", "scan"),
    ("Can you check the room again?", "scan"), ("Please recount.", "scan"), ("Count again please.", "scan"),
    ("When did you last scan?", "when"), ("How long ago was that?", "when"), ("How old is that count?", "when"),
    ("How many people were here earlier?", "history"), ("Did the number change?", "history"),
    ("Are there more people than before?", "history"), ("What was it last time?", "history"),
    ("Are you recording me?", "privacy"), ("Do you save pictures?", "privacy"),
    ("Is this connected to the internet?", "privacy"), ("Do you recognize faces?", "privacy"),
    ("Hello", "greeting"), ("Hi there", "greeting"), ("What can you do?", "help"), ("Who are you?", "help"),
    ("Can you repeat that?", "repeat"), ("What did you say?", "repeat"),
    ("What's the weather today?", "unknown"), ("Tell me a joke.", "unknown"), ("What time is it?", "unknown"), 
    ("Is the number of people even?", "parity"), ("Is it an odd number?", "parity"),
    ("Even or odd?", "parity"), ("Are there an even number of people?", "parity"),
]

bot = Assistant()
ok = 0
for question, expected in TESTS:
    got = bot.classify(question)
    ok += got == expected
    if got != expected:
        print(f"MISS: {question!r} -> {got} (expected {expected})")
print(f"{ok}/{len(TESTS)} correct = {100 * ok / len(TESTS):.0f}%")
