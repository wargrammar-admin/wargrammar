# The Ledger

**Taxonomy `grammar-v3.2.0` · Spec `ledger-1.1` · State: LIVE**
**Anchored forecasts: 1 · Resolved: 0 · Void: 0**

---

## What you are looking at

This is the human-readable version of the forecast record. The machine-readable version
— the one that actually counts — is in `ledger/questions/` and `ledger/entries.jsonl`.
**If this page and those files ever disagree, the files are right and this page is a
bug.**

Everything here was written **before** the outcome was known, and none of it can be
edited afterwards. That is enforced by `tools/append_only.py`, not by good intentions.

**Reading a forecast, if you've never read one:** the *question* is frozen from the
moment it's posed (so the goalposts can't move). The *probability* is allowed to change
— but only by **appending** a new dated estimate, never by overwriting the old one, and
only according to the **update rule written down in advance**. Getting it wrong is
allowed. Quietly getting it right afterwards is not.

**How this will be reported:** as *calibration*, not as a scoreboard. Not "I called it,"
but *"of the calls where I said around 20%, this many actually happened."* A scoreboard
can be gamed by picking easy questions. Calibration cannot. **No calibration curve will
be presented as validated below 30 resolved forecasts.** There is currently one.

---

## Open

### WGQ-2026-0001 — Russia–Ukraine · the fortress belt

> **Will ISW assess that Russian forces seized or infiltrated ≥150 km² of Ukrainian
> territory in any single calendar month between 1 August 2026 and 31 January 2027?**

*In plain English: Russia has just broken into Kostiantynivka after a nine-month battle,
and the obvious inference is that Ukraine's fortified line will now unravel. This
forecast says it won't — that Russian monthly territorial gains do not reach even 150 km²
in any month of the coming half-year, and the map barely moves.*

| Field | Value | What it means |
|---|---|---|
| **Standing estimate** | **0.22** *(entry `#e1`, 2026-07-14)* | A 22% chance. Not a prediction that it *won't* happen — a claim about *how likely* it is. |
| **DV** | `battlefield_outcome` | The thing predicted: who is winning. Not war onset, not ceasefire survival. |
| **Forecast class** | `in_war` | The war is already running. Scored on its own track. |
| **Population** | `interstate_war` | A war between states. Had this been a civil war, C3 would have been refused. |
| **Mechanisms** | **C1** The Modern System · **C3** The Divided Army | The two findings this rests on. Both predict `battlefield_outcome`; both are legal in-war; neither contains the other. |
| **Selection direction** | **unassessed on both** | This number is **neither a declared floor nor a declared ceiling.** You are entitled to know that, so it is stated rather than buried. |
| **Base rate** | ISW's monthly series: **30.42 km²** (Jun 2026) vs **481.25 km²** (Jun 2025). **622.60 km²** across H1-2026 vs **2,189.87 km²** across H1-2025. Threshold last cleared ≈ **Feb 2026**. Rate falling **every month since Nov 2025**. | The reference class. Published, because otherwise the probability is unauditable. |
| **Base-rate class** | `directional` | We know which way it leans. There is no large-N frequency for *"does an eight-month monotonic decline reverse within six months?"* — so it is **not** claimed as documented. |
| **Weight invoked** | C3: **β = 0.417 (SE 0.122), n = 172 interstate wars** — Gibler & Miller (2022), *ISQ* 66(2), sqac011 | Published, because it comes from a journal anyone can read. Note *which* journal article: the one written to **attack** the dataset the mechanism rests on. It survived its own prosecution. That is why it is the one weight this ledger leans on. |
| **Deadline** | 2027-02-07 | Resolves within seven days of the window closing. |
| **The piece** | [The Gate That Opened Onto Nothing](docs/read-001-the-gate-that-opened-onto-nothing.md) | The full argument. |

**Pre-committed update rule** — *written before any of these happened. That is the entire
point of it: the human capacity to explain why the thing that just happened was always
consistent with what you already believed is effectively unlimited, and it works on the
forecaster too.*

| If this happens | The number moves to |
|---|---|
| Russian forces inside **both** Druzhkivka **and** Kramatorsk within any 30-day window | **0.55** |
| Two consecutive months above 100 km² | **0.45** |
| **The falsifier** — Russian monthly casualties fall below 25,000 in a month where they still take ≥75 km² | **0.40** |
| Any two toward-yes tripwires inside one 30-day window | **0.65** |
| Three consecutive months under 50 km² | **0.10** |
| A ceasefire of ≥30 days | **0.05**, pending resolution **NO** |

Where two rules conflict, **the higher resulting probability governs.** The forecaster
does not get to pick the rule that flatters his standing call.

**Why TW-4 is called "the falsifier":** it is the tripwire whose firing would mean this
forecast has the mechanism *backwards*. If Russian casualties collapse while Russian
gains hold, that means Russian **force employment improved** — which is the Modern
System working *for* Russia, and it would mean the argument in the piece is wrong in its
own terms. It is listed first among the things being watched, not last.

**No void on ceasefire.** A ceasefire during the window does **not** void this question.
It resolves it **NO** — which is the answer that flatters the forecaster. *An escape
hatch that only pays out when you're winning is not an escape hatch, it is a bet.* If
the mechanism ends up untested because the war stopped, the resolution note will say so,
at the same size as everything else.

---

## Resolved

*None. The record is one day old.*

## Void

*None.* — `void_rate: 0 / 1`

*A void is a question that became genuinely unanswerable. It is never deleted, and the
rate is always published — because a rising void rate is itself a quality signal, which
is precisely why voiding cannot be used to quietly retire a call that is going badly.*

---

## Verify this yourself

```bash
git clone <this repo> && cd wargrammar
python validate.py            # the five registration assertions
python tools/ledger_check.py  # schema · bounds · tripwires · chain
python tools/append_only.py   # nothing rewritten, nothing redefined
```

**Chain head:** `8fdab12ccb508c6ee345dccc2e06ede7ac2a1ea8534f64e6dad2726a68c6a8b9`

*Recompute it. Do not take our word for it — that is the entire proposition.*
