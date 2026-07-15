#!/usr/bin/env python3
"""
===============================================================================
 WARGRAMMAR - THE APPEND-ONLY GATE
===============================================================================

WHAT THIS FILE IS
-----------------
The third and last gate, and the one that actually does the work.

    $ python tools/append_only.py

It asks one question: HAS ANYONE REWRITTEN HISTORY?

Not "is the record well-formed" (that is ledger_check.py) and not "is this
forecast eligible" (that is validate.py). This one compares the forecast record
as it stands NOW against the version stored in the previous git commit, and
refuses the commit if anything that was already published has changed.

WHAT GIT IS DOING HERE, FOR ANYONE WHO DOES NOT USE IT
------------------------------------------------------
Git is a version-control system. Every time you save ("commit"), it stores a
complete snapshot of every file plus a fingerprint of that snapshot. The
snapshots form a chain going back to the first one. This script asks git for the
PREVIOUS snapshot of the ledger files and compares it, line by line, to what is
sitting on disk now.

An attacker can edit the files. He cannot edit the previous snapshot without
rewriting the entire git history, which a protected branch on GitHub forbids and
which anyone holding a copy of the repository would immediately detect.

THE HOLE THIS CLOSES - stated plainly, because it is instructive
----------------------------------------------------------------
A hash chain proves entry N was not altered, because entry N+1 stores N's
fingerprint. IT PROVES NOTHING ABOUT THE LAST ENTRY, because nothing stores the
last entry's fingerprint.

And on a one-entry ledger, EVERY entry is the last entry.

This was discovered by attacking this repository before publishing it. The
probability on forecast #1 was quietly rewritten from 0.22 to 0.05. The hash
chain verified clean. It would have verified clean forever.

So the chain is not the immutability control. THIS is:

  1. THIS GATE. The committed entries.jsonl must be a strict LINE-PREFIX
     EXTENSION of the previous commit's version - meaning every line that was
     there before must still be there, byte for byte, in the same order, and new
     lines may only be added at the end. If an old line changed, the commit is
     refused.

  2. A PROTECTED BRANCH on GitHub: no force-push, signed commits, and this check
     marked REQUIRED. Without the protected branch, every gate in this repository
     is advisory and a determined author can bypass all of them. This is the
     single most important configuration step in the project.

  3. ledger/CHAIN_HEAD, committed and re-derived on every run of ledger_check.py.

  4. OpenTimestamps anchoring (week two), which timestamps the commit against the
     Bitcoin blockchain, so that even a full repository-history rewrite is caught
     by an external party who never trusted this repository in the first place.

CORRECTIONS ARE NOT EDITS
-------------------------
Getting something wrong is allowed. Hiding it is not.

When a forecast needs correcting, you APPEND A NEW ENTRY with `supersedes` set to
the entry it replaces. The wrong entry stays visible forever. The scoring method
(time-integrated Brier - see README) is specifically designed so that this is the
honest thing to do rather than the costly thing to do: you are rewarded for being
right early and holding it, and a late correction improves your score only in
proportion to the short time it stood.

WHY QUESTIONS ARE IMMUTABLE AND ENTRIES ARE ONLY APPEND-ONLY
------------------------------------------------------------
An ENTRY is an estimate. Estimates should change; that is what learning is.

A QUESTION is the thing being asked. If the question can change, the forecaster
can always be right - he simply edits the resolution criteria until his standing
number looks good. So the question is frozen from the moment it is posed.

Three fields are the exception, and they are the only three: `status`,
`resolution` and `score`. Those are written ONCE, at resolution, by the resolution
entry. Nothing else in a question may ever move.
===============================================================================
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The only three fields on a question that may ever change after it is posed.
# They are filled in at resolution and never again.
MUTABLE_Q = {"status", "resolution", "score"}


def git(*args):
    """Run a git command. Returns its output, or None if the command failed."""
    r = subprocess.run(["git", "-C", str(ROOT), *args],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def previous(path, base):
    """
    Fetch a file's contents as they were at commit `base`.

    `git show <commit>:<path>` prints the version of that file stored in that
    snapshot. This is the thing the attacker cannot forge.
    """
    return git("show", f"{base}:{path}")


def main():
    # `base` is the commit we compare against. Default: HEAD~1, the previous
    # commit. In CI on a pull request it is the branch point instead, so that a
    # long-running branch is compared against where it diverged.
    base = sys.argv[1] if len(sys.argv) > 1 else "HEAD~1"

    if git("rev-parse", base) is None:
        # No previous commit exists. This is the very first commit in the
        # repository, so there is no history to have rewritten.
        #
        # Worth being honest about what this means: THE GENESIS COMMIT IS
        # PROTECTED BY NOTHING EXCEPT THE PUSH ITSELF. Once it is on GitHub, its
        # timestamp and content are witnessed by a third party and by anyone who
        # clones it. Before that, it is just a file on a laptop. This is why the
        # rule is "the record starts with git push" and not "the record starts
        # with a website."
        print(f"  (no commit at {base} — genesis commit, nothing to diff against)")
        return 0

    errs = []

    # ---- 1. ENTRIES MUST BE APPEND-ONLY ------------------------------------
    #
    # Read the previous version of entries.jsonl out of git, and check that every
    # line that existed then still exists now, unchanged, in the same position.
    # New lines at the end are fine - that is what "append" means. Anything else
    # is a rewrite of the published record.
    #
    old = previous("ledger/entries.jsonl", base)
    if old is not None:
        old_lines = [l for l in old.splitlines() if l.strip()]
        new_lines = [l for l in (ROOT / "ledger" / "entries.jsonl")
                     .read_text().splitlines() if l.strip()]

        if len(new_lines) < len(old_lines):
            errs.append(f"ENTRIES DELETED — {len(old_lines)} -> {len(new_lines)}. "
                        f"Nothing is ever deleted. Void it; don't erase it.")

        for i, ol in enumerate(old_lines):
            if i >= len(new_lines):
                break
            if new_lines[i] != ol:
                e = json.loads(ol)
                errs.append(
                    f"ENTRY MUTATED — {e.get('entry_id')} was rewritten. "
                    f"The erroneous entry stays visible forever; a correction "
                    f"is a NEW entry with `supersedes` set. This commit is refused.")

    # ---- 2. QUESTIONS ARE IMMUTABLE ONCE POSED -----------------------------
    #
    # This is the one that stops the oldest trick in forecasting: quietly moving
    # the goalposts. If the threshold in a question can drift from 150 km2 to 80
    # km2 six months in, the forecaster is not forecasting. He is narrating.
    #
    # Everything is compared except status/resolution/score, which are the three
    # fields a resolution is allowed to fill in.
    #
    for p in sorted((ROOT / "ledger" / "questions").glob("*.json")):
        rel = f"ledger/questions/{p.name}"
        old = previous(rel, base)
        if old is None:
            continue  # brand-new question. Nothing to compare it against. Fine.

        o, n = json.loads(old), json.loads(p.read_text())
        for k in set(o) | set(n):
            if k in MUTABLE_Q:
                continue
            if o.get(k) != n.get(k):
                errs.append(f"QUESTION MUTATED — {p.name} field `{k}` changed. "
                            f"A question is immutable once posed. Resolution "
                            f"criteria cannot drift toward the answer.")

    for e in errs:
        print(f"  x REFUSED  {e}")
    if not errs:
        print("  OK — append-only. No entry rewritten, no question redefined.")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
