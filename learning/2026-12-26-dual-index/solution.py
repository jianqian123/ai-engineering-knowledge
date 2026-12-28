"""English synthetic manuals. Each tuple holds two sentences and two aligned triples."""
import re
from fractions import Fraction

DOCS = {
    "A": ("The H1 hub supports the Mist sensor after a local reset.",
          "Hold the blue button during pairing.",
          "H1 supports Mist after local reset", "pairing requires holding blue button"),
    "B": ("For Mist on H1 the minimum firmware is F7.",
          "Restart the hub after the update and wait for the light to settle.",
          "Mist H1 requires F7", "update requires hub restart and light settling"),
    "C": ("H1S supports Mist without a reset.",
          "Pair the sensor near the hub.",
          "H1S supports Mist without reset", "Mist pairing near hub"),
    "D": ("Mist on H1S requires firmware F8.",
          "Check the version before pairing.",
          "Mist H1S requires F8", "pairing requires version check"),
    "E": ("The Volt sensor works with H1 using a bridge.",
          "Keep the bridge dry.",
          "Volt H1 needs bridge", "bridge stays dry"),
    "F": ("Volt needs firmware F8 on the H1 hub.",
          "Disconnect the bridge and wait for a solid light before the update.",
          "Volt H1 needs F8", "update requires bridge disconnection and solid light"),
    "G": ("H1S supports the Volt sensor directly.",
          "No bridge is necessary.",
          "H1S supports Volt directly", "Volt H1S needs no bridge"),
    "H": ("The minimum firmware for Volt on H1S is F7.",
          "Read the version in the hub menu before adding a new device.",
          "Volt H1S requires F7", "device addition requires hub menu version check"),
    "I": ("Leaf pairs with H1 indoors.",
          "The hub must stay indoors during pairing.",
          "Leaf pairs H1 indoors", "pairing requires indoor hub"),
    "J": ("Leaf on H1 requires firmware F7.",
          "Use the hub menu to check the version.",
          "Leaf H1 requires F7", "version check uses hub menu"),
    "K": ("The H1S hub supports Leaf outdoors under cover.",
          "Keep the sensor away from rain and direct sunlight during pairing.",
          "H1S supports Leaf outdoors under cover", "pairing avoids rain and direct sunlight"),
    "L": ("Leaf needs F8 on H1S.",
          "Restart the hub after installing the firmware.",
          "Leaf H1S needs F8", "firmware installation requires hub restart"),
}

# ID, question, required sources, forbidden sources (opposite hub).
CASES = (
    ("S1", "Does H1 support Mist after a local reset?", "A", "CDGHKL"),
    ("S2", "Which firmware does Volt need on H1S?", "H", "ABEFIJ"),
    ("S3", "Can Leaf pair indoors with H1?", "I", "CDGHKL"),
    ("S4", "Does Mist on H1S require a reset?", "C", "ABEFIJ"),
    ("M1", "Does Mist work after a reset on H1 and which firmware is required?", "AB", "CDGHKL"),
    ("M2", "Does Volt on H1 need a bridge and what firmware does it need?", "EF", "CDGHKL"),
    ("M3", "Can Leaf work outdoors under cover on H1S and which firmware is needed?", "KL", "ABEFIJ"),
    ("M4", "Can I pair Volt directly with H1S and what minimum firmware is needed?", "GH", "ABEFIJ"),
    ("N1", "Is F7 the minimum firmware for Mist on H1?", "B", "CDGHKL"),
    ("N2", "Does H1S need a bridge for the Volt sensor?", "G", "ABEFIJ"),
    ("N3", "Does Leaf on H1S require F7?", "L", "ABEFIJ"),
    ("N4", "Can I use F7 with Volt on the H1 hub?", "F", "CDGHKL"),
)


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def score(query, text):
    a, b = set(words(query)), set(words(text))
    return Fraction(len(a & b), len(a | b)) if a or b else Fraction(0)


def best_score(query, mode, doc):
    first, second, one, two = doc
    rows = {"A": (first + " " + second,), "B": (first, second), "C": (one, two)}
    return max(score(query, row) for row in rows[mode])


def rank(query, mode, docs=DOCS):
    if mode not in ("A", "B", "C"):
        raise ValueError("unknown index")
    return sorted(docs, key=lambda key: (-best_score(query, mode, docs[key]), key))


def third_options(query, mode):
    """Vary only the third source. Keep the first two document IDs fixed."""
    prefix = rank(query, "A")[:2]
    remaining = [k for k in rank(query, mode) if k not in prefix]
    top = best_score(query, mode, DOCS[remaining[0]])
    return [k for k in remaining if best_score(query, mode, DOCS[k]) == top]


def coverage_bounds(mode):
    low = high = 0
    for _, query, needed, _ in CASES:
        prefix = rank(query, "A")[:2]
        flags = [set(needed) <= set(prefix + [k]) for k in third_options(query, mode)]
        low += all(flags)
        high += any(flags)
    return low, high


def retrieve(query, mode):
    primary = rank(query, "A")
    if mode == "A":
        return primary[:3]
    extra = next(key for key in rank(query, mode) if key not in primary[:2])
    return primary[:2] + [extra]


def evaluate(mode):
    for name, query, needed, banned in CASES:
        ids = retrieve(query, mode)
        count = sum(len(words(t)) for key in ids for t in DOCS[key][:2])
        yield (name, "".join(ids), count, set(needed) <= set(ids), bool(set(banned) & set(ids)))


def metrics(rows):
    rows = list(rows)
    return (sum(r[3] for r in rows), sum(r[4] for r in rows),
            sum(r[3] and not r[4] for r in rows), sum(r[2] for r in rows))


if __name__ == "__main__":
    for mode in "ABC":
        data = list(evaluate(mode))
        for row in data:
            print(mode, *row)
        print(mode, "third-slot bounds", coverage_bounds(mode))
        for group in ("S", "M", "N", ""):
            print(mode, group or "all", metrics(r for r in data if r[0].startswith(group)))
