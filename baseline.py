"""The keyword baseline: a fixed word list that reads a command into a proposal, to compare with the model.

Its rules were fixed on 2026-12-01, before the eval ran, and never tuned to the eval commands (docs/decisions.md).
"""

PLUS_WORDS  = ["warm", "warmer", "heat", "hotter", "raise", "increase", "up"]
MINUS_WORDS = ["cool", "cooler", "colder", "lower", "reduce", "decrease", "down"]
NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
}


def keyword_proposal(command):
    """Return {zone, change} read from `command` by the keyword rules.

    A part the command leaves out, or states two different ways, is None, so the validator does not act on it.
    """
    words = command.lower().replace("driver's", "driver").replace("passenger's", "passenger").split()

    cleaned = []
    for word in words:
        cleaned.append(word.strip(".,!?;:"))
    words = cleaned

    if "passenger" in words and "driver" in words:
        zone = None
    elif "passenger" in words:
        zone = "passenger"
    elif "driver" in words:
        zone = "driver"
    else:
        zone = None

    plus_found = False
    minus_found = False
    for word in words:
        if word in PLUS_WORDS:
            plus_found = True
        elif word in MINUS_WORDS:
            minus_found = True

    if plus_found and minus_found:
        direction = None
    elif plus_found:
        direction = 1
    elif minus_found:
        direction = -1
    else:
        direction = None

    amount = None
    amount_conflict = False
    for word in words:
        if word in NUMBER_WORDS:
            value = NUMBER_WORDS[word]
        elif word.isdigit():
            value = int(word)
        else:
            continue
        if amount is None:
            amount = value
        elif value != amount:
            amount_conflict = True

    if amount_conflict:
        amount = None

    if direction is None or amount is None:
        change = None
    else:
        change = direction * amount

    return {"zone": zone, "change": change}
