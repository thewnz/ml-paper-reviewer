#!/usr/bin/env python3
"""Analyse real ICLR peer-review records and summarise what reviewers actually penalise.

Input : reviews.jsonl.gz / papers.jsonl.gz from the LLMscore-ICLR-OpenReview release
        (ICLR 2023-2025, OpenReview-linked, reviews + rationale items + scores).
Output: markdown + json summary of (a) con-category frequency, (b) keyword lift
        between high-score and low-score papers, (c) pros that co-occur with high scores.

Usage:
  python3 analyze_reviews.py --reviews data/ICLR_2025/reviews.jsonl.gz \
      --papers data/ICLR_2025/papers.jsonl.gz --n 100 --seed 0 --out summary
"""
import argparse, gzip, json, random, re, collections, os

# keyword -> canonical concern. Patterns are lowercase regexes.
CON_PATTERNS = {
    "baseline missing or weak": r"baseline|state[- ]of[- ]the[- ]art|sota|对比实验|基线|比较",
    "ablation missing": r"ablation|消融",
    "single dataset / narrow evaluation": r"only (one|a single) dataset|few datasets|more datasets|数据集(少|单一)|仅.*数据集|更全面.*测试集",
    "no error bars / statistical test": r"error bar|variance|standard deviation|significance|confidence interval|置信区间|显著性|方差|标准差|多次(运行|实验)",
    "reproducibility / missing details": r"reproduc|hyper-?parameter|seed|细节|复现|超参|实现细节",
    "compute cost not reported": r"comput(e|ation) cost|training cost|runtime|latency|memory|计算(成本|资源|开销)|时间成本|推理(时间|开销)",
    "novelty limited / incremental": r"incremental|limited novelty|not novel|novelty is|新颖性|创新(性|点)(不足|有限)|增量",
    "related work missing": r"related work|missing reference|citation|参考文献|相关工作",
    "claim not supported by evidence": r"claim|overclaim|not supported|主张|结论.*(证据|支持)|过度",
    "writing / clarity": r"unclear|hard to follow|writing|clarity|notation|写作|清晰|难以理解|表述",
    "fairness of comparison": r"unfair|not fair|comparable|tuning|公平|调参",
    "theoretical gap": r"proof|theorem|guarantee|convergence|理论|证明|定理|收敛",
    "scalability / generalisation": r"scalab|generali[sz]|可扩展|泛化",
    "limitation not discussed": r"limitation|局限|缺点",
    "ethics / societal impact": r"ethic|societal|bias|privacy|伦理|社会影响|偏见|隐私",
}

PRO_PATTERNS = {
    "novel idea / new problem": r"novel|new (idea|problem|perspective)|新颖|创新|新问题|新视角",
    "strong experiments": r"extensive experiment|comprehensive|thorough|实验(充分|全面|详尽)|大量实验",
    "clear writing": r"well[- ]written|clear(ly)? (written|presented)|写作(清晰|清楚)|表述清晰",
    "solid theory": r"theoretical (analysis|guarantee|justification)|rigorous|理论(分析|保证|严谨)",
    "strong baselines / fair comparison": r"strong baseline|fair comparison|对比(充分|公平)|基线(强|充分)",
    "practical value / real-world": r"practical|real[- ]world|application|实用|实际(应用|场景)",
    "open source / reproducible": r"code (is|will be) (released|available)|open[- ]source|开源|代码(公开|开源)",
    "ablation present": r"ablation|消融",
}


def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def hit(text, pattern):
    return re.search(pattern, text, re.I) is not None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reviews", required=True)
    ap.add_argument("--papers", required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="summary")
    args = ap.parse_args()

    papers = {}
    for p in load(args.papers):
        if p.get("avg_actual_score") is not None and (p.get("num_reviews") or 0) >= 3:
            papers[p["paper_id"]] = p
    ids = sorted(papers)
    random.Random(args.seed).shuffle(ids)
    ids = ids[: args.n]
    idset = set(ids)

    reviews = [r for r in load(args.reviews) if r.get("paper_id") in idset]

    con_cat = collections.Counter()
    pro_cat = collections.Counter()
    con_kw = collections.Counter()
    pro_kw = collections.Counter()
    kw_by_band = {"high": collections.Counter(), "low": collections.Counter()}
    n_review_by_band = {"high": 0, "low": 0}
    paper_rows = []

    for r in reviews:
        cons_text = " ".join(i.get("text") or "" for i in (r.get("cons") or []))
        pros_text = " ".join(i.get("text") or "" for i in (r.get("pros") or []))
        for i in r.get("cons") or []:
            if i.get("category"):
                con_cat[i["category"]] += 1
        for i in r.get("pros") or []:
            if i.get("category"):
                pro_cat[i["category"]] += 1
        for name, pat in CON_PATTERNS.items():
            if hit(cons_text, pat):
                con_kw[name] += 1
        for name, pat in PRO_PATTERNS.items():
            if hit(pros_text, pat):
                pro_kw[name] += 1

    # score bands by paper mean score (ICLR 1-10 scale in this release)
    for pid in ids:
        p = papers[pid]
        band = "high" if p["avg_actual_score"] >= 6.0 else ("low" if p["avg_actual_score"] < 5.0 else "mid")
        paper_rows.append({
            "paper_id": pid, "title": p.get("title"), "avg_score": p["avg_actual_score"],
            "num_reviews": p["num_reviews"], "band": band,
        })

    band_of = {row["paper_id"]: row["band"] for row in paper_rows}
    for r in reviews:
        band = band_of.get(r["paper_id"])
        if band not in kw_by_band:
            continue
        n_review_by_band[band] += 1
        cons_text = " ".join(i.get("text") or "" for i in (r.get("cons") or []))
        for name, pat in CON_PATTERNS.items():
            if hit(cons_text, pat):
                kw_by_band[band][name] += 1

    lift = []
    for name in CON_PATTERNS:
        hi = kw_by_band["high"][name] / max(n_review_by_band["high"], 1)
        lo = kw_by_band["low"][name] / max(n_review_by_band["low"], 1)
        lift.append((name, hi, lo, lo - hi))
    lift.sort(key=lambda x: -x[3])

    # review-level association: mean reviewer rating when a concern is raised
    score_by_kw = collections.defaultdict(list)
    all_scores = []
    sub = collections.defaultdict(lambda: collections.defaultdict(list))
    cat_scores = collections.defaultdict(list)
    for r in reviews:
        s = r.get("actual_score")
        if s is None:
            continue
        all_scores.append(s)
        cons_text = " ".join(i.get("text") or "" for i in (r.get("cons") or []))
        for name, pat in CON_PATTERNS.items():
            if hit(cons_text, pat):
                score_by_kw[name].append(s)
        for i in r.get("cons") or []:
            if i.get("category"):
                cat_scores[i["category"]].append(s)
        for field in ("soundness", "presentation", "contribution"):
            v = r.get(field)
            if v:
                m = re.match(r"\s*([1-4])", str(v))
                if m:
                    sub[field][m.group(1)].append(s)

    base = sum(all_scores) / max(len(all_scores), 1)
    kw_effect = sorted(
        ((n, len(v), sum(v) / len(v), sum(v) / len(v) - base) for n, v in score_by_kw.items() if len(v) >= 5),
        key=lambda x: x[3],
    )

    summary = {
        "n_papers": len(ids),
        "n_reviews": len(reviews),
        "bands": {b: sum(1 for r in paper_rows if r["band"] == b) for b in ("high", "mid", "low")},
        "con_categories": con_cat.most_common(),
        "pro_categories": pro_cat.most_common(),
        "con_keywords": con_kw.most_common(),
        "pro_keywords": pro_kw.most_common(),
        "con_keyword_rate_by_band": lift,
        "review_mean_rating": base,
        "n_scored_reviews": len(all_scores),
        "con_keyword_rating_effect": kw_effect,
        "con_category_mean_rating": sorted(
            ((k, len(v), sum(v) / len(v)) for k, v in cat_scores.items() if len(v) >= 5),
            key=lambda x: x[2],
        ),
        "subscore_to_rating": {f: {k: (len(v), round(sum(v) / len(v), 2)) for k, v in sorted(d.items())}
                               for f, d in sub.items()},
        "papers": paper_rows,
    }
    with open(args.out + ".json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    lines = []
    lines.append(f"# ICLR 真实审稿记录分析（{len(ids)} 篇论文 / {len(reviews)} 条审稿意见）\n")
    lines.append(f"分数段分布（按论文平均分）：高分≥6.0 {summary['bands']['high']} 篇，"
                 f"中段 5.0–6.0 {summary['bands']['mid']} 篇，低分<5.0 {summary['bands']['low']} 篇\n")
    lines.append("## 1. 审稿人负面意见的类别分布（数据集自带标签）\n")
    lines.append("| 类别 | 出现次数 |\n|---|---|")
    for k, v in con_cat.most_common():
        lines.append(f"| {k} | {v} |")
    lines.append("\n## 2. 正面意见的类别分布\n")
    lines.append("| 类别 | 出现次数 |\n|---|---|")
    for k, v in pro_cat.most_common():
        lines.append(f"| {k} | {v} |")
    lines.append("\n## 3. 具体问题在审稿意见中的提及率（按关键词匹配）\n")
    lines.append("| 问题 | 提及的审稿意见数 | 占全部审稿意见比例 |\n|---|---|---|")
    for k, v in con_kw.most_common():
        lines.append(f"| {k} | {v} | {v/max(len(reviews),1):.1%} |")
    lines.append("\n## 4. 哪些问题最能区分低分论文（低分段提及率 − 高分段提及率）\n")
    lines.append("| 问题 | 低分段提及率 | 高分段提及率 | 差值 |\n|---|---|---|---|")
    for name, hi, lo, d in lift:
        lines.append(f"| {name} | {lo:.1%} | {hi:.1%} | {d:+.1%} |")
    lines.append("\n## 5. 高分论文被认可的要点（提及次数）\n")
    lines.append("| 优点 | 次数 |\n|---|---|")
    for k, v in pro_kw.most_common():
        lines.append(f"| {k} | {v} |")

    lines.append(f"\n## 6. 提出某类问题后，该条审稿意见的平均评分（全体平均 {base:.2f}，ICLR 1–10）\n")
    lines.append("| 问题 | 样本数 | 平均评分 | 与全体平均的差 |\n|---|---|---|---|")
    for n, cnt, mean, d in kw_effect:
        lines.append(f"| {n} | {cnt} | {mean:.2f} | {d:+.2f} |")

    lines.append("\n## 7. 数据集自带的负面类别对应的平均评分\n")
    lines.append("| 类别 | 样本数 | 平均评分 |\n|---|---|---|")
    for k, cnt, mean in summary["con_category_mean_rating"]:
        lines.append(f"| {k} | {cnt} | {mean:.2f} |")

    lines.append("\n## 8. 审稿人子分数（1–4）对应的平均总评分\n")
    for field, d in summary["subscore_to_rating"].items():
        lines.append(f"\n**{field}**\n")
        lines.append("| 子分数 | 样本数 | 平均总评分 |\n|---|---|---|")
        for k, (cnt, mean) in d.items():
            lines.append(f"| {k} | {cnt} | {mean} |")
    with open(args.out + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))
    print(f"\n[saved] {args.out}.md / {args.out}.json")


if __name__ == "__main__":
    main()
