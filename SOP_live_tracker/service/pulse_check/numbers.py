"""Number words -> values (English, Gujarati, Telugu) and values -> English words.

Used to write the `{ }` side of a double representation. A conversion that is not certain returns None,
and the caller then asks the annotator instead of fixing (a wrong digit would be a Major error).
"""
from __future__ import annotations

import re

EN_UNITS = {"zero": 0, "nought": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
            "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
            "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19}
EN_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80,
           "ninety": 90}
EN_MULT = {"hundred": 100, "thousand": 1000, "lakh": 100000, "lakhs": 100000, "crore": 10000000,
           "crores": 10000000}
EN_NUMBER_WORDS = set(EN_UNITS) | set(EN_TENS) | set(EN_MULT)

# Gujarati 1-100. Spellings checked against the [spoken]{digits} pairs in the Batch-1 data where they occur;
# common spelling variants included. Anything not listed is not converted.
GU_1_100 = {
    "એક": 1, "બે": 2, "ત્રણ": 3, "ચાર": 4, "પાંચ": 5, "છ": 6, "સાત": 7, "આઠ": 8, "નવ": 9, "દસ": 10, "દશ": 10,
    "અગિયાર": 11, "બાર": 12, "તેર": 13, "ચૌદ": 14, "પંદર": 15, "સોળ": 16, "સત્તર": 17, "અઢાર": 18,
    "ઓગણીસ": 19, "ઓગણીશ": 19, "વીસ": 20, "વીશ": 20, "એકવીસ": 21, "બાવીસ": 22, "તેવીસ": 23, "ત્રેવીસ": 23,
    "ચોવીસ": 24, "પચીસ": 25, "પચ્ચીસ": 25, "છવ્વીસ": 26, "સત્તાવીસ": 27, "સત્યાવીસ": 27, "અઠ્ઠાવીસ": 28,
    "ઓગણત્રીસ": 29, "ત્રીસ": 30, "એકત્રીસ": 31, "બત્રીસ": 32, "તેત્રીસ": 33, "ચોત્રીસ": 34, "પાંત્રીસ": 35,
    "છત્રીસ": 36, "સાડત્રીસ": 37, "આડત્રીસ": 38, "ઓગણચાલીસ": 39, "ચાલીસ": 40, "ચાળીસ": 40, "એકતાલીસ": 41,
    "બેતાલીસ": 42, "તેતાલીસ": 43, "ચુમ્માલીસ": 44, "પિસ્તાલીસ": 45, "છેતાલીસ": 46, "સુડતાલીસ": 47,
    "અડતાલીસ": 48, "ઓગણપચાસ": 49, "પચાસ": 50, "એકાવન": 51, "એકકાવન": 51, "બાવન": 52, "ત્રેપન": 53,
    "ચોપન": 54, "પંચાવન": 55, "છપ્પન": 56, "સત્તાવન": 57, "અઠ્ઠાવન": 58, "ઓગણસાઠ": 59, "સાઠ": 60,
    "એકસઠ": 61, "બાસઠ": 62, "ત્રેસઠ": 63, "ચોસઠ": 64, "પાંસઠ": 65, "છાસઠ": 66, "સડસઠ": 67, "અડસઠ": 68,
    "ઓગણસિત્તેર": 69, "સિત્તેર": 70, "એકોતેર": 71, "બોતેર": 72, "તોતેર": 73, "ચુમોતેર": 74, "પંચોતેર": 75,
    "છોતેર": 76, "સિત્યોતેર": 77, "ઇઠ્યોતેર": 78, "ઓગણએંસી": 79, "એંસી": 80, "એક્યાસી": 81, "બ્યાસી": 82,
    "ત્યાસી": 83, "ચોર્યાસી": 84, "પંચાસી": 85, "છ્યાસી": 86, "સિત્યાસી": 87, "ઇઠ્યાસી": 88, "નેવ્યાસી": 89,
    "નેવું": 90, "એકાણું": 91, "બાણું": 92, "ત્રાણું": 93, "ચોરાણું": 94, "પંચાણું": 95, "છન્નું": 96,
    "સત્તાણું": 97, "અઠ્ઠાણું": 98, "નવ્વાણું": 99,
}
GU_MULT = {"સો": 100, "હજાર": 1000, "લાખ": 100000, "કરોડ": 10000000}
# "<n>સો" written as one word (બસો 200, પંદરસો 1500, પાનસો 500 – seen in the data)
GU_HUNDREDS = {"બસો": 200, "બસ્સો": 200, "ત્રણસો": 300, "ચારસો": 400, "પાંચસો": 500, "પાનસો": 500, "છસો": 600,
               "સાતસો": 700, "આઠસો": 800, "નવસો": 900, "પંદરસો": 1500}

TE_1_19 = {"ఒకటి": 1, "ఒక": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5, "అయిదు": 5, "ఆరు": 6, "ఏడు": 7,
           "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10, "పదకొండు": 11, "పన్నెండు": 12, "పదమూడు": 13,
           "పద్నాలుగు": 14, "పదిహేను": 15, "పదహారు": 16, "పదిహేడు": 17, "పద్దెనిమిది": 18,
           "పందొమ్మిది": 19}
TE_TENS = {"ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, "యాభై": 50, "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80,
           "తొంభై": 90}
TE_MULT = {"వంద": 100, "వందల": 100, "వెయ్యి": 1000, "వేల": 1000, "లక్ష": 100000, "లక్షల": 100000,
           "కోటి": 10000000}

NATIVE_NUMBER_WORDS = set(GU_1_100) | set(GU_MULT) | set(GU_HUNDREDS) | set(TE_1_19) | set(TE_TENS) | set(TE_MULT)
ALL_NUMBER_WORDS = EN_NUMBER_WORDS | NATIVE_NUMBER_WORDS
MULT_WORDS = set(EN_MULT) | set(GU_MULT) | set(GU_HUNDREDS) | set(TE_MULT)

_SMALL = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
          "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS_W = {v: k for k, v in EN_TENS.items()}


def en_words(n: int) -> str:
    """0..99 -> English words (the SOP writes small non-clinical numbers in words)."""
    if n < 20:
        return _SMALL[n]
    t, u = divmod(n, 10)
    return _TENS_W[t * 10] + ("" if u == 0 else " " + _SMALL[u])


def is_number_word(tok: str) -> bool:
    return tok.lower() in EN_NUMBER_WORDS or tok in NATIVE_NUMBER_WORDS


def _small(tok: str) -> int | None:
    """value of one word below 100, or None"""
    t = tok.lower()
    if t in EN_UNITS:
        return EN_UNITS[t]
    if t in EN_TENS:
        return EN_TENS[t]
    if tok in GU_1_100:
        return GU_1_100[tok]
    if tok in TE_1_19:
        return TE_1_19[tok]
    if tok in TE_TENS:
        return TE_TENS[tok]
    return None


def _mult(tok: str) -> int | None:
    t = tok.lower()
    return EN_MULT.get(t) or GU_MULT.get(tok) or TE_MULT.get(tok)


def parse_number(words: list[str]) -> int | None:
    """Standard reading of a number phrase: 'five thousand' 5000, 'seventy two' 72, 'બે હજાર ઓગણીસ' 2019,
    'one hundred and twenty' 120, 'ఇరవై ఐదు' 25. Spoken shorthand 'six fifty' (650) / 'one forty' (140): a
    1-9 word followed by a 10-99 group is read as hundreds. Returns None when the phrase is not a clean number."""
    toks = [w for w in words if w.lower() != "and"]
    if not toks:
        return None
    # one-word hundreds (બસો, પંદરસો) and digit-free compounds
    total, cur, seen = 0, 0, False
    groups: list[int] = []   # for the 'six fifty' shorthand
    i = 0
    while i < len(toks):
        w = toks[i]
        if w in GU_HUNDREDS:
            cur += GU_HUNDREDS[w]
            seen = True
            groups = []
            i += 1
            continue
        m = _mult(w)
        if m:
            if m == 100:
                cur = (cur or 1) * 100
            else:
                total += (cur or 1) * m
                cur = 0
            seen = True
            groups = []
            i += 1
            continue
        v = _small(w)
        if v is None:
            return None
        # tens + unit ('seventy two', 'ఇరవై ఐదు')
        if v >= 20 and v % 10 == 0 and i + 1 < len(toks):
            u = _small(toks[i + 1])
            if u is not None and 0 < u < 10 and not _mult(toks[i + 1]):
                v += u
                i += 1
        if cur % 100 != 0 and not seen:
            # second group without a multiplier: shorthand like 'six fifty', 'one forty'
            if len(groups) == 1 and 1 <= groups[0] <= 9 and 10 <= v <= 99:
                cur = groups[0] * 100 + v
                groups.append(v)
                i += 1
                continue
            return None
        if cur and cur % 100 == 0 and v < 100:
            cur += v
        elif cur == 0:
            cur = v
        else:
            return None
        groups.append(v)
        i += 1
    return total + cur


_DIGITS = re.compile(r"^\d+$")


def to_digits(words: list[str]) -> str | None:
    """'one forty by ninety' -> '140/90' (BP reading); otherwise parse_number as a string."""
    low = [w.lower() for w in words]
    if "by" in low:
        k = low.index("by")
        a, b = parse_number(words[:k]), parse_number(words[k + 1:])
        return f"{a}/{b}" if a is not None and b is not None else None
    v = parse_number(words)
    return None if v is None else str(v)
