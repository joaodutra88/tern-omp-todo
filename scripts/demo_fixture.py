"""A stand-in omp session for scripts/demo.py: a conversation, the status line and omp's todo checklist, over TSP.

The todo moves on to the next task each time the number in the step file (argv[1]) goes up.
"""
import json
import sys
import time
from pathlib import Path

ESC = "\x1b"
TASKS = [
    ("Read", ["Read the issue", "Find the parser"]),
    ("Fix the CSV parser", [
        "Reproduce the quoted-comma bug",
        "Write a failing test for quoted fields",
        "Handle escaped quotes inside a field",
        "Keep the streaming reader under 64 KB",
        "Run the parser tests",
    ]),
    ("Ship", ["Update the changelog", "Open the pull request"]),
]
FIRST_ACTIVE = 3
STATUS = [
    "1m 12s · Writing the test",
    "2m 03s · Handling escaped quotes",
    "2m 48s · Measuring the reader",
]
CONVERSATION = [
    "The parser splits on every comma, even inside quotes, so \"Smith, John\" becomes two columns.",
    "The fix belongs in the tokenizer: a quote opens a field that only a closing quote ends.",
    "I'll start with a failing test that feeds it a quoted field with a comma and an escaped quote.",
] * 6


def send(verb, obj):
    sys.stdout.write(f"{ESC}_tsp;{verb};{json.dumps(obj, ensure_ascii=False)}{ESC}\\")
    sys.stdout.flush()


def phases(step):
    active, n, out = FIRST_ACTIVE + step, 0, []
    for p, (title, texts) in enumerate(TASKS):
        items = []
        for text in texts:
            status = "done" if n < active else "active" if n == active else "pending"
            items.append({"id": f"t{n}", "text": text, "status": status})
            n += 1
        out.append({"id": f"p{p}", "title": title, "items": items})
    return out


def read_step(path):
    try:
        return int(path.read_text() or 0)
    except (OSError, ValueError):
        return None


def main():
    step_file = Path(sys.argv[1])
    step = 0
    send("o", {"id": "s1", "mode": "inline", "title": "omp", "role": "omp.session", "font": "sans"})
    send("f", {"sf": "s1", "s": 1, "ops": [
        ["add", "main", "s1", None, {"id": "main", "k": "col", "c": [
            {"id": f"m{n}", "k": "text", "p": {"text": t}} for n, t in enumerate(CONVERSATION)
        ]}],
        ["add", "dock", "s1", None, {"id": "dock", "k": "col", "c": [
            {"id": "act", "k": "row", "p": {"role": "omp.hud.activity", "gap": "sm", "align": "center"}, "c": [
                {"id": "st", "k": "col", "p": {"role": "omp.hud.status"}, "c": [
                    {"id": "st.t", "k": "text", "p": {"text": STATUS[0]}}]},
                {"id": "todo", "k": "checklist", "p": {"role": "omp.hud.todo", "mode": "hud", "phases": phases(0)}},
            ]},
            {"id": "comp", "k": "col", "p": {"role": "demo.composer"}, "c": [
                {"id": "comp.t", "k": "text", "p": {"text": "Ask anything"}},
            ]},
        ]}],
    ]})
    seq = 1
    while True:
        time.sleep(0.05)
        s = read_step(step_file)
        if s is None or s == step:
            continue
        step, seq = s, seq + 1
        send("f", {"sf": "s1", "s": seq, "ops": [
            ["set", "todo", {"phases": phases(step)}],
            ["text", "st.t", "replace", STATUS[step]],
        ]})


main()
