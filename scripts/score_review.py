#!/usr/bin/env python3
"""Turn dimension ratings into a venue score and recommendation.

The mapping is a transparent heuristic, not an official formula: no venue publishes
how sub-scores combine into the overall recommendation. Use it to keep the numeric
score consistent with the written review, and always justify the result in text.

Usage:
  python3 score_review.py --venue iclr2026 \
      --soundness 3 --presentation 3 --contribution 2 --confidence 4 \
      --blockers "missing key ablation" "claims exceed evidence"

  python3 score_review.py --venue neurips2025 --soundness 2 --presentation 3 \
      --contribution 2 --confidence 3 --json
"""
import argparse, json, sys

# dimension -> weight. Contribution and soundness dominate; presentation is weaker.
# Grounded in the ICLR 2024 statistics in references/evidence-iclr2024.md, where the
# contribution sub-score showed the steepest relation to the overall rating.
WEIGHTS = {"soundness": 0.40, "contribution": 0.40, "presentation": 0.20}

VENUES = {
    # name: (scale, [(threshold, label)], note)
    "iclr2026": ("iclr", [(10.0, "10 strong accept"), (8.0, "8 accept"), (6.0, "6 weak accept"),
                          (4.0, "4 borderline reject"), (2.0, "2 reject"),
                          (0.0, "0 strong reject")],
                 "ICLR 2026 uses 0/2/4/6/8/10."),
    "neurips2025": ("neurips", [(6.0, "6 strong accept"), (5.0, "5 accept"),
                                (4.0, "4 borderline accept"),
                                (3.0, "3 borderline reject"), (2.0, "2 reject"),
                                (1.0, "1 strong reject")],
                    "NeurIPS 2025+ uses 1-6; 4 and 3 are for sparing use."),
    "icml2026": ("icml", [(6.0, "6 strong accept"), (5.0, "5 accept"), (4.0, "4 weak accept"),
                          (3.0, "3 weak reject"), (2.0, "2 reject"),
                          (1.0, "1 strong reject")],
                 "ICML 2026 uses 1-6; 4 and 3 are for sparing use."),
    "arr": ("arr", [(5.0, "5.0 consider for award"), (4.5, "4.5 borderline award"),
                    (4.0, "4.0 conference"), (3.5, "3.5 borderline conference"),
                    (3.0, "3.0 findings"), (2.5, "2.5 borderline findings"),
                    (2.0, "2.0 resubmit next cycle"),
                    (1.5, "1.5 resubmit after next cycle"), (1.0, "1.0 do not resubmit")],
            "ACL ARR overall assessment 1-5 in half points."),
    "cvpr": ("cvpr", [(5.0, "Strong Accept"), (4.0, "Weak Accept"), (3.0, "Borderline"),
                      (2.0, "Weak Reject"), (1.0, "Reject")],
             "CVPR preliminary recommendation: 5 Strong Accept ... 1 Reject."),
    "ieee": ("ieee", None, "IEEE journals: Accept / Revise (Major, Minor) / Reject."),
}

BLOCKER_CAP = {
    # a hard flaw caps the recommendation regardless of the weighted score
    "iclr": 4.0, "neurips": 3.0, "icml": 3.0, "arr": 3.0, "cvpr": 2.0,
}


def weighted(soundness, contribution, presentation):
    return (WEIGHTS["soundness"] * soundness
            + WEIGHTS["contribution"] * contribution
            + WEIGHTS["presentation"] * presentation)


def to_scale(venue_scale, w):
    """Map the 1-4 weighted quality onto each venue's scale."""
    if venue_scale == "iclr":       # 1-4 -> 0-10
        return (w - 1) / 3 * 10
    if venue_scale in ("neurips", "icml"):   # 1-4 -> 1-6
        return 1 + (w - 1) / 3 * 5
    if venue_scale == "arr":        # 1-4 -> 1-5
        return 1 + (w - 1) / 3 * 4
    if venue_scale == "cvpr":       # 1-4 -> 1-5
        return 1 + (w - 1) / 3 * 4
    return w


def pick(scale, value):
    for thr, label in VENUES_SCALE[scale]:
        if value >= thr:
            return label
    return VENUES_SCALE[scale][-1][1]


VENUES_SCALE = {v[0]: v[1] for v in VENUES.values() if v[1]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--venue", default="iclr2026", choices=sorted(VENUES))
    ap.add_argument("--soundness", type=float, required=True, help="1-4")
    ap.add_argument("--contribution", type=float, required=True, help="1-4")
    ap.add_argument("--presentation", type=float, required=True, help="1-4")
    ap.add_argument("--confidence", type=int, default=4, help="1-5")
    ap.add_argument("--blockers", nargs="*", default=[],
                    help="hard flaws that cap the recommendation")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    for name in ("soundness", "contribution", "presentation"):
        v = getattr(args, name)
        if not 1 <= v <= 4:
            sys.exit(f"{name} must be between 1 and 4")
    if not 1 <= args.confidence <= 5:
        sys.exit("confidence must be between 1 and 5")

    scale, _, note = VENUES[args.venue]
    w = weighted(args.soundness, args.contribution, args.presentation)
    raw = to_scale(scale, w)
    capped = False
    if args.blockers and scale in BLOCKER_CAP:
        cap = BLOCKER_CAP[scale]
        if raw > cap:
            raw, capped = cap, True

    if scale == "ieee":
        if args.blockers or w < 2.2:
            rec = "Reject"
        elif w < 3.0:
            rec = "Revise (Major)"
        elif w < 3.6:
            rec = "Revise (Minor)"
        else:
            rec = "Accept"
        score_str = f"weighted quality {w:.2f}/4 -> {rec}"
    else:
        rec = pick(scale, raw)
        score_str = f"{raw:.2f} -> {rec}"

    out = {
        "venue": args.venue,
        "weighted_quality_1to4": round(w, 2),
        "score": round(raw, 2) if scale != "ieee" else None,
        "recommendation": rec,
        "capped_by_blockers": capped,
        "blockers": args.blockers,
        "confidence": args.confidence,
        "note": note,
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    print(f"venue            : {args.venue} ({note})")
    print(f"weighted quality : {w:.2f}/4  (soundness {args.soundness}, "
          f"contribution {args.contribution}, presentation {args.presentation})")
    print(f"score            : {score_str}")
    if capped:
        print(f"capped by blockers: {', '.join(args.blockers)}")
    print(f"confidence       : {args.confidence}/5")


if __name__ == "__main__":
    main()
