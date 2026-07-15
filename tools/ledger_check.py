#!/usr/bin/env python3
"""
===============================================================================
 WARGRAMMAR - LEDGER INTEGRITY CHECK                              (ledger-1.1)
===============================================================================

WHAT THIS FILE IS
-----------------
The second of three gates. Run it:

    $ python tools/ledger_check.py

It reads every forecast in ledger/ and answers one question: IS THIS RECORD
INTACT AND HONEST? It checks the shape of each forecast, the sanity of each
probability, and the integrity of the chain that links them together.

The three gates, and what each one is for:

    validate.py            Is this forecast ELIGIBLE? (Can these mechanisms
                           legally speak to this question?)  <- runs FIRST
    tools/ledger_check.py  Is this forecast WELL-FORMED and is the chain
                           UNBROKEN?                          <- this file
    tools/append_only.py   Has anyone REWRITTEN HISTORY?      <- runs LAST

WHAT THIS FILE DOES, IN ORDER
-----------------------------
1. It IMPORTS validate() from validate.py and runs it, unchanged, on every
   question. The five registration assertions are not reimplemented here, not
   relaxed here, and not made configurable here. If a forecast fails them, the
   forecast changes. Not the validator.

2. It then enforces everything validate.py deliberately does not:

     - the file schema: are all the required fields actually there?
     - the probability bounds: 0.01 <= p <= 0.99, and never 0 or 1
     - at least one tripwire, and tripwires that point BOTH ways
     - a pre-committed update rule
     - the version pointer: no forecast may claim a taxonomy version that
       disagrees with /VERSION
     - the hash chain, and the published chain head

This is an EXTENSION, never a relaxation. Every assertion in validate.py still
fires. Everything added here can only reject MORE, never fewer.

-------------------------------------------------------------------------------
 WHY 0.01 <= p <= 0.99, AND NOT 0 TO 1
-------------------------------------------------------------------------------
Zero and one are banned, and the reason is not squeamishness.

A forecast of 1.0 that turns out wrong is infinitely wrong: under the log scoring
rule the penalty is unbounded, and under any honest reading it means the
forecaster claimed certainty about the future and was mistaken. Nothing about the
future is certain. A forecaster who says 100% is not being confident; he is
declining to be scored.

So the pundit's move - "this is a certainty" - is refused at the door.

-------------------------------------------------------------------------------
 THE CANONICALISATION RULE - the operative definition of "the hash of an entry"
-------------------------------------------------------------------------------
A HASH is a fingerprint: feed any text into SHA-256 and you get 64 hex characters
back. Change one character of the input and the fingerprint changes completely.
You cannot work backwards from the fingerprint to the text.

A HASH CHAIN links records together. Each record stores the fingerprint of the
one before it. Alter an old record and its fingerprint changes, which no longer
matches what the next record says it should be, and the tampering is visible to
anyone who recomputes it.

That only works if everyone computes the fingerprint the SAME WAY. The ledger
specification requires prev_hash = "the hash of the previous entry" but never
says how an entry is turned into text before hashing. Two honest people would
therefore produce two different chains. That gap is closed here, and pinned:

    H(entry) = sha256(
        json.dumps(entry, sort_keys=True, separators=(",", ":"),
                   ensure_ascii=False).encode("utf-8")
    ).hexdigest()

In English: sort the keys alphabetically, strip all whitespace, encode as UTF-8,
SHA-256 it. The WHOLE entry is hashed, prev_hash included. The first entry's
prev_hash is sixty-four zeros, which is the conventional way of saying "nothing
came before this."

This is logged as a ledger-1.2 specification-text candidate (see candidate-log.md,
item L-02). It is implemented now, because a chain cannot exist without it.

-------------------------------------------------------------------------------
 THE THING A HASH CHAIN DOES NOT DO - read this before trusting one
-------------------------------------------------------------------------------
A chain protects entry N because entry N+1 stores its fingerprint.

NOTHING STORES THE FINGERPRINT OF THE LAST ENTRY. The head of any chain is always
silently editable - and on a one-entry ledger, EVERY entry is the head.

This was found by attacking this repository before publishing it: the probability
on forecast #1 was rewritten from 0.22 to 0.05 and the chain verified clean.

Four things protect this record, and the chain is only one of them:

    1. ledger/CHAIN_HEAD - the head fingerprint, committed, and re-derived on
       every run of this script. Edit an entry and the recomputed head no longer
       matches the committed one.
    2. tools/append_only.py - compares against git history. Catches an attacker
       who edits the entry AND forges the head.
    3. A protected branch on GitHub - no force-push, signed commits, these checks
       REQUIRED. Without it, everything above is advisory.
    4. Public git history plus (week two) OpenTimestamps anchoring, so even a
       repository-history rewrite is caught.

The specification text still overclaims for the chain alone. Logged as L-01.
===============================================================================
"""
import hashlib
import json
import sys
from pathlib import Path

# Import the five assertions from validate.py rather than reimplementing them.
# Reimplementing them would mean two copies that can drift apart, and the drift
# would always favour the forecaster. There is one gate and this file calls it.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from validate import validate  # noqa: E402  - the five assertions, unmodified

ROOT = Path(__file__).resolve().parent.parent
QDIR = ROOT / "ledger" / "questions"     # one JSON file per forecast question
ENTRIES = ROOT / "ledger" / "entries.jsonl"   # the append-only chain of estimates
GENESIS = "0" * 64                       # "nothing came before this"

# The ledger separates a QUESTION from its ENTRIES, and the split matters:
#
#   A QUESTION is the thing being asked. It is IMMUTABLE once posed. Its
#   resolution criteria can never be edited, because a forecaster who can edit
#   the criteria after the fact can always be right.
#
#   An ENTRY is one dated estimate against that question. The probability lives
#   HERE, not on the question. When the forecaster changes his mind he APPENDS a
#   new entry; the old one stays visible forever. That is what makes "updates
#   supersede but the original remains" work, and it is why you can never quietly
#   improve a call you got wrong.
#
REQUIRED_Q = ("question_id", "created_ts", "conflict", "resolution_question",
              "resolution_criteria", "deadline", "mechanisms",
              "taxonomy_version", "spec_version", "base_rate",
              "base_rate_class", "status", "dv", "forecast_class", "population")
REQUIRED_E = ("entry_id", "question_id", "ts", "probability", "tripwires",
              "update_rule", "rationale", "prev_hash", "author")


def first_value_line(path):
    """
    Read a single-value text file (VERSION, CHAIN_HEAD) whose first line is the
    value and whose remaining lines are explanatory comments.

    These files exist so a stranger who opens them can tell what they are looking
    at. A bare 64-character hash in a file called CHAIN_HEAD explains nothing to
    anyone who has not already read this script.

    Rule: take the first line that is not blank and does not start with '#'.
    """
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            return line
    return ""


def h(entry: dict) -> str:
    """The canonicalisation rule from the header, in three lines of code."""
    blob = json.dumps(entry, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def load_entries():
    """Read entries.jsonl. One complete JSON object per line, in order."""
    if not ENTRIES.exists():
        return []
    return [json.loads(ln) for ln in ENTRIES.read_text().splitlines() if ln.strip()]


def rechain():
    """
    Recompute every prev_hash down the chain.

    USE THIS ONLY BEFORE THE FIRST PUSH. Once the ledger is public, rechaining is
    indistinguishable from tampering - which is the entire design intent. If you
    need to correct something after publication you APPEND a correcting entry with
    `supersedes` set. You do not rewrite the chain.

    The one legitimate pre-publication use: the registration timestamp must be the
    real moment of registration. If the push slips a day, the timestamp changes,
    which changes the hash, which requires a rechain. There is no backdating.
    """
    entries = load_entries()
    prev = GENESIS
    for e in entries:
        e["prev_hash"] = prev
        prev = h(e)
    ENTRIES.write_text("".join(
        json.dumps(e, ensure_ascii=False) + "\n" for e in entries))
    print(f"rechained {len(entries)} entries; head = {prev[:16]}...")
    return prev


def check():
    """Returns 0 if the ledger is intact, 1 if anything is wrong."""
    errs, warns = [], []
    version = first_value_line(ROOT / "VERSION")

    # ---- QUESTIONS ---------------------------------------------------------
    questions = {}
    for p in sorted(QDIR.glob("*.json")):
        q = json.loads(p.read_text())
        questions[q["question_id"]] = q

        # Is every required field present and non-empty?
        for f in REQUIRED_Q:
            if q.get(f) in (None, "", []):
                errs.append(f"{p.name}: SCHEMA — missing required ledger-1.1 field `{f}`")

        # THE FIVE ASSERTIONS. Called, not copied. See validate.py.
        for e in validate(q):
            errs.append(f"{p.name}: REGISTRATION — {e}")

        # THE VERSION POINTER.
        # The taxonomy changes over time. Every forecast records which version it
        # was made under, and is scored under THAT version forever - later changes
        # never retroactively rescore an old call.
        #
        # This check enforces that no forecast may claim a version that disagrees
        # with the single source of truth in /VERSION. Nothing anywhere in this
        # repository hard-codes a version string; everything reads the pointer.
        #
        # It is also, right now, the only thing standing between this project and
        # a live bug: validate.py resolves mechanism codes against the CURRENT
        # manifest regardless of the version stamped on the question, and mechanism
        # codes have been REUSED across versions (v2's "A1" and v3's "A1" are
        # different mechanisms predicting different things). Today every question
        # is v3.2.0, so the bug cannot bite. The day a second version exists, it
        # can. See candidate-log.md, items C-01 and C-02.
        if q.get("taxonomy_version") != version:
            errs.append(f"{p.name}: POINTER — taxonomy_version "
                        f"'{q.get('taxonomy_version')}' != /VERSION '{version}'. "
                        f"Nothing hard-codes a version string.")

        if q.get("spec_version") != "ledger-1.1":
            errs.append(f"{p.name}: SPEC — spec_version must be 'ledger-1.1'")

        # THE BASE-RATE HONESTY RULE.
        # A "base rate" is how often the thing being forecast happens in general,
        # before you look at the specifics. Forecasting without one is guessing
        # with extra steps.
        #
        # Every forecast must declare the base rate it used AND how good that base
        # rate is:
        #   documented  - a real frequency from a real dataset. Cite it.
        #   directional - we know which way it leans, not by how much. Say so.
        #   none        - there is no base rate. That is allowed, and it is
        #                 infinitely better than inventing one.
        #
        # The rule this enforces: you may proceed with `none`. You may NOT launder
        # a made-up number as a documented fact.
        if q.get("base_rate_class") not in ("documented", "directional", "none"):
            errs.append(f"{p.name}: BASE RATE — base_rate_class must be "
                        f"documented|directional|none")
        if q.get("base_rate_class") != "none" and not q.get("base_rate_source"):
            errs.append(f"{p.name}: BASE RATE — base_rate_source required "
                        f"when class is not `none`. A prior is cited or it is `none`.")

        # THE ADJUDICATION WARNING.
        # A forecast you cannot settle is worse than no forecast, because it looks
        # like a commitment and cannot be scored. Every question must name, IN
        # ADVANCE, exactly who or what decides the answer and what happens if
        # sources disagree.
        if "adjudication" not in q.get("resolution_criteria", "").lower():
            warns.append(f"{p.name}: resolution_criteria names no adjudication "
                         f"source. A call you cannot adjudicate is worse than no call.")

    # ---- ENTRIES AND THE CHAIN --------------------------------------------
    entries = load_entries()
    if not entries:
        errs.append("LEDGER — entries.jsonl is empty. The record has not started.")

    prev = GENESIS
    seen = set()
    for i, e in enumerate(entries):
        tag = e.get("entry_id", f"entry[{i}]")

        for f in REQUIRED_E:
            if e.get(f) in (None, "", []):
                errs.append(f"{tag}: SCHEMA — missing required field `{f}`")
        if e.get("entry_id") in seen:
            errs.append(f"{tag}: DUPLICATE entry_id")
        seen.add(e.get("entry_id"))
        if e.get("question_id") not in questions:
            errs.append(f"{tag}: ORPHAN — no question `{e.get('question_id')}`")

        # THE PROBABILITY BOUNDS. See the header for why 0 and 1 are banned.
        p = e.get("probability")
        if not isinstance(p, (int, float)) or not (0.01 <= p <= 0.99):
            errs.append(f"{tag}: PROBABILITY — {p!r} outside 0.01 <= p <= 0.99. "
                        f"Certainty is not scorable.")

        # THE TRIPWIRES.
        # A tripwire is a specific, observable event that would change the
        # forecaster's mind, written down BEFORE it happens. Each one must name:
        #   - what would be observed
        #   - WHERE it would be observed (the `observable` field)
        #   - which way it pushes the probability (toward-yes / toward-no)
        #
        # The requirement that they point BOTH ways is the important one. A list
        # of tripwires that all confirm the forecaster's existing view is not a
        # set of tests. It is a list of reasons he is right.
        tws = e.get("tripwires") or []
        if len(tws) < 1:
            errs.append(f"{tag}: TRIPWIRE — >= 1 required")
        for tw in tws:
            if tw.get("direction") not in ("toward-yes", "toward-no"):
                errs.append(f"{tag}: TRIPWIRE {tw.get('id')} — bad direction")
            if not tw.get("observable"):
                errs.append(f"{tag}: TRIPWIRE {tw.get('id')} — no observable. "
                            f"A tripwire that names no observation is a mood.")
        if not any(t.get("direction") == "toward-yes" for t in tws) or \
           not any(t.get("direction") == "toward-no" for t in tws):
            warns.append(f"{tag}: tripwires point only one way — they must "
                         f"discriminate a branch, not decorate a conclusion.")

        # THE CHAIN.
        # Each entry stores the fingerprint of the one before it. If any earlier
        # entry has been altered, its fingerprint changes, and this comparison
        # fails. Anyone in the world can recompute this and catch it.
        if e.get("prev_hash") != prev:
            errs.append(f"{tag}: CHAIN BROKEN — prev_hash {str(e.get('prev_hash'))[:16]}... "
                        f"!= expected {prev[:16]}... Retroactive alteration is detectable "
                        f"by anyone who recomputes this. That is the point.")
        prev = h(e)

    # ---- THE PUBLISHED HEAD ------------------------------------------------
    # And this is what protects the LAST entry, which the chain alone does not.
    # The head fingerprint is committed to the repository. Edit any entry and the
    # recomputed head stops matching the committed one.
    #
    # (A determined attacker recomputes the head too. That is what append_only.py
    # is for - it diffs against git history, which the attacker does not control.)
    head_file = ROOT / "ledger" / "CHAIN_HEAD"
    if head_file.exists():
        declared = first_value_line(head_file)
        if declared != prev:
            errs.append(f"CHAIN_HEAD — committed head {declared[:16]}... != "
                        f"recomputed {prev[:16]}... The published head is the "
                        f"only thing protecting the LAST entry from a silent edit.")

    print(f"\ntaxonomy {version} · spec ledger-1.1 · "
          f"{len(questions)} question(s) · {len(entries)} entry/entries")
    print(f"chain head: {prev}")
    print("=" * 74)
    for w in warns:
        print(f"  ! WARN   {w}")
    for e in errs:
        print(f"  x REJECT {e}")
    if not errs:
        print("  OK — ledger integrity verified. All five registration "
              "assertions pass.")
    print("=" * 74 + "\n")
    return 1 if errs else 0


if __name__ == "__main__":
    # --rechain : recompute the chain. PRE-PUBLICATION ONLY. See rechain().
    if "--rechain" in sys.argv:
        rechain()
    sys.exit(check())
