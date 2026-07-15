> ### What this is
>
> **The method, in plain English.** Seven rules, and they are the same seven rules the
> registration validator in this repository enforces on its own author — see `validate.py`,
> which you can run.
>
> It is not a manifesto and it is not about any particular war. It is a checklist you can
> point at *anyone* who is telling you what is about to happen in a conflict, including
> the person who wrote it.
>
> **The test of a method is whether it has ever told you *no*.** Rule 2 forbade this
> project from citing the single strongest fact it had on its own first forecast. That
> fact stayed out. You can see the hole it left, in the rationale, marked as reasoning
> that does not score.

---

# How to Read Any Conflict

### Seven rules. They are the ones the registrar enforces on me.

*Wargrammar · a working method, not a manifesto*

---

Most conflict analysis fails in a way that has nothing to do with the analyst's
knowledge of the conflict. It fails at the arithmetic.

The single most common error in public commentary about war is not partisanship. It is
**compositing** — stacking several true-sounding findings on top of each other to
produce a number, without noticing that the findings are answers to *different
questions*. Four mechanisms, four different denominators, one confident probability.
It reads beautifully. It means nothing.

I know it means nothing because I built a machine to catch it, pointed it at my own
work, and it rejected **six of seven** test cases — including the worked example in my
own specification, and four of my own drafted forecasts.

Here is the machine, in English. It is seven rules. Use it on anyone, including me.

---

## 1 · Declare the dependent variable. First. Out loud.

**What, exactly, are you forecasting?**

Not "what will happen in Ukraine." That is a topic, not a question. *Whether a war
starts* is a different question from *who wins a battle*, which is different from
*whether a ceasefire survives*, which is different from *how long a war lasts*. There
are seventeen of these in my own taxonomy and they are not interchangeable.

Almost every bad take you have ever read skips this step. Once you start asking for it,
you will not be able to stop noticing it is missing.

## 2 · Select the family. Only mechanisms that predict *that* are eligible.

A finding about whether air campaigns coerce cannot be cited on a question about
whether a peace settlement holds. It does not predict that. It has never been tested
against that. Its sample was drawn from somewhere else entirely.

This sounds obvious. It is the single most-violated rule in the field, and it is
violated most often by people who know the most, because knowing more findings means
having more findings to reach for.

**Every mechanism you cite must predict the outcome variable you declared in rule 1.
No exceptions, no "well, it's related."**

## 3 · Never stack a containment family.

If one of your mechanisms *contains* another, citing both counts one structural fact
twice, and the error compounds — in my own taxonomy, one such stack inflates the number
about sixfold.

The Steps to War contains the Territorial Trap and the Rivalry Groove. If you cite the
parent, you may not also cite the children. **Take the parent, or take the components.
Never both.**

## 4 · Stratify. Do not "control for."

Contiguity is not a term in your equation. It **splits your population**.

Findings that hold for neighbours do not hold for distant states; findings that hold in
interstate wars do not hold in civil wars; a mechanism validated on nuclear-proliferation
dyads tells you nothing about a border skirmish between two conventional powers.

Ask of every finding: **what population was this drawn from, and is the case in front of
me actually in it?** If it isn't, you do not have a weaker version of the finding. You
have no finding.

## 5 · Apply the selection direction — and say which, in the output.

This is the one that separates professionals from enthusiasts.

Almost every dataset in conflict studies is **selected**. The cases that got into it are
not a random sample of the cases that could have existed. Sanctions get imposed when
someone thinks they might work. Coercion gets attempted where it looks plausible. So:

- If a finding's selection bias runs one way, your number is a **FLOOR** — the true
  value is at least this, possibly higher.
- If it runs the other, your number is a **CEILING** — at most this, possibly much less.

**Both are useful. Confusing them is fatal.** And if the direction has never been
assessed, you say *that*, in the output, where the reader can see it — as I did on the
forecast this method was written to support.

## 6 · Pre-commit the update rule. Before the trigger.

Write down, in advance and in public: *if X happens, I move to p = 0.55; if Y happens,
I move to 0.10.*

You must do this **before** X or Y happens, because the human capacity to explain why
the thing that just happened was always consistent with what you already believed is
effectively unlimited. Committing the rule before the trigger is the only known defence,
and it works on you too.

A tripwire that names no observation is not a tripwire. It is a mood.

## 7 · Score it. Then publish the errata.

A forecast that is never scored is entertainment. A forecast that is scored privately
is entertainment with extra steps.

Publish the calls, publish the resolutions, publish the misses at the same size as the
hits, and report **calibration** rather than a win-loss record — *"of the calls where I
said seventy per cent, this many resolved yes"* — because a scoreboard can be gamed by
picking easy questions and calibration cannot.

---

## The rule behind the seven rules

> **Two analysts using the same framework on the same case will produce different
> forecasts, and nothing adjudicates between them.**

That was the criticism that produced this list. It is a fair criticism of every
analytical framework I have ever seen, including, at one point, mine.

The answer is not a better vocabulary. It is a **registrar** — something that refuses
the ineligible before anyone gets to argue about the number. Two analysts cannot
disagree about eligibility when the eligible set is fixed in advance and checked by a
machine.

That is all these seven rules are. And the reason I trust them is that they cost me
something: rule 2 forbade me from citing the single strongest fact I had on my own
first forecast, because it predicted a different outcome variable. It stayed out. It is
sitting in the rationale, marked as reasoning that does not score.

**A method that has never told you *no* is not a method.**

---

# APPENDIX — The Denominator Table

*Why rule 4 is not optional. Every one of these is a real, published, respectable
finding, and not one of them survives being applied to the wrong population.*

| The finding | The population it was actually drawn from | Where it silently fails |
|---|---|---|
| **The Territorial Trap** — territorial disputes drive war | Contiguous dyads with unresolved territorial claims, 1945–87 | Non-contiguous dyads. Post-Cold-War cases. Contiguity is a **stratifier**, not a control. |
| **The Rivalry Groove** — rivals fight rivals | 1,166 rivalries since 1816; 63 enduring | Says nothing about *when*. A groove is not a clock. |
| **Denial beats punishment** — air coercion works by denial | All air-power coercion, 1917–1999 · **n = 53** | Selection: **FLOOR**. Coercion is attempted where it looks plausible. |
| **The Economic Weapon** — sanctions rarely coerce | Imposed-sanctions cases; ~115, of which **5** survive recoding | Selection: **FLOOR**. Sanctions are imposed where someone thought they'd work. |
| **The Nuclear Asymmetry** — nuclear threats rarely compel | 40 cases + large-N | Five null results **unread at source** in the version I first held. Disclosed. |
| **The Fait Accompli** — grab a slice, avoid a war | Modern Conquest Dataset: **limited grabs only** — excludes brute conquest, excludes decolonisation | Selection: **CEILING**. It does not describe 2022. |
| **The Modern System** — employment beats materiel | Formal model + statistical tests + **three cases** | Small case base. Directional, never fitted. Say so. |
| **The Divided Army** — inequality breaks armies | 172 interstate wars · **β = 0.417 (SE 0.122)** | **Interstate and extrastate wars only.** Cite it on a civil war and my own validator refuses the forecast. |
| **Control, not killing** — mechanisation loses insurgencies | 286 insurgencies, 1800–2005 | Selection: **CEILING**. And it assumes a political insurgency — it strains badly on a criminal proto-state. |
| **The Adoption Gate** — the recently defeated adopt fastest | Seven cases | **n = 7.** It is a hypothesis wearing a finding's clothes, and it is labelled that way. |

**Ten findings. Ten different denominators. Not one of them is about "war."**

That is why rule 1 exists.

---

*Wargrammar applies this method to live conflicts and registers a scored, public
forecast with every piece. The record — including the misses — is at
[the Ledger](../ledger/).*
