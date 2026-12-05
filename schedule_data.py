
ROOMS = [ 
    # we can grab the first word
    # when we are evaluating same building check
    ("Beach 201", 18),
    ("Beach 301", 25),
    ("Frank 119", 95),
    ("Loft 206", 55),
    ("Loft 310", 48),
    ("James 325", 110),
    ("Roman 201", 40),
    ("Roman 216", 80),
    ("Slater 003", 32),
]

TIMES = [
    "10 AM",
    "11 AM",
    "12 PM",
    "1 PM",
    "2 PM",
    "3 PM",
]

FACILITATORS = [
    "Lock",
    "Glen",
    "Banks",
    "Richards",
    "Shaw",
    "Singer",
    "Uther",
    "Tyler",
    "Numen",
    "Zeldin",
]

FEATURE_MAP = {
    "room": ROOMS,
    "time": TIMES,
    "facilitator": FACILITATORS, 
}

ACTIVITIES = {
    "SLA101A": {
        "enrollment": 40,
        "preferred_facilitators": ["Glen", "Lock", "Banks"],
        "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
    },
    "SLA101B": {
        "enrollment": 35,
        "preferred_facilitators": ["Glen", "Lock", "Banks"],
        "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
    },
    "SLA191A": {
        "enrollment": 45,
        "preferred_facilitators": ["Glen", "Lock", "Banks"],
        "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
    },
    "SLA191B": {
        "enrollment": 40,
        "preferred_facilitators": ["Glen", "Lock", "Banks"],
        "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
    },
    "SLA201": {
        "enrollment": 60,
        "preferred_facilitators": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
        "other_facilitators": ["Richards", "Uther", "Shaw"],
    },
    "SLA291": {
        "enrollment": 50,
        "preferred_facilitators": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
        "other_facilitators": ["Richards", "Uther", "Shaw"],
    },
    "SLA303": {
        "enrollment": 25,
        "preferred_facilitators": ["Glen", "Zeldin"],
        "other_facilitators": ["Banks"],
    },
    "SLA304": {
        "enrollment": 20,
        "preferred_facilitators": ["Singer", "Uther"],
        "other_facilitators": ["Richards"],
    },
    "SLA394": {
        "enrollment": 15,
        "preferred_facilitators": ["Tyler", "Singer"],
        "other_facilitators": ["Richards", "Zeldin"],
    },
    "SLA449": {
        "enrollment": 30,
        "preferred_facilitators": ["Tyler", "Zeldin", "Uther"],
        "other_facilitators": ["Zeldin", "Shaw"],
    },
    "SLA451": {
        "enrollment": 90,
        "preferred_facilitators": ["Lock", "Banks", "Zeldin"],
        "other_facilitators": ["Tyler", "Singer", "Shaw", "Glen"],
    },
}