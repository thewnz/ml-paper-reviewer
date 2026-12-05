# 各场次审稿标准与评分尺度

评分尺度每年会改，用之前先确认场次年份。同一数字在不同会议含义不同。

## 通用四问（ICLR 官方口径）

ICLR 审稿指南把判断压成四个问题：

1. 论文解决的具体问题或任务是什么？
2. 方法动机是否成立，是否在文献中定位清楚？
3. 论文是否支撑了自己的主张（结果是否正确、是否科学严谨）？
4. 这项工作是否有意义，是否给社区带来新知识与足够价值？

ICLR 明确说明：价值不等于刷到 SOTA。

## ICLR

- 总分 0/2/4/6/8/10 六档：10 strong accept、8 accept、6 weak accept、4 borderline reject、2 reject、0 strong reject。
- 审稿表单要素：贡献总结、优缺点、初步建议及一两条关键理由、支撑论证、给作者的问题、改进建议、Code of Ethics 报告。
- 2026 起要求每篇投稿指定一名作者担任审稿人，被认定不负责的审稿人会导致其投稿被 desk reject。
- LLM 政策：使用 LLM 必须披露，作者对输出负全责；出现虚假主张、编造引用属于伦理违规，会被 desk reject。审稿人用 LLM 写审稿意见同样追责。

## NeurIPS（2025 起）

- 总分 1–6：6 strong accept、5 accept、4 borderline accept、3 borderline reject、2 reject、1 strong reject。4 和 3 要求慎用。
- 子分数各 1–4：Quality、Clarity、Significance、Originality。
- Confidence 1–5：5 为绝对确信且核对过细节，1 为educated guess。
- 2025 之前是 1–10 分制，老资料里的 6/7/8 与现制不可换算。
- 论文须附 NeurIPS checklist（主张与范围是否一致、局限性、负面社会影响、理论假设与完整证明、复现所需代码数据与训练细节、误差棒、算力与资源、数据与许可、众包与受试者伦理）。

## ICML

- 2026 主赛道总分 1–6：6 strong accept、5 accept、4 weak accept、3 weak reject、2 reject、1 strong reject；4 和 3 慎用。
- 子分数各 1–4：Soundness、Presentation、Significance、Originality；选 fair 或 poor 必须在优缺点里写明理由。
- Confidence 1–5。2026 新增 Final Justification，说明 rebuttal 是否改变了评价。
- 2025 是 1–5 分制且无子分数与 confidence；2024 是 1–10 分制。读旧审稿意见时不要混用。

## ACL Rolling Review（ACL / EMNLP / NAACL / EACL）

- Overall Assessment 1–5（步长 0.5）：5 考虑评奖、4.5 边缘评奖、4 主会、3.5 边缘主会、3 Findings、2.5 边缘 Findings、2 下一轮重投、1.5 再下一轮、1 不要重投。
- Soundness 1–5：客观项，必须在正文里给理由。Excitement 1–5：主观项，指南明确它是个人偏好。
- Reproducibility 1–5；Datasets、Software 各 1–5。
- Findings 的主要标准是 soundness 与 reproducibility。
- 审稿表单要求：Paper Summary、Strengths、编号的 Weaknesses（每条要具体到 AC 不读原文也能懂）、Comments/Suggestions（额外实验放这里，不放 Weaknesses）。
- 明确禁止的懒惰理由（写成 weakness 会被要求重写）：不点名文献就说“不新颖”、把“不是 SOTA”当拒稿理由、“方法太简单”、只在非英语上测试（除非主张是通用结论）、“我会怎么做这篇论文”、把作者已承认的局限性再列一遍。
- 缺 Limitations 章节可被 desk reject。

## CVPR

- Preliminary Recommendation 五档：Strong Accept、Weak Accept、Borderline、Weak Reject、Reject。
- 表单：Summary、Strengths、Weaknesses、建议与 rebuttal 指引、Confidence 1–5、Dataset Attribution、Ethics Flag。
- 明确不得仅因以下理由拒稿：未达 SOTA、未与仅 arXiv 的工作比较、易修的小错、缺局限性或社会影响章节、公立数据集未讨论 IRB。使用被撤回的数据集要标记，但不直接拒。
- 只能要求 rebuttal 期内可完成的澄清或小实验，不得要求大修级实验；必须回应 rebuttal 并重申或更新评分。
- 写法要求：称“the paper”，不称“you / the authors”；禁止贬低与讽刺；短而笼统的审稿意见按不负责处理。
- 2027 起要求 LLM Usage Statement，缺失即 desk reject；禁止针对审稿人或自动工具的隐藏指令。
- 审稿人只能用 OpenReview 内置 LLM 助手辅助理解，不得用它写审稿或给分。

## IEEE 期刊（TPAMI 等）

- 编辑与审稿人看七点：Scope、Novelty、Validity、Data、Clarity、Compliance、Advancement。
- 决定三档：Accept、Revise（Major/Minor）、Reject。
- 逐节核查：摘要是否自洽且不超过 250 词；引言是否给出研究问题与重要性；方法是否可复现；结果分析与图表是否清楚；讨论是否回答研究问题；结论不得引入新主张；参考文献是否相关、够新、不过度自引。
- TPAMI 额外看重：必须是方法学贡献而非纯应用；与近 1–2 年 SOTA 充分比较；覆盖领域标准基准；可复现（代码与模型）。
- 会议扩展版需约 30% 实质新增内容（新增方法组件、理论结果、更广基准或更深消融），加图注和加相关工作不算。
- 审稿人不得用 AI 生成审稿意见；不得要求无关或过量引用。

## TMLR（多个 ICML workshop 采用其口径）

- 两条核心标准：一是主张是否有准确、有说服力、清楚的证据支撑（最重要）；二是是否至少有一部分读者会对结论感兴趣。
- 明确不使用 significant、impactful、novel 作为接收标准，而用 interest。
- 不接收的典型：主张宏大但无证据、写作不清、对已有工作错误声称新颖、只是重复已有人复现过的想法。

## 通用伦理与合规

- 双重匿名：身份信息、致谢、暴露机构的链接都要处理。
- 重复投稿与抄袭：直接 desk reject。
- 数据许可、隐私、偏见、人类受试者伦理要交代。
- 报告负面结果与失败案例会加分，不扣分。
