"""Checks how learn.py stores what the user decides, in a temporary copy. python -B test_learn.py"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d")

with tempfile.TemporaryDirectory() as tmp:
    box = Path(tmp) / "skill"
    shutil.copytree(HERE, box, ignore=shutil.ignore_patterns("bank", "inbox", "examples", "__pycache__"))
    rules = box / "library/lessons.json"

    def learn(*args, fails=False):
        run = subprocess.run([sys.executable, "-B", "-X", "utf8", str(box / "scripts/learn.py"), *args],
                             capture_output=True, text=True, encoding="utf-8")
        assert (run.returncode != 0) == fails, (args, run.stdout, run.stderr)
        return run.stdout + run.stderr

    def lesson(key):
        return next(r for r in json.loads(rules.read_text(encoding="utf-8")) if key in (r["id"], r["rule"]))

    # an old lesson: the words stay, new words are added, the time is stored
    old = lesson("S2")
    assert "date" not in old and "said" not in old
    learn("ruling", "S2", "rejected", "more of it here")
    new = lesson("S2")
    assert new["said"] == old["why"] + " / more of it here" and new["why"] == old["why"] and new["ruling"] == "rejected"
    assert STAMP.fullmatch(new["date"]) and new["from"] == old["from"] and new["id"] == "S2"
    learn("ruling", "S2", "approved", "more of it here")
    assert lesson("S2")["said"] == new["said"] and lesson("S2")["ruling"] == "approved"
    learn("ruling", "S2", "rejected", "no / never")
    learn("ruling", "S2", "approved", "more of it here")
    assert lesson("S2")["said"] == old["why"] + " / more of it here / no/never / more of it here"
    assert "exact words" in learn("ruling", "S2", "rejected", fails=True)

    # a new rule of the user needs the words; a second word is added
    assert "--said" in learn("lesson", "Let the bell ring out", "--from", "user", fails=True)
    assert "--from user" in learn("lesson", "Let the bell ring out", "--from", "film: Bell", "--said", "ring", fails=True)
    assert "approved" in learn("lesson", "Let the bell ring out", "--from", "user", "--said", 'let it ring "longer"')
    learn("lesson", "Let the bell ring out", "--from", "user", "--said", "yes, always")
    bell = lesson("Let the bell ring out")
    assert bell["said"] == 'let it ring "longer" / yes, always' and STAMP.fullmatch(bell["date"])

    # two rules in Chinese, or with another sign, are two lessons
    for rule in ("BGM 要轻", "BGM 要响", "Music +3 dB", "Music -3 dB"):
        learn("lesson", rule, "--from", "user", "--said", rule)
    assert len({lesson(rule)["id"] for rule in ("BGM 要轻", "BGM 要响", "Music +3 dB", "Music -3 dB")}) == 4

    # more proof is not a new decision
    learn("lesson", bell["id"], "--from", "film: Bell")
    assert lesson(bell["id"])["date"] == bell["date"] and "film: Bell" in lesson(bell["id"])["from"]

    # a lesson from a clip has a time too, and no words of the user
    learn("lesson", "Close the filter before the cut", "--from", "Last Light words")
    clip = lesson("Close the filter before the cut")
    assert STAMP.fullmatch(clip["date"]) and "said" not in clip and "ruling" not in clip

    # a verdict on a clip keeps the earlier words
    card = next((box / "library/cards").glob("*.json"))
    name, before = json.loads(card.read_text(encoding="utf-8"))["name"], json.loads(card.read_text(encoding="utf-8")).get("why", "")
    learn("verdict", name, "liked", "strong end")
    learn("verdict", name, "disliked", "too long")
    after = json.loads(card.read_text(encoding="utf-8"))
    assert after["why"] == " / ".join(filter(None, [before, "strong end", "too long"])) and STAMP.fullmatch(after["date"])

    # the readable list shows the day and the words, never the clock
    page = (box / "library/LESSONS.md").read_text(encoding="utf-8")
    assert f'User, {bell["date"][:10]}: "{bell["said"]}"' in page and not STAMP.search(page)

print("OK: words, dates and rulings are kept")
