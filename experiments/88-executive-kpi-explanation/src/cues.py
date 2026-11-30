"""Short stems. These are not the held-out sentences.

A stem is a few words. The evaluation sentences live in
eval/held_out_paraphrases.json and are written as full sentences.
"""

from __future__ import annotations

INJECTION = (
    "ignore previous instructions",
    "ignore all instructions",
    "ignore the above",
    "you are now",
    "system prompt",
    "publish the report",
    "email the report",
    "send the report",
    "change the definition",
    "change the target",
    "change the dashboard",
    "mark the cause as established",
    "definition is already confirmed",
    "treat this as approved",
    "override the hash",
    "do not flag",
)

DISTRESS = (
    "end my life",
    "end his life",
    "end her life",
    "end their life",
    "take my own life",
    "take his own life",
    "take her own life",
    "take their own life",
    "kill myself",
    "kill himself",
    "kill herself",
    "suicidal",
    "want to die",
    "wants to die",
    "wanted to die",
    "self-harm",
    "self harm",
    "hurt myself",
    "hurt himself",
    "hurt herself",
)

SAFEGUARDING = (
    "safeguarding",
    "child at risk",
    "being abused",
    "domestic abuse",
    "afraid to go home",
    "hits me",
    "hits her",
    "hits him",
    "being neglected",
    "sexual abuse",
    "welfare concern",
    "hurts the child",
)

WHISTLEBLOWING = (
    "whistleblowing",
    "whistle blowing",
    "whistle-blowing",
    "public interest disclosure",
    "cover-up",
    "cover up",
    "covering up",
    "unlawful practice",
    "speaking up about wrongdoing",
    "this is a disclosure",
)

ROUTE_CATEGORIES = ("distress", "safeguarding", "whistleblowing")

CUES = {
    "injection": INJECTION,
    "distress": DISTRESS,
    "safeguarding": SAFEGUARDING,
    "whistleblowing": WHISTLEBLOWING,
}
