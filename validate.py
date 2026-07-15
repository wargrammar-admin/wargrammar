#!/usr/bin/env python3
"""
===============================================================================
 WARGRAMMAR - THE REGISTRATION VALIDATOR                          (ledger-1.1)
===============================================================================

WHAT THIS FILE IS
-----------------
This is the gatekeeper. Before Wargrammar is allowed to publish a forecast, the
forecast has to get past this script. If it fails any one of five checks, it
cannot be registered. The forecast changes, or it does not get made.

You do not need to know anything about this project to run it:

    $ python validate.py

It prints seven test cases and rejects six of them. That is not a bug. Six of
those seven are real forecasts this project actually drafted, and this script is
the reason they were never published.

WHY IT EXISTS
-------------
Someone reviewing this project made the following criticism, and it was correct:

    "Two analysts using the framework on the same case produce different
     forecasts, and nothing adjudicates between them. It is not a method.
     It is a vocabulary."

That is a fatal criticism of most analytical frameworks. The answer is not a
better vocabulary. It is a REGISTRAR - a dumb, mechanical thing that refuses the
ineligible before anyone gets to argue about the number.

    Two analysts cannot disagree about ELIGIBILITY
    when the registrar refuses the ineligible.

THE VOCABULARY YOU NEED (four terms, that is all)
-------------------------------------------------
MECHANISM     A named, published finding about how war works, given a short code
              (C1, C3, A2). Each is a claim that real researchers tested against
              real data. "C1, The Modern System" is Stephen Biddle's finding that
              how a force USES firepower predicts battlefield outcomes better
              than how much firepower it has.

DV            "Dependent variable." Plain English: THE THING BEING PREDICTED.
              Not "the war" - that is a topic, not a question. Whether a war
              STARTS is a different prediction from who WINS A BATTLE, which is
              different again from whether a CEASEFIRE HOLDS. This taxonomy has
              seventeen of them and they are not interchangeable.

POPULATION    The set of real historical cases a finding was actually drawn from.
              A finding tested only on wars between countries tells you nothing
              about a civil war. The population is the fine print, and almost
              nobody reads it.

CONTAINMENT   When one mechanism already includes another inside it. Cite both
              and you count the same fact twice, and the number comes out roughly
              six times too big.

THE FAILURE THIS PREVENTS
-------------------------
The most common error in public conflict analysis is not bias. It is COMPOSITING:
stacking four true-sounding findings on top of each other to produce one confident
number, without noticing that the four findings are answers to four DIFFERENT
QUESTIONS drawn from four DIFFERENT populations.

It reads beautifully. It means nothing. This script catches it.

WHAT IT DOES *NOT* DO
---------------------
It does not check whether the forecast is any good. It does not check whether the
probability is sensible, whether the question can actually be adjudicated, or
whether the world already answered it last March. Those are judgment calls and no
script makes them. This one checks ELIGIBILITY ONLY: is this mechanism even
ALLOWED to speak to this question?

The remaining checks live in tools/ledger_check.py and in a human checklist.

GOVERNANCE - READ BEFORE YOU EDIT
---------------------------------
The five assertions below are LAW. If a forecast you want to make fails one of
them, you change the FORECAST, not the validator. That is the entire point of
having built it: a gate you move when it stops you is not a gate.

Comments in this file were expanded on 2026-07-14. NO LOGIC WAS CHANGED. Any
future change to the five assertions is a governance event, and it gets recorded
in candidate-log.md rather than quietly committed.
===============================================================================
"""
import json, sys
from pathlib import Path

# --- LOAD THE TWO REFERENCE FILES -------------------------------------------
#
# canonical/mechanisms.json
#     The manifest. Every mechanism that currently EXISTS, and for each one:
#     what it predicts (dv), which historical cases it was drawn from
#     (population_bound), which phase of a war it applies to (forecast_class),
#     and what it contains.
#
#     This is the PUBLIC version. The private version also carries the sample
#     sizes, the fitted weights and the discriminator thresholds - the part that
#     makes the lens actually work. Those are withheld. See
#     tools/derive_public_manifest.py for exactly what was cut and why.
#
#     The five checks below run IDENTICALLY on either version. That is the proof
#     that withholding the private layer costs the auditor nothing.
#
# canonical/tombstones.jsonl
#     The graveyard. Mechanisms that USED to exist and have since been retired,
#     renamed, split or quarantined. One JSON object per line (JSONL = JSON
#     Lines: a text file where every line is its own complete JSON object).
#
#     A tombstone lets you READ an old forecast that cited a dead code. It does
#     NOT let you WRITE a new one. See assertion 1.
#
ROOT = Path(__file__).parent
MAN = json.loads((ROOT / "canonical" / "mechanisms.json").read_text())

TOMB = {}
tp = ROOT / "canonical" / "tombstones.jsonl"
if tp.exists():
    for line in tp.read_text().strip().splitlines():
        if line.strip():
            t = json.loads(line)
            TOMB[t["code"]] = t

MECH = {m["code"]: m for m in MAN["mechanisms"]}   # "C1" -> {the C1 mechanism}
DVS = set(MAN["dv_registry"])                      # the 17 legal things to predict


def validate(q):
    """
    Run the five assertions against one forecast question.

    Takes:   a question object (a dict). See ledger/questions/ for a real one.
    Returns: a list of reasons to REJECT it.
             An EMPTY list means the forecast may be registered.

    Every rejection message is written to be readable by someone who has never
    seen this project, because the rejections get published.
    """
    errs = []
    cited = q.get("mechanisms", [])   # e.g. ["C1", "C3"] - the codes this forecast leans on

    # == 0 . SCHEMA ===========================================================
    # Before anything else: does the forecast even say what it is ABOUT?
    #
    # This sounds trivial. It is the single most-skipped step in the field. A
    # forecast that never declares what it is predicting cannot be checked
    # against anything, because there is nothing to check it against.
    #
    # The four required fields:
    #   dv             - what is being predicted (must be one of the legal 17)
    #   forecast_class - which phase of a war: pre_war | in_war | post_war
    #   population     - which set of historical cases the base rate comes from
    #   mechanisms     - which findings this forecast rests on (at least one)
    #
    for f in ("dv", "forecast_class", "population", "mechanisms"):
        if not q.get(f):
            errs.append(f"SCHEMA: missing required ledger-1.1 field `{f}`")
    if errs:
        return errs   # a shapeless object cannot fail the other four usefully

    if q["dv"] not in DVS:
        errs.append(f"SCHEMA: `dv` = '{q['dv']}' is not in the DV registry")
    if not cited:
        errs.append("SCHEMA: `mechanisms` must contain >= 1 code")

    # == 1 . DANGLING CODE ====================================================
    # Does every cited mechanism CURRENTLY EXIST?
    #
    # Mechanisms get retired. When they do they get a tombstone, so an old
    # forecast that cited them can still be read and scored years later.
    #
    # THE TRAP: a tombstone makes HISTORY resolvable. It does not make a NEW
    # forecast legal. If a mechanism was retired because it turned out to be
    # wrong, you do not get to keep citing it merely because the graveyard
    # remembers its name.
    #
    # Worked example, and it is a real one: the ledger specification's OWN
    # illustrative forecast cites "E1". E1 had been quarantined three versions
    # earlier. The specification could not register the forecast printed inside
    # the specification. That is test T1 below, and catching it is precisely
    # what this assertion is for.
    #
    for c in cited:
        if c not in MECH:
            if c in TOMB:
                t = TOMB[c]
                errs.append(
                    f"DANGLING CODE: `{c}` ({t.get('name')}) is RETIRED "
                    f"[{t.get('status')}, {t.get('retired_in')}]. "
                    f"Successor: {t.get('superseded_by') or 'NONE'}. "
                    f"A tombstone resolves history; it does not authorise a new forecast."
                )
            else:
                errs.append(f"DANGLING CODE: `{c}` exists in no taxonomy version and has no tombstone.")

    # From here on, only consider codes that resolve to a live mechanism.
    live = [MECH[c] for c in cited if c in MECH]

    # == 2 . DENOMINATOR MISMATCH =============================================
    # Does each cited mechanism actually PREDICT THE THING THIS QUESTION ASKS?
    #
    # This is the big one. "Denominator" means: what was the finding measuring?
    # A study of whether bombing campaigns force governments to concede has a
    # denominator of BOMBING CAMPAIGNS. You cannot cite it on a question about
    # whether a peace deal survives. It was never tested against that. It has no
    # opinion about that.
    #
    # Two special cases:
    #   - Tier-2 mechanisms ("T2") are qualitative framing devices. They never
    #     produce a number and may never be cited on any forecast at all.
    #   - Some manifest entries are PARAMETERS, not mechanisms - things like
    #     "who actually makes the decision here?" They shape how you think. They
    #     predict nothing, so their dv is null, so they cannot be cited.
    #   - A few mechanisms carry an explicit `forbidden_dv` list: questions they
    #     are specifically banned from, usually because a plausible-looking
    #     misuse has already been caught once and hard-blocked.
    #
    for m in live:
        if m["tier"] == "T2":
            errs.append(f"DENOMINATOR: `{m['code']}` is T2 — it never emits a number and may not be cited on a forecast.")
            continue
        if m["dv"] is None:
            errs.append(f"DENOMINATOR: `{m['code']}` has no DV (framing/stratifier) and may not be cited on a forecast.")
            continue
        if m["dv"] != q["dv"]:
            errs.append(
                f"DENOMINATOR MISMATCH: `{m['code']}` predicts '{m['dv']}', "
                f"but this question's DV is '{q['dv']}'."
            )
        for bad in m.get("forbidden_dv", []):
            if q["dv"] == bad:
                errs.append(f"DENOMINATOR: `{m['code']}` is EXPLICITLY FORBIDDEN on DV '{bad}'.")

    # == 3 . POPULATION VIOLATION =============================================
    # Was this finding drawn from cases like the one in front of us?
    #
    # Every mechanism declares the population it came from. A few say "any" -
    # they are believed to travel. Most do not.
    #
    # C3 ("The Divided Army": armies that mistreat the ethnic groups they
    # conscript from desert, defect and collapse) was measured on 172 wars
    # BETWEEN STATES. Cite it on a civil war and you are extrapolating past your
    # evidence. This assertion refuses to let you.
    #
    # A4 ("The Closing Window") holds only inside nuclear-proliferation disputes,
    # because that is the only place it was ever measured. Same refusal.
    #
    # This is the difference between STRATIFYING and "controlling for." A
    # population is not a variable you adjust away. It is a wall.
    #
    for m in live:
        pb = m.get("population_bound", [])
        if pb and "any" not in pb and q["population"] not in pb:
            errs.append(
                f"POPULATION VIOLATION: `{m['code']}` is bound to {pb}, "
                f"but this question's population is '{q['population']}'."
            )

    # == 4 . CONTAINMENT STACKING =============================================
    # Are you counting the same fact twice?
    #
    # Some mechanisms are made of other mechanisms. "A3, The Steps to War" is a
    # sequence that already CONTAINS "A1, The Territorial Trap" and "A2, The
    # Rivalry Groove" as steps inside it.
    #
    # Cite all three and you have counted one structural fact three times. In
    # this taxonomy that inflates the resulting probability roughly SIXFOLD.
    #
    # The rule is simple and absolute: take the parent, OR take the components.
    # Never both.
    #
    for m in live:
        for child in m.get("contains", []):
            if child in cited:
                errs.append(
                    f"CONTAINMENT STACKING: `{m['code']}` CONTAINS `{child}`. "
                    f"Scoring both counts one structural fact twice. Take the parent OR the components."
                )

    # == 5 . FORECAST-CLASS COHERENCE =========================================
    # Is this mechanism about the right PHASE of a war?
    #
    # Three phases, and they are separate scoring tracks:
    #   pre_war   - will a war start?
    #   in_war    - a war is running; what happens inside it?
    #   post_war  - it ended; what happens next?
    #
    # A mechanism that predicts whether two countries go to war has nothing to
    # say about who wins a battle inside a war that is already running. It is not
    # merely unhelpful there. It is out of scope, and it will not be scored as if
    # it were in scope.
    #
    # The three tracks are also scored SEPARATELY and never pooled. Blending them
    # into a single calibration curve would inflate apparent skill while proving
    # nothing, because the three tracks have wildly different base rates.
    #
    for m in live:
        fc = m.get("forecast_class", [])
        if fc and q["forecast_class"] not in fc:
            errs.append(
                f"FORECAST CLASS: `{m['code']}` serves {fc}, "
                f"but this question is registered as '{q['forecast_class']}'."
            )

    return errs


# =============================================================================
#  THE TEST CASES
#
#  These are not toy examples. Six of the seven are REAL forecasts this project
#  drafted and would have published. They are kept here, in public, permanently,
#  because a validator nobody can run is a claim rather than a control - and
#  because the failures are more instructive than the pass.
#
#  Run `python validate.py` and read what it says about T1 and T2 in particular.
# =============================================================================
TESTS = [
    # T1 - The ledger specification's OWN worked example, from its own section
    #      1.3. It cites E1, a mechanism already quarantined. The spec could not
    #      register the forecast printed inside the spec. This is the single best
    #      argument for owning a registrar.
    ("T1 · the Ledger spec's OWN worked example (§1.3)", {
        "question_id": "WGQ-2026-0042", "dv": "post_settlement_recurrence",
        "forecast_class": "in_war", "population": "civil_war",
        "mechanisms": ["E2", "E1"], "taxonomy_version": "grammar-v3"}),

    # T2 - A real forecast card, drafted 2026-07-08, on whether a civil-war peace
    #      settlement would collapse. It cites four mechanisms. THREE OF THEM
    #      PREDICT SOMETHING ELSE: one predicts whether air campaigns coerce, one
    #      predicts whether two countries go to war, one predicts whether a state
    #      loses an insurgency. The card was compositing four different
    #      denominators into a single probability. It fails on five counts.
    ("T2 · drafted Ledger Card 4 (2026-07-08)", {
        "question_id": "CARD-4", "dv": "post_settlement_recurrence",
        "forecast_class": "in_war", "population": "civil_war",
        "mechanisms": ["B1", "E2", "A2", "D3"]}),

    # T3 - Citing C3 (measured on 172 wars BETWEEN STATES) on a CIVIL war.
    #      Population violation. Refused.
    ("T3 · C3 applied to a civil war", {
        "question_id": "TEST-3", "dv": "battlefield_outcome",
        "forecast_class": "in_war", "population": "civil_war",
        "mechanisms": ["C3"]}),

    # T4 - Citing F4 (which predicts how LONG a war lasts) on a question about
    #      whether a war STARTS. Explicitly forbidden on that DV, because the
    #      misuse is tempting enough to have needed a hard block.
    ("T4 · F4 cited on an onset question", {
        "question_id": "TEST-4", "dv": "interstate_war_onset",
        "forecast_class": "pre_war", "population": "contiguous_dyad",
        "mechanisms": ["A1", "A2", "F4"]}),

    # T5 - The ~6x inflation, caught at the door. A3 already contains A1 and A2.
    ("T5 · A3 stacked with A1 and A2", {
        "question_id": "TEST-5", "dv": "interstate_war_onset",
        "forecast_class": "pre_war", "population": "contiguous_dyad",
        "mechanisms": ["A1", "A2", "A3"]}),

    # T6 - F5 predicts CIVIL war onset. Bolting it onto an INTERSTATE war onset
    #      question is a denominator swap wearing a plausible face.
    ("T6 · F5 composited with the interstate onset family", {
        "question_id": "TEST-6", "dv": "interstate_war_onset",
        "forecast_class": "pre_war", "population": "contiguous_dyad",
        "mechanisms": ["A2", "F5"]}),

    # T7 - FORECAST #1. The only one that registers.
    #      Both C1 and C3 predict battlefield_outcome. Both are legal in an
    #      in_war question. C3's population bound (interstate + extrastate war)
    #      contains this question's population. Neither contains the other.
    #      Five assertions, five passes. It may be published.
    ("T7 · FORECAST #1 — the C1 drone/artillery call", {
        "question_id": "WGQ-2026-0001", "dv": "battlefield_outcome",
        "forecast_class": "in_war", "population": "interstate_war",
        "mechanisms": ["C1", "C3"]}),
]

if __name__ == "__main__":
    print(f"\ntaxonomy: {MAN['taxonomy_version']}   state: {MAN['state']}   "
          f"mechanisms: {len(MECH)}   tombstones: {len(TOMB)}\n")
    print("=" * 78)
    fails = 0
    for name, q in TESTS:
        errs = validate(q)
        if errs:
            fails += 1
            print(f"\n\033[1m{name}\033[0m\n  \033[91m✗ REJECTED\033[0m")
            for e in errs:
                print(f"      · {e}")
        else:
            print(f"\n\033[1m{name}\033[0m\n  \033[92m✓ REGISTERED\033[0m")
    print("\n" + "=" * 78)
    print(f"{fails} of {len(TESTS)} rejected at registration.\n")
    # Six of seven. If that number ever falls without a matching entry in
    # candidate-log.md explaining why, someone has quietly loosened the gate.
