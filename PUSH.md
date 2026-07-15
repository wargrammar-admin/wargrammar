> ### What this file is
>
> **The instructions for making this record exist.** Roughly twenty minutes of work.
>
> Everything else in this repository is preparation. Until there is a public commit with a
> timestamp on it, this project has published nothing, forecast nothing, and proved
> nothing — it has a very well-built instrument and an audience of one.
>
> **Read step 1 before you do anything else.** It is the only step here that cannot be
> undone, and it has nothing to do with the forecast.

---

# PUSH

**There is no `.git` directory in this folder. That is deliberate.**

Every git commit permanently embeds an author name and email, in a public, hash-chained,
force-push-protected history whose entire value is that it *cannot be quietly edited*.
Commit #1 is the one thing here that genuinely cannot be retrofitted. So you make it, not
me, and you make it after step 1.

---

## 1 · Identity — 20 minutes, do not skip *(Decision B)*

- [ ] GitHub account under a **brand email**, not a personal one.
- [ ] GitHub → Settings → Emails → **"Keep my email address private"** — ON. **Before the first push.**
      Note the `<id>+<user>@users.noreply.github.com` address it gives you.
- [ ] 2FA on. Passkey is fine today; hardware keys this week.
- [ ] Create an **empty public repo** under that account. No README, no licence, no .gitignore.

## 2 · Timestamp

If you are pushing on a date other than **2026-07-14**, the registration timestamp must be
the truth. No backdating — the chain is the proof of when the call was made.

```bash
# only if the date has slipped:
sed -i 's/2026-07-14T18:00:00Z/<the real UTC time now>/g' \
    ledger/questions/WGQ-2026-0001.json ledger/entries.jsonl
python3 tools/ledger_check.py --rechain   # recomputes prev_hash + CHAIN_HEAD
```

Then update the chain head printed in `LEDGER.md` and `README.md` to match.

## 3 · Push

```bash
cd wargrammar

git init -b main
git config user.name  "Wargrammar"
git config user.email "<id>+<user>@users.noreply.github.com"   # the noreply address

# LOOK AT THIS OUTPUT WITH YOUR EYES BEFORE YOU CONTINUE
git config user.name && git config user.email

git add -A
git commit -m "Forecast #1 registered. PRE_LEDGER terminates.

WGQ-2026-0001 — Russia-Ukraine, the fortress belt.
Will ISW assess >=150 km2 seized or infiltrated in any single
calendar month, Aug 2026 - Jan 2027?  p = 0.22

taxonomy: grammar-v3.2.0
spec:     ledger-1.1
mechanisms: C1 (The Modern System), C3 (The Divided Army)
chain head: 8fdab12ccb508c6ee345dccc2e06ede7ac2a1ea8534f64e6dad2726a68c6a8b9

The governance exemption ends here. Every forecast from this
commit forward passes validate.py before it is registered."

git remote add origin git@github.com:<brand-account>/wargrammar.git
git push -u origin main
```

**Then check the author line is what you think it is:**

```bash
git log --format='%an <%ae>'
```

If a personal address appears: **delete the repo and start over.** It is free now and
impossible in an hour.

## 4 · Protect the branch — *without this, every gate in CI is advisory*

GitHub → Settings → Branches → Add rule for `main`:

- [ ] **Require status checks to pass** → select **`gate`** (the workflow in `.github/workflows/ledger.yml`)
- [ ] **Require signed commits**
- [ ] **Block force pushes**
- [ ] **Block deletions**
- [ ] Include administrators *(the whole point is that it binds you)*

Push a deliberately-mutating commit and confirm CI **refuses** it. That test is the `0a-4`
definition of done, and it is the only proof that any of this is real.

---

## Done means

A URL a stranger can open, where:

1. `ledger/questions/WGQ-2026-0001.json` exists, hash-chained, `p = 0.22`.
2. `python validate.py` runs and rejects six of seven test cases.
3. `/VERSION` reads `grammar-v3.2.0` and CI refuses any question that disagrees.
4. A mutating commit is blocked.

**That is the record. It started today.**

---

## Not this week, deliberately

The site (Astro + Vercel), beehiiv, the domain, the LLC, hardware keys, OpenTimestamps
anchoring, the pipeline, video, the B2B briefing.

**A published forecast on an unstyled GitHub page beats a beautiful site with nothing in
it.** The record starts with `git push`, not with a website.
