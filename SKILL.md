---
name: ml-paper-reviewer
description: 以顶会顶刊审稿人的标准审阅机器学习/深度学习论文（ICLR、NeurIPS、ICML、ACL/ARR、CVPR、IEEE TPAMI 等），输出结构化审稿报告、分数与修改清单。触发场景：用户要求“审稿/评审/帮我看看这篇论文能不能中/模拟审稿/review my paper/审稿意见/rebuttal 准备/投稿前自检”，或提供论文 PDF、arXiv/OpenReview 链接、论文草稿并希望得到评审意见、拒稿风险评估、实验完备性检查。也用于按 ICLR 真实审稿数据统计出的高频问题做投稿前自查。
---

# ML 论文审稿

按“读懂 → 对照标准 → 逐项查证 → 出报告”的顺序做。判断必须落到论文的具体位置（章节、公式、图、表），不能写笼统评价。

## 工作流

1. **确认输入与目标场次**。拿到论文全文（PDF/文本/链接）并确认目标会议或期刊。场次不同时评分尺度和硬性要求不同，见 `references/venue-standards.md`。用户没指定时，按 ICLR 标准评，并在报告里写明这一假设。
2. **抽取主张清单**。逐条列出论文自己声明的贡献与结论（摘要、引言贡献列表、结论），每条记下它依赖的证据位置。后面所有判断都对着这张清单核。
3. **逐维度核查**。用 `references/review-rubric.md` 的八个维度逐项检查，每项给出“通过/存疑/不通过 + 论文中的具体位置 + 缺什么”。
4. **做实验完备性检查**。这是 ML 论文被拒最集中的地方，按 `references/review-rubric.md` 的“实验完备性清单”逐项打勾，缺项直接进 major concern。
5. **对照真实审稿数据排序严重度**。`references/evidence-iclr2024.md` 给出各类问题在真实 ICLR 审稿中的出现频率和对评分的影响，用它决定哪些问题算 major、哪些只算 minor。
6. **给分并写报告**。用 `scripts/score_review.py` 把维度评分换算成目标场次的分数与建议档位，再按 `references/report-template.md` 输出。分数必须由文字论证支撑，二者不一致时改文字或改分数。
7. **可选：量化复核**。若用户有一批评审数据（OpenReview 导出的 jsonl），用 `scripts/analyze_reviews.py` 统计高频问题与评分关联，把结果写进报告。

## 硬性规则

- 不编造引用。指出“缺少相关工作”时，只有能给出具体文献（作者+年份+场次）才写；不确定就写“可能遗漏，建议作者自查”。
- 不凭图表外观下结论。图像类结论只能依据正文、表格和图注；读不出数值就不要写具体数字。
- 不要求作者做超出 rebuttal 周期的大实验。CVPR、ACL 明确禁止把“可加的额外实验”当拒稿理由；区分 major（缺了主张就立不住）与 suggestion（锦上添花）。
- 不用“不够新颖”这类空话。必须点名具体先前工作并说明重合在哪。
- 不以作者身份、机构、是否 SOTA 作为评价依据。CVPR 明确写了不得仅因未超过 SOTA 而拒稿。
- 语气专业、具体、可执行。写“第 3.2 节引入符号 X 未定义，建议在问题定义后加符号表”，不写“写作较差”。
- 报告是草稿。结尾提示用户逐条核对原文引述与页码。

## 输出

默认输出中文报告（用户用英文提问则用英文），结构见 `references/report-template.md`：Summary / 贡献核对 / Strengths / Weaknesses（编号，按严重度排序）/ 实验完备性检查表 / Questions / 分数与建议 / 修改优先级清单。

## 资源

- `references/venue-standards.md`：各场次评分尺度、子分数、硬性要求（页数、匿名、LLM 使用、伦理与局限性）。
- `references/review-rubric.md`：八维度核查细则与实验完备性清单。
- `references/evidence-iclr2024.md`：基于 100 篇（并用 500 篇做稳健性检验）ICLR 2024 真实审稿记录的统计结论与原文示例。
- `references/report-template.md`：审稿报告模板。
- `scripts/score_review.py`：维度评分 → 场次分数与建议档位，含硬伤熔断。
- `scripts/analyze_reviews.py`：对审稿 jsonl 做高频问题与评分关联统计。
