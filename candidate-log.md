> ### What this file is
>
> **Everything currently wrong with this project.** Eleven items. Published, unfixed, and
> not hidden.
>
> The governing rule of the session that produced this repository was: *the taxonomy is
> frozen; findings go in the log and the work continues.* This project's failure mode has
> never been sloppiness — it is **rigor as an addiction**: every audit finds something
> real, every finding spawns another audit, and the audit quietly becomes the work while
> nothing reaches a reader.
>
> So the discipline is: **find it, name it, log it, do not fix it, ship.** Fixing waits
> until the record exists.
>
> Two of these are genuinely dangerous (`C-01`, `C-02`: mechanism codes were reused across
> taxonomy versions, and the validator does not check which version a forecast was made
> under). One of them (`L-05`) nearly put an **already-answered forecast** on the permanent
> record as call number one.
>
> **A project whose public defect list is empty is not a project without defects.**

---

# v-next Candidate Log

**Opened 2026-07-14, at the moment of the first `git push`.**

Binding rule of the SHIP session: *the taxonomy is frozen; findings go here and the
session continues.* Eleven things were found. **None were fixed.** They are recorded,
scoped, and dated, and they will be worked in priority order **after** the record exists.

Governance: nothing in this file is applied to `grammar-v3.2.0`. Ledger items become
`ledger-1.2` and rescope **forward only**; nothing already registered is ever rescored.

---

## 🔴 P0 — LATENT, GUARDED, MUST FIX BEFORE THE NEXT TAXONOMY BUMP

### C-01 · The code collision is real, and it is not E3

The SHIP brief flagged `E3` as a live code collision. **`E3` is not in `tombstones.jsonl`
at all.** The actual collision is worse and it is sitting in the two files that ship today:

| Code | `tombstones.jsonl` says | `mechanisms.json` says |
|---|---|---|
| **A1** | *The Closing Window* — retired v3.0.0, superseded by **A4** | *The Territorial Trap* — **live** |
| **A2** | *The Security Spiral* — REOPENED, quarantined Q5 | *The Rivalry Groove* — **live** |

A v2-era document citing **A1** means *The Closing Window*, whose DV is
`preventive_war_onset` and whose population is `nuclear_proliferation_dyad`. Resolved
against today's manifest, that same string silently becomes *The Territorial Trap* —
DV `interstate_war_onset`, population `contiguous_dyad`.

**That is a silent denominator swap, executed by a tool, with no error raised.** It is
precisely the disease the denominator table was written to diagnose, and the archive
will do it automatically to anyone who reads a v2 document with a v3 manifest.

### C-02 · `validate.py` reads `taxonomy_version` and does not use it

Root cause of C-01. The validator resolves every cited code against the **current**
manifest regardless of the `taxonomy_version` stamped on the question. A question
stamped `grammar-v2.0.0` citing `A1` would be validated against v3.2.0's `A1`.

**Why this does not bite today:** the ledger contains zero pre-v3.2.0 questions, and CI
refuses any question whose `taxonomy_version` ≠ `/VERSION`. The pointer check is the
guard. **The guard fails the day a second taxonomy version exists.**

*Fix (not applied): the validator must load the manifest for the question's own
`taxonomy_version`, not the current one. Versioned manifests, resolved per question.*

---

## 🟠 P1 — LEDGER SPEC (`ledger-1.2`, forward-only)

### L-01 · A hash chain does not protect the last entry — and the spec claims it does

`ledger-1.0` §3.2 presents `prev_hash` as the tamper-evidence. It is not, alone.
Nothing stores the hash of the head entry, so the head is always silently mutable —
and on a one-entry ledger, **every entry is the head.**

Found by attacking the artifact before pushing it: the probability was rewritten from
0.22 to 0.05 and the chain verified clean.

*Closed operationally today* by `ledger/CHAIN_HEAD` + `tools/append_only.py` + a
protected branch. **The spec text still overclaims and must be corrected.** Add
OpenTimestamps anchoring (week 2) so even a history rewrite is caught.

### L-02 · The canonicalisation rule for hashing an entry is undefined

`ledger-1.0` says `prev_hash` = "hash of the previous entry" and never says how an
entry is serialised before hashing. Two honest implementers get two different chains.

*Pinned today in `tools/ledger_check.py`* (sorted keys, compact separators, UTF-8, full
object). **The spec must state it**, or the chain is not independently reproducible —
which is the entire point of publishing it.

### L-03 · `selection_direction` is not a first-class field

Rule 5 of *How to Read Any Conflict* requires the FLOOR/CEILING/unassessed direction to
appear **in the output**. `ledger-1.1` has no field for it, so on WGQ-2026-0001 it lives
in free-text `rationale`. Free text is not queryable and will not survive contact with a
dashboard.

*Fix: `mechanisms` becomes an array of objects — `{code, selection_direction, weight_invoked}`.*

### L-04 · No `mechanism_tested` flag — untested resolutions inflate apparent skill

WGQ-2026-0001 resolves **NO** on a ceasefire. That is deliberate and it is the honest
choice (no escape hatch that pays out only when winning). But a NO obtained because the
war stopped is **not evidence the mechanism worked**, and pooled into the calibration
curve it flatters the record.

*Fix: `resolution.mechanism_tested: true|false`. Untested resolutions stay in the
calibration curve (they were real calls) but are excluded from the **resolution /
discrimination** component of the Murphy decomposition, and the count is published.*

### L-05 · Nothing checks whether a question is **already resolved at registration**

The single most dangerous near-miss of this session. The brief's recommended framing for
forecast #1 was *"will RUSI/IISS/CSIS/RAND publish an attribution of ≥X% of casualties to
UAS?"* — and **IISS published exactly that in March 2026** (*UAVs: ISR, Deterrence and
War*, drones up to 80% of frontline personnel losses). The forecast would have resolved
**YES at registration**, in public, on the record, as call number one.

No assertion in `validate.py` can catch this; it needs the world, not the manifest.

*Fix: a mandatory human gate on the registration checklist — **"Search for the answer
before you register the question."** A forecast that a competent analyst could resolve
today with a search engine is not a forecast.*

---

## 🟡 P2 — TAXONOMY (`grammar-v4`, logged not patched)

### T-01 · C1 conflates *targets serviced* with *casualties attributed*

The C1 card's live-dispute note cites drones servicing "~80–85% of frontline targets"
and sets it against Biddle's 80–90%-of-casualties figure. **These are different
quantities.** A target serviced is not a casualty caused; a drone that spots for a gun
has serviced a target and caused nothing.

The published 2026 figures are casualty attributions (IISS: up to 80% of personnel
losses; Russian MoD military-medical journal, n≈6,000 wounded: ~75% drone / ~20%
artillery / ~4% small arms; Rob Lee, front-line commander interviews: 80% modal,
75–95% range). The card should cite those and drop the targets figure, or keep both and
mark the units.

*The Read #1 was written against the casualty figures, not the targets figure.*

### T-02 · Attribution is contested at source and the card does not say so

Rob Lee's own caveat, and it is the right one: artillery and UAS are **complementary** —
artillery strips the tree line, the drone kills the man in the open. Brigade commanders
do not see all casualties. Any attribution near 80% is an estimate built on estimates.

*C1 should carry this as a stated weakness. It currently reads as though the 2026 figure
is clean and Biddle's is not. Neither is clean.*

### T-03 · The tombstone map is incomplete

The brief describes "13 v2 codes mapped." `tombstones.jsonl` contains **five** (A1, A2,
C2, E1, E4) and `ledger-1.1` §4's own test run reports `tombstones: 5`. Either eight
codes are missing or the brief is wrong. **Unresolved. Not touched.**

### T-04 · `C2a` has `weight_class: never_computed_not_weighted` and a `dv` of `operational_reach`

Correct, and it cost something today. The single strongest fact in the case for
WGQ-2026-0001's NO — Ukraine destroying 12,867 Russian fuel vehicles in June 2026 vs
3,395 a year earlier — **could not be cited**, because C2a predicts `operational_reach`
and the question's DV is `battlefield_outcome`. The registrar refused it.

This is the instrument working exactly as designed and it is the best advertisement it
has. It also means **`operational_reach` needs its own question.** → **WGQ-2026-0002.**

---

*Nothing above has been applied. `grammar-v3.2.0` is frozen. `ledger-1.1` is the spec of
record. The next session that opens this file opens it to WORK it, not to add to it.*
