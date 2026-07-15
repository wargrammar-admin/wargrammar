# Wargrammar — The Ledger

**The war in the news, explained by the pattern of every war like it.**

---

## Never seen this before? Start here.

Almost everything written about a war in progress is unfalsifiable. It sounds
authoritative, it is full of real facts, and six months later nobody can tell whether
it was right — because it never said anything specific enough to be wrong.

This repository is an attempt to do the opposite, in public, permanently.

Wargrammar analyses live wars using a fixed set of **mechanisms** — published findings
from military history and political science about how war actually works. Every piece
of analysis ends in a **forecast**: a specific, dated, numbered prediction with a
pre-registered rule for how the number is allowed to move.

Every forecast is filed **here**, before it resolves, with:

- the exact question, and who or what decides the answer
- the probability
- the mechanisms it rests on
- the base rate it invoked, and how good that base rate is
- the **tripwires** — the specific events that would change the forecaster's mind
- a **pre-committed update rule** — written *before* those events, not after

Nothing here is ever edited. Nothing is ever deleted. When a forecast is wrong, the
wrong forecast stays visible forever, and the miss is published at the same size as
the hit.

The promise is narrow, and it is the only one worth making:

> *Here is every call, when it was made, why, and how the probabilities have actually
> performed. None of it can be quietly tuned afterwards to look better than it was.*

**You do not have to believe that. You can check it.** Everything below is designed so
that a stranger with a laptop can verify the entire claim without asking permission.

---

## Every term in this repository, defined

You need about eight of these. They are the whole vocabulary.

| Term | What it actually means |
|---|---|
| **Mechanism** | A named, published finding about how war works, given a short code (`C1`, `C3`). *"C1, The Modern System"* is Stephen Biddle's finding that **how** a force uses its firepower predicts battlefield outcomes better than **how much** firepower it has. Each mechanism is a real claim that real researchers tested against real historical data. |
| **DV** *(dependent variable)* | **The thing being predicted.** Not "the war" — that's a topic, not a question. Whether a war *starts* is a different prediction from who *wins a battle*, which is different from whether a *ceasefire holds*. There are seventeen of them here and they are not interchangeable. **This single distinction kills more bad analysis than everything else combined.** |
| **Population** | The set of real historical cases a finding was actually drawn from. A finding measured only on wars *between countries* tells you nothing about a *civil* war. The population is the fine print, and almost nobody reads it. |
| **Base rate** | How often the thing being forecast happens **in general**, before you look at the specifics of this case. Forecasting without one is guessing with extra steps. Each is labelled `documented` (a real frequency from a real dataset), `directional` (we know which way it leans, not by how much), or `none` (there isn't one — which is allowed, and is infinitely better than inventing one). |
| **Selection direction** | Most datasets in this field are **selected**: the cases in them are not a random sample of cases that could have existed. Sanctions get imposed when someone thinks they might work. So a finding is often a **FLOOR** (the true value is at least this) or a **CEILING** (at most this). Both are useful. Confusing them is fatal. If it's never been assessed, we say so, in the output. |
| **Tripwire** | A specific, **observable** event that would change the forecaster's mind, written down *before* it happens, naming what would be seen and *where*. A tripwire that names no observation is a mood. |
| **Brier score** | How forecasts are scored. `(your probability − what actually happened)²`, where the outcome is 1 or 0. **Zero is perfect. 0.25 is what you get by always saying 50%.** A forecaster who can't beat 0.25 is adding nothing at all. |
| **Calibration** | The honest way to report a forecasting record: *"of the calls where I said ~70%, this many actually resolved yes."* A **scoreboard** ("14–6!") can be gamed by picking easy questions. **Calibration cannot.** That's why there are no win-loss tallies anywhere in this repository, and never will be. |

Three more you'll see in the files: a **tombstone** is a retired mechanism (it lets you
*read* an old forecast, never *write* a new one); **containment** is when one mechanism
already includes another inside it (cite both and you count the same fact twice);
**void** is a question that became genuinely unanswerable — never deleted, always
counted in a published void rate, because otherwise "void" becomes a way to quietly
retire calls that are going badly.

---

## What is in here

| Path | What it is |
|---|---|
| `ledger/questions/` | The forecasts. One file each. **Immutable once posed.** |
| `ledger/entries.jsonl` | The append-only chain of dated estimates. Where the probability lives. |
| `ledger/CHAIN_HEAD` | The fingerprint of the latest entry. Recompute it yourself. |
| `canonical/mechanisms.json` | The **eligibility grammar** — which mechanism may be cited on which question. |
| `canonical/tombstones.jsonl` | Retired mechanism codes, and what went wrong with each. |
| `VERSION` | Which taxonomy version is in force. **Nothing hard-codes a version string.** |
| `validate.py` | **The registrar.** Five assertions. Run it. |
| `tools/ledger_check.py` | Schema, probability bounds, tripwires, the hash chain. |
| `tools/append_only.py` | The gate that catches a rewritten history. |
| `tools/derive_public_manifest.py` | Exactly what was withheld from the public manifest, and why. |
| `docs/` | The first published piece, and the method itself in plain English. |
| `DECISIONS.md` | Every design decision, and what it cost. |
| `candidate-log.md` | **Everything currently wrong with this project.** Eleven items. Unfixed and unhidden. |

Every one of those files explains itself when you open it. That is deliberate.

---

## What is deliberately **not** in here

The **base-rate library** — the cross-mechanism table of sample sizes, fitted weights
and live discriminator thresholds, all in one place. That table is the instrument, and
it is private.

But the base rate *invoked by any given forecast* **is published on that forecast**,
with its source and its evidence class. Otherwise the calibration claim is unauditable
and the whole promise collapses.

> **Per-forecast disclosure is not wholesale disclosure. Hide the table. Never hide the
> number you actually used.**

Which is why mechanism C3's statistical weight — β = 0.417, from Gibler & Miller
(2022), *International Studies Quarterly* 66(2) — is printed on the forecast that leans
on it. It's in a journal. Anyone can read it. Withholding it wouldn't be security; it
would be theatre.

`tools/derive_public_manifest.py` performs the cut, and stamps the public manifest with
the fingerprint of the private file it came from, so the redaction is *reproducible*
rather than merely asserted.

---

## Audit it yourself

```bash
python validate.py            # the five registration assertions
python tools/ledger_check.py  # schema · probability bounds · tripwires · hash chain
python tools/append_only.py   # nothing rewritten, nothing redefined
```

`validate.py` currently **rejects six of its seven test cases** — including the ledger
specification's own worked example, and four forecast cards this project drafted and
would have published.

That is not a bug report. That is the instrument working, and it is published because
**a validator nobody can run is a claim, not a control.**

### How the chain works — and the thing it does *not* do

Each entry stores a SHA-256 fingerprint of the entry before it. Alter an old entry and
its fingerprint changes, breaking the link, and anyone in the world can detect it. The
fingerprint is computed as:

```python
sha256(json.dumps(entry, sort_keys=True, separators=(",", ":"),
                  ensure_ascii=False).encode("utf-8")).hexdigest()
```

Sort the keys, strip the whitespace, hash it. The first entry's `prev_hash` is
sixty-four zeros, meaning *nothing came before this*.

Now the part most projects never tell you:

> ### **A hash chain does not protect the last entry.**
> Nothing stores *its* fingerprint. The head of any chain is always silently editable —
> and on a one-entry ledger, **every entry is the head.**

We found this by attacking this repository before publishing it. The probability on
forecast #1 was rewritten from 0.22 to 0.05 and the chain verified **clean**. It would
have verified clean forever.

Anyone who tells you a hash chain alone makes a ledger tamper-proof has not tried to
tamper with one. **Four things** protect this record, and no one of them is sufficient:

1. **`ledger/CHAIN_HEAD`** — the head's fingerprint, committed, and re-derived on every run.
2. **`tools/append_only.py`** — diffs the ledger against **git history**, which an attacker
   doesn't control. Catches someone who edits the entry *and* forges the head.
3. **A protected branch** — no force-push, signed commits, these checks **required**.
   *Without this, every gate above is advisory and the author can push straight past all of them.*
4. **Public git history**, plus **OpenTimestamps** anchoring (week two), so even a full
   repository-history rewrite is caught by someone who never trusted us to begin with.

---

## How forecasts are scored

**Time-integrated Brier**, across each question's full chain of entries, weighted by how
long each estimate actually stood.

In English: being right **early** and holding it is rewarded. Sniping a confident number
three days before resolution barely helps you, because that number only stood for three
days. This removes the incentive to hedge at 50% for months and then swoop.

It's published against two anchors, so it means something:

- **Always saying 50%** scores 0.25 on every question. Beat that or you are adding nothing.
- **Always saying the base rate** — the naive benchmark. Beating the coin flip is not
  skill. Beating the base rate is.

And the headline number is always **calibration, never a scoreboard**. No win-loss
tallies. No streaks. No "I called it."

**No calibration curve will be presented as validated below 30 resolved forecasts.**
Below that it's published and labelled *too few to interpret* — because it is.

---

## What's broken right now

See **`candidate-log.md`**. Eleven items, including two that are genuinely dangerous and
one that nearly put an already-resolved forecast on the permanent record as call number
one.

None of them are fixed. All of them are published. A project whose public defect list is
empty is not a project without defects.

---

**Taxonomy:** `grammar-v3.2.0` · **Spec:** `ledger-1.1` · **State:** LIVE · **Anchored forecasts:** 1
