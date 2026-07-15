#!/usr/bin/env python3
"""
===============================================================================
 WARGRAMMAR - PUBLIC MANIFEST DERIVATION
===============================================================================

WHAT THIS FILE IS
-----------------
This script cuts the PUBLIC version of the mechanism manifest out of the PRIVATE
one. It runs in the private repository; its output is committed to the public one.

    $ python tools/derive_public_manifest.py private/mechanisms.json > canonical/mechanisms.json

THE PROBLEM IT SOLVES
---------------------
Two of this project's own documents flatly contradicted each other:

    The ledger specification, section 1.1:
        `base_rate` and `base_rate_source` are REQUIRED PUBLIC fields.

    The technology stack, section 1.3a:
        "Hold back the base rates and discriminators."

Publish them, or do not publish them. Both documents were locked. Something had
to give.

THE RESOLUTION
--------------
They only contradict if you read "publish the base rate" as "publish the base-rate
LIBRARY." It does not mean that, and the distinction is the whole answer:

  PUBLISHED - the ELIGIBILITY GRAMMAR
      Which mechanism is allowed to be cited on which question. Concretely:
      code, name, tier, dv, forecast_class, population_bound, contains,
      forbidden_dv.

      This has to be public, because it is exactly what the five registration
      assertions need in order to run. A validator a stranger cannot run is a
      claim, not a control. Publishing it also costs nothing: anyone reading the
      published forecasts would infer the mechanisms over time anyway. That is
      by design. Defend the vault, not the storefront.

  WITHHELD - the LIBRARY
      The cross-mechanism table of sample sizes, fitted weights, selection
      directions, verification status and live discriminator thresholds, ALL IN
      ONE PLACE. That table is the instrument. It is what a competitor cannot
      reproduce in thirty days, and it is the actual asset.

  DISCLOSED PER FORECAST - on the card, every time
      The base rate that this specific forecast actually invoked, its evidence
      class, its source, the selection direction of every mechanism cited, and
      any weight the call leaned on.

      Without this the calibration claim is unauditable and the entire promise of
      the project collapses. A reader must be able to check the number against
      the reasoning.

      PER-FORECAST DISCLOSURE IS NOT WHOLESALE DISCLOSURE. This is the hinge of
      the whole design and it is worth reading twice.

THE COROLLARY, STATED BECAUSE IT WILL COME UP
---------------------------------------------
Mechanism C3 carries a weight recovered from a published, peer-reviewed paper -
Gibler & Miller (2022), International Studies Quarterly 66(2). That number is in
a journal. Anyone can read it.

It is PUBLISHED on the forecast that leans on it. Withholding a number that a
library card can retrieve would not be security. It would be theatre, and it would
make the forecast unauditable for no gain.

    HIDE THE TABLE. NEVER HIDE THE NUMBER YOU ACTUALLY USED.

HOW THE TWO FILES ARE KEPT FROM DRIFTING APART
----------------------------------------------
The public manifest carries `source_sha256`: the fingerprint of the private file
it was cut from. Anyone who is later given the private file can verify that the
public one really was derived from it, and that nothing was quietly changed on the
way out. The redaction is reproducible rather than merely asserted.
===============================================================================
"""
import hashlib
import json
import sys

# The eight fields the five registration assertions actually need. Everything
# else in the private manifest stays private.
PUBLIC_FIELDS = ("code", "name", "tier", "dv", "forecast_class",
                 "population_bound", "contains", "forbidden_dv")

# JSON has no comment syntax, so the explanation of the file has to live INSIDE
# the file, as data. Underscore-prefixed keys are ignored by every consumer here
# (they read named fields explicitly, never by enumeration), so this is safe.
README = {
    "_1_what_this_file_is":
        "The manifest of mechanisms. A MECHANISM is a named, published finding "
        "about how war works — a claim real researchers tested against real "
        "historical data. Each one has a short code (C1, C3, A2). This file "
        "records, for each one, WHAT IT PREDICTS and WHERE IT IS ALLOWED TO SPEAK. "
        "It is the reference data for validate.py.",

    "_2_how_to_read_a_mechanism": {
        "code": "The short identifier a forecast cites, e.g. 'C3'.",
        "name": "The human name, e.g. 'The Divided Army'.",
        "tier": "T1 = a real predictive mechanism, may be cited on a forecast. "
                "T2 = a qualitative framing device; it never produces a number "
                "and may NEVER be cited. PARAM = a parameter (e.g. 'who actually "
                "decides here?'); it shapes thinking, predicts nothing, cannot be cited.",
        "dv": "THE DEPENDENT VARIABLE — the thing this mechanism predicts. This "
              "is the most important field in the file. A mechanism may only be "
              "cited on a question whose dv MATCHES. A finding about whether "
              "bombing coerces cannot be cited on a question about whether a "
              "peace deal holds; it was never tested against that. null means "
              "the entry predicts nothing and cannot be cited at all.",
        "forecast_class": "Which phase of a war it speaks to. pre_war (will a war "
                          "start?), in_war (a war is running — what happens inside "
                          "it?), post_war (it ended — what happens next?). These "
                          "are separate scoring tracks and are never pooled.",
        "population_bound": "The set of real historical cases the finding was "
                            "actually drawn from. 'any' means it is believed to "
                            "travel. Anything else is a WALL. C3 was measured on "
                            "172 wars BETWEEN STATES; cite it on a civil war and "
                            "the validator refuses the forecast.",
        "contains": "Other mechanisms this one already includes. Citing a parent "
                    "AND its children counts one structural fact twice and inflates "
                    "the resulting probability roughly sixfold. Take the parent, OR "
                    "the components. Never both.",
        "forbidden_dv": "Questions this mechanism is specifically banned from, "
                        "usually because a plausible-looking misuse was caught once "
                        "and hard-blocked."
    },

    "_3_the_17_dvs":
        "dv_registry below lists every legal thing a forecast may predict. There "
        "are seventeen and they are NOT interchangeable. 'Will a war start' is a "
        "different question from 'who wins this battle' is a different question "
        "from 'will this ceasefire hold'. Almost every bad take you have ever read "
        "skips this distinction.",

    "_4_what_was_removed_and_why":
        "This is the PUBLIC manifest. The private one also carries, for each "
        "mechanism: the sample size (n), the fitted statistical weight, the "
        "verification status, the selection direction, and the live discriminator "
        "thresholds. Those were cut. They are the instrument, and the instrument is "
        "the asset. The base rate and weight a SPECIFIC forecast actually uses are "
        "published on THAT forecast, every time, with the source — otherwise the "
        "calibration claim would be unauditable. Per-forecast disclosure is not "
        "wholesale disclosure.",

    "_5_proof_the_redaction_costs_you_nothing":
        "Run `python validate.py`. It executes all five registration assertions "
        "against THIS redacted file and still rejects six of its seven test cases. "
        "Withholding the private layer did not weaken the adjudicator by one check.",

    "_6_source_sha256":
        "The SHA-256 fingerprint of the private file this was cut from. Anyone later "
        "given that file can verify this one was honestly derived from it.",

    "_7_state":
        "PRE_LEDGER meant: no forecast had ever been registered, so the governance "
        "rules were suspended. LIVE means the first forecast is anchored and the "
        "exemption is permanently over. It reads LIVE."
}


def derive(private_path):
    raw = open(private_path, "rb").read()
    src = json.loads(raw)

    pub = {
        "_README": README,
        "taxonomy_version": src["taxonomy_version"],
        "state": src["state"],
        "anchored_forecasts": src["anchored_forecasts"],
        "manifest_scope": "PUBLIC_ELIGIBILITY_ONLY",
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "dv_registry": src["dv_registry"],
        "mechanisms": [
            {k: m[k] for k in PUBLIC_FIELDS if k in m}
            for m in src["mechanisms"]
        ],
    }
    return pub


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: derive_public_manifest.py <private/mechanisms.json>")
    print(json.dumps(derive(sys.argv[1]), indent=1, ensure_ascii=False))
