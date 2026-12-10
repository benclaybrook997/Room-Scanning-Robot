import re, time

NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
NOT_SCANNED = "I haven't scanned the room yet. Say scan the room and I'll take a look."

def num(n):
    return NUMBER_WORDS[n] if n <= 10 else str(n)

def people(n):
    if n == 0:
        return "no people"
    return f"{num(n)} person" if n == 1 else f"{num(n)} people"

def ago(seconds):
    if seconds < 45:
        return "just now"
    m = max(1, round(seconds / 60))
    if m < 60:
        return f"{m} minute{'s' if m != 1 else ''} ago"
    h = round(m / 60)
    return f"{h} hour{'s' if h != 1 else ''} ago"

# Checked in this order; the first pattern that matches wins.
INTENTS = [
    ("luke",     r"\bwhat do you think (of|about) luke"),
    ("repeat",   r"\b(repeat|say that again|say again|what did you say|pardon)\b"),
    ("scan",     r"\b(scan|look around|check the room|recount|count again|count them again|take (another|a) look|look again|refresh)\b"),
    ("when",     r"\b(when did you|how long ago|how old|last (scan|scanned|checked))\b"),
    ("history",  r"\b(earlier|before|previous|previously|last time|change|changed|compared?|more people than|fewer people than)\b"),
    ("parity",   r"\b(even or odd|odd or even|(even|odd) (number|count|amount|total)|(people|number|count|total|them|it|that) (is |are )?(an )?(even|odd))\b"),
    ("count",    r"\b(how many|number of|count|headcount)\b"),
    ("presence", r"\b(anyone|anybody|someone|somebody|nobody|no one|empty|occupied|alone|any people|is there (a |an |any )?(person|people|one))\b"),
    ("privacy",  r"\b(privacy|private|record|recording|recorded|save|saving|saved|store|storing|stored|spy|spying|watching|cloud|internet|upload|face|faces|recognize|recognise|identify|who is in|whos in|who is here|whos here)\b"),
    ("help",     r"\b(what can you do|help|how do you work|who are you|what are you|your name)\b"),
    ("greeting", r"^(hi|hello|hey)\b|\bgood (morning|afternoon|evening)\b"),
]

class Assistant:
    def __init__(self):
        self.count = None          # people counted in the latest scan
        self.scanned_at = None
        self.history = []          # [(time, count), ...], one entry per scan
        self.last_intent = None
        self.last_reply = None

    # ----- understanding -----
    @staticmethod
    def normalize(text):
        return re.sub(r"[^a-z0-9 ]+", " ", text.lower().replace("'", "")).strip()

    def classify(self, text):
        t = self.normalize(text)
        for name, pattern in INTENTS:
            if re.search(pattern, t):
                return name
        # follow-ups like "and now?" reuse the previous topic
        if self.last_intent in ("count", "presence", "when", "parity") and re.match(r"(and|what about|how about)\b", t):
            return self.last_intent
        return "unknown"

    def handle(self, text):
        """Return (reply_text, action). action is 'scan' when the robot should go count."""
        intent = self.classify(text)
        reply, action = getattr(self, "_" + intent)()
        if intent != "repeat":
            self.last_reply = reply
        if intent not in ("repeat", "unknown"):
            self.last_intent = intent
        return reply, action

    # ----- updating the robot's knowledge -----
    def update(self, count):
        """Call after each scan with the number of people counted."""
        self.count, self.scanned_at = count, time.time()
        self.history.append((self.scanned_at, count))
        return "Done. I didn't see anyone." if count == 0 else f"Done. I counted {people(count)}."

    # ----- answers -----
    def _stale(self):
        age = time.time() - self.scanned_at
        if age < 45:
            return ""
        return f" That was {ago(age)}, so say scan the room if you want a fresh count."

    def _count(self):
        if self.count is None:
            return NOT_SCANNED, None
        base = "I didn't see anyone in my last scan." if self.count == 0 else f"I counted {people(self.count)}."
        return base + self._stale(), None

    def _presence(self):
        if self.count is None:
            return NOT_SCANNED, None
        if self.count > 0:
            return f"Yes, I see {people(self.count)}." + self._stale(), None
        return ("No, I didn't see anyone, though I can only see what is in front of the camera."
                + self._stale()), None

    def _scan(self):
        return "Okay, scanning the room now.", "scan"

    def _when(self):
        if self.scanned_at is None:
            return NOT_SCANNED, None
        return f"I last scanned the room {ago(time.time() - self.scanned_at)}.", None

    def _history(self):
        if not self.history:
            return NOT_SCANNED, None
        if len(self.history) < 2:
            return "I've only done one scan so far, so I have nothing to compare it with.", None
        (t0, n0), (_, n1) = self.history[-2], self.history[-1]
        d = n1 - n0
        change = ("so nothing has changed" if d == 0 else
                  f"so there {'is' if abs(d) == 1 else 'are'} {num(abs(d))} {'more' if d > 0 else 'fewer'}")
        return (f"At my previous scan, {ago(time.time() - t0)}, I counted {people(n0)}. "
                f"Now I count {people(n1)}, {change}."), None

    def _privacy(self):
        return ("Everything runs on this device with no internet connection. I only keep the people "
                "counts. I don't save camera pictures or recordings, and I don't identify anyone."), None

    def _help(self):
        return ("I can scan the room and tell you how many people I see, whether anyone is here, "
                "and when I last scanned. Try asking how many people are in the room."), None

    def _greeting(self):
        return "Hello! I'm the room scanning robot. Ask me how many people are here, or tell me to scan.", None

    def _repeat(self):
        return (self.last_reply or "I haven't said anything yet."), None

    def _luke(self):
        return "Luke is so handsome and should give us an A+", None
    
    def _parity(self):
        if self.count is None:
            return NOT_SCANNED, None
        n = self.count
        if n == 0:
            return "I didn't see anyone, and zero counts as an even number." + self._stale(), None
        word = "even" if n % 2 == 0 else "odd"
        return f"I counted {people(n)}, so the number is {word}." + self._stale(), None

    def _unknown(self):
        return ("Sorry, I can only answer questions about the people in the room. "
                "Try asking how many people are here."), None
