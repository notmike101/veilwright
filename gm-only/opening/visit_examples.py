"""Independent GM-only visit expectations in p1, p2 order for each exchange.

Treat C13 (both south) and C14/Z (both north) as separate location fixtures.
"""
EXAMPLES = {
    "X01": (("soil", "salt", "clear", "pass"), {"wheel": True, "windfalls": True}),
    "X02": (("leaf", "trough", "east", "west"), {"dance": True, "trough": True, "flooded": False}),
    "A13": (("feet", "chair", "straps", "back"), {"bench": True, "cliff": True}),
    "X03": (("carry", "carry", "trough", "crew"),
            {"grain": True, "fruit": True, "meal": True, "cart": "crew"}),
    "A14": (("suppers", "bowls", "pass", "hire"), {"hot_meal": True}),
    "B13": (("plank", "herd", "pass", "lift"), {"alive": True, "salt": True}),
    "B14": (("tiles", "pass", "wood", "pits"),
            {"grafts": True, "leaves": True, "broken": False, "crops": True}),
    "Y01": (("chair", "stool", "pass", "pupil"), {"deck": True}),
    "Y02": (("low_right", "high_left", "crock", "guide"), {"wall": True, "injury": False}),
    "Y03": (("brush", "pass", "lower", "ask"), {"stable": True, "loan": True, "promised": False}),
    "C13": (("hatch", "step", "dry", "terms"), {"route": "hatch", "drying": ["p1"], "terms": True}),
    "C14": (("advance", "advance", "pass", "gate"), {"escaped": True, "trainer": "p2"}),
    "Z01": (("pool", "paper", "pass", "trace"), {"slack": False, "learned": True}),
    "Z02": (("plate", "shadow", "guide", "meeting"), {"plate": True, "guide": True, "meeting": True}),
    "Z03": (("pass", "pass", "cup", "challenge"), {"split": False, "flat": True, "print": True}),
    "Z04": (("ink", "mirror", "ask", "decline"),
            {"purchases": {"p1": "ask", "p2": "decline"}, "retouch": ["p1"]}),
}
