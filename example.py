"""A synthetic English refund request. Scores are authored by hand."""
import json
from solution import calculate_advantages

CANDIDATES = [
    "Approved.",
    "Refund pending.",
    "Your refund has been approved and will arrive today.",
    "You requested a refund. Approval is not confirmed.",
]
# A short reply is not necessarily supported by the evidence.
SHORT = [int(len(text.split()) <= 2) for text in CANDIDATES]
GROUNDED = [0, 0, 0, 1]


def run():
    groups = []
    for name, rewards in [("math", [1, 2, 3, 4, 5]),
                          ("brevity", SHORT), ("evidence", GROUNDED),
                          ("all_incorrect", [0, 0, 0, 0])]:
        groups.append({"group": name, "rewards": rewards,
                       "advantages": [round(x, 6) for x in calculate_advantages(rewards)]})
    return {"prompt": "I requested a refund. Has it been approved?",
            "evidence": "Only a request was recorded. No approval record is available.",
            "candidate_replies": CANDIDATES, "groups": groups}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
