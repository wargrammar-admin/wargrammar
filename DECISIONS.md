> ### What this file is
>
> **The design decisions, and what each one cost.** Not a summary — a record.
>
> A project like this dies one of two ways: it makes bad calls, or it makes no calls and
> deliberates until the moment passes. This project had spent eight days in the second
> failure mode, with four open decisions and a checklist that could not move.
>
> They are closed here. Each was decided rather than deferred, each is reversible, and
> each is now written down — which is the only thing that stops it being re-litigated
> next week. Where a previously-recommended answer turned out to be **wrong**, it is
> struck and the correction is stated, rather than quietly rewritten.
>
> **The one at the bottom is the one that mattered.** A forecast this project was about
> to publish had already been answered by the world four months earlier, and it took a
> search engine four minutes to find out.

---

# Decisions of record — 2026-07-14

*Made in-session, not deferred. Each is reversible; each is now written down, which is
the only thing that stops it being re-litigated for another eight days.*

---

## A · The base-rate contradiction — **RESOLVED, AND IMPLEMENTED IN CODE**

**The conflict.** `ledger-1.0` §1.1 makes `base_rate` and `base_rate_source` required
**public** fields. Tech-stack v4 §1.3a says *hold back the base rates and discriminators.*

**They only contradict if you read "publish the base rate" as "publish the base-rate
library."** It does not mean that.

| | |
|---|---|
| **PUBLISHED** | The **eligibility grammar** — code, name, tier, DV, forecast class, population bound, containment. This is what the five registration assertions need, and they must be runnable by a stranger or the ledger is a claim rather than a control. |
| **WITHHELD** | The **library** — the cross-mechanism table of sample sizes, fitted weights, selection directions, verification status, and live discriminator thresholds, *in one place*. That table is the instrument. |
| **DISCLOSED PER CALL** | On every forecast card: the base rate actually invoked, its class, its source, the selection direction of each cited mechanism, and any weight the call leans on. |

**Enforced by `tools/derive_public_manifest.py`.** The public manifest is *derived* from
the private one and carries the SHA-256 of its source, so the redaction is reproducible
and the two cannot silently drift.

**Proof it costs nothing:** `validate.py` runs **unmodified** against the redacted
manifest and still rejects six of its seven test cases. Confidentiality did not weaken
the adjudicator.

**One corollary, stated because it will come up.** C3's weight — β = 0.417, SE 0.122,
n = 172, from Gibler & Miller (2022), *ISQ* 66(2) — **is published on the forecast that
leans on it.** It is a number anyone can read in a journal. Withholding it would not be
security; it would be theatre, and it would make the calibration claim unauditable.
*Hide the table. Never hide the number you actually used.*

---

## B · Does the entity gate the repo? — **NO. But one thing does, and it takes 20 minutes.**

**The LLC does not gate the first push.** Incorporation is a background track gated on
*taking money*, which is gated on *trust*, which is months away. Do not let paperwork
delay the record by a month.

**But the recommendation as written ("OPSEC is a foreground track, ship anyway") misses
the one item that genuinely cannot be retrofitted, and it is not the LLC.**

> ### Every git commit permanently embeds an author name and email.
> ### In a public, hash-chained, protected-branch history that is *designed* to be un-rewritable.
> ### If commit #1 carries a personal identity, the anonymity is gone — and it is gone **by construction**, in the exact artifact whose whole value is that it cannot be quietly edited.

**Before `git push`, non-negotiable (~20 minutes):**

1. A GitHub account under a **brand email**, not a personal one. Repo owned by it.
2. `git config user.name "Wargrammar"` · `git config user.email "<brand>@users.noreply.github.com"`
3. GitHub → Settings → Emails → **Keep my email address private** — ON, *before the first push*.
4. `git log --format='%an <%ae>'` on every commit. **Verify with your eyes.** If a personal
   address is in there, delete the repo and start again — it is cheap **now** and impossible later.
5. 2FA on the account (passkey is fine today; hardware keys this week).

**Deliberately NOT blocking the push:** the LLC · the domain and WHOIS privacy (no domain
yet) · hardware keys (this week) · beehiiv · the site.

---

## C · The three pending gates — **CLOSED**

### GATE-A · Working-lens split → **RATIFY AS WRITTEN**
Version-stamped *working* prompt runs foreground from piece #1; the full IP apparatus is
a background track. Nothing about this blocks a publish, which is the whole test.

### GATE-C · Grammar version at launch → **`grammar-v3.2.0`**
**The checklist's recommended answer — "launch on v2" — is dead, and it should be struck
rather than argued with.** It was written when v2 was the validated content. Since then
86% of v2's mechanisms have changed and three are quarantined. Launching on v2 today
would mean publishing against a taxonomy the project itself no longer believes.

`/VERSION` reads `grammar-v3.2.0`. **CI refuses any question whose `taxonomy_version`
does not equal the pointer.** Nothing hard-codes a version string anywhere.

### GATE-D · The §0 imagery rule → **RATIFY AS SCHEMA, NOT AS POLICY**
A policy is a thing you remember. A schema is a thing that stops you. This one is
moat-defining and it becomes a constraint the templates cannot express:

- **No synthetic depiction of a real event, person, place, or weapon system. Ever.**
- Allow-list of image sources + a **mandatory provenance field** — an asset with no
  provenance cannot render.
- Thumbnails from the identity system only.
- **The templates contain no image-generation code path.** Not disabled. Absent.

The reason is not aesthetic. One AI-generated image of a real strike, published once by
a project whose entire proposition is *we do not fabricate*, ends the project. **The
identity system carries all the visual load, and it was built to.**

### GATE-E · Orchestration → **Managed Vercel Workflows. Feedbin (~$5) over Miniflux.**
Portable; self-host later if the bill argues for it. Cap retries, add a DLQ — it bills
per event. Pay the $5; self-hosting an RSS reader is not a moat.

**And note: GATE-E blocks nothing this week.** There is no pipeline in week one. It was
sitting on the critical path because it was undecided, not because it was blocking.
That is now three gates that were never blocking and one — GATE-C — whose recommended
answer was wrong. This is what eight days of gates cost.

---

## The decision that was not on the list, and mattered most

**The forecast in the brief could not be registered, and it took a search engine four
minutes to find out.**

The brief proposed framing forecast #1 as: *will RUSI / IISS / CSIS / RAND publish an
attribution of ≥X% of battlefield casualties to UAS rather than tube artillery?*

**IISS published it in March 2026.** *UAVs: ISR, Deterrence and War* — drones up to 80%
of frontline personnel losses. The question resolves **YES at registration**, on the
public record, as call number one, and a defence buyer finds it inside a day.

The replacement — WGQ-2026-0001 — is a live, six-month, publication-adjudicated question
about whether Russia's breach at Kostiantynivka converts into operational tempo. It is
strictly better: it discriminates C1, it cannot be resolved today by anyone, and it is
about the war rather than about the debate.

**Search for the answer before you register the question.** Logged as `L-05`, and it is
now a mandatory gate on the registration checklist.
