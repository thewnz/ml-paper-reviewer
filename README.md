# ml-paper-reviewer

一个给 AI 智能体用的机器学习论文审稿技能（Agent Skill）。它按顶会顶刊审稿人的标准审阅论文，输出结构化审稿报告、分数和修改清单。

兼容 Google Antigravity（App / IDE / CLI）、Claude Code、Codex 等遵循 Agent Skills 开放标准的工具。

## 它做什么

- 按 ICLR、NeurIPS、ICML、ACL/ARR、CVPR、IEEE TPAMI、TMLR 的官方标准逐项核查论文。
- 八个维度审查：问题与动机、新颖性与定位、技术正确性、实验充分性、可复现性、结果与统计、写作与结构、影响与伦理。
- 十项实验完备性清单：模块级消融、数据集层次、基线强度、对比公平性、可视化、真实场景测试、统计稳定性、成本与规模、失败案例、实验记录。
- 用真实 ICLR 2024 审稿数据统计出的高频问题给意见排严重度。
- 把维度评分换算成目标场次的分数与建议档位。

## 目录结构

```
ml-paper-reviewer/
├── SKILL.md                          # 技能入口：审稿流程与硬性规则
├── references/
│   ├── venue-standards.md            # 各场次评分尺度、子分数、硬性要求
│   ├── review-rubric.md              # 八维度核查细则 + 实验完备性清单
│   ├── evidence-iclr2024.md          # 真实审稿数据统计与原文摘录
│   └── report-template.md            # 审稿报告模板
└── scripts/
    ├── score_review.py               # 维度评分 → 场次分数与建议
    └── analyze_reviews.py            # 统计审稿 jsonl 的高频问题与评分关联
```

## 安装

Antigravity 全局安装（App、IDE、CLI 都能读到）：

```bash
mkdir -p ~/.gemini/config/skills
cp -r ml-paper-reviewer ~/.gemini/config/skills/
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.gemini\config\skills" | Out-Null
Copy-Item -Recurse .\ml-paper-reviewer "$env:USERPROFILE\.gemini\config\skills\"
```

项目级安装：把文件夹放到工作区根目录的 `.agents/skills/` 下。

装完开一个新对话即可生效。Antigravity IDE 里可以在侧边栏的 Customizations 菜单确认技能已加载。

## 用法

直接提需求即可，智能体会自己判断是否启用：

- “帮我审一下这篇论文能不能投 ICLR”
- “投稿前自检一下实验够不够”
- “模拟三个审稿人给意见”
- “这条审稿意见怎么回”

## 脚本

评分换算：

```bash
python3 scripts/score_review.py --venue iclr2026 \
  --soundness 3 --presentation 3 --contribution 2 --confidence 4
python3 scripts/score_review.py --venue neurips2025 --soundness 3 --presentation 4 \
  --contribution 3 --blockers "data leakage in section 4"
```

支持的场次参数：`iclr2026`、`neurips2025`、`icml2026`、`arr`、`cvpr`、`ieee`。

审稿数据统计（需要 OpenReview 审稿记录的 jsonl.gz）：

```bash
python3 scripts/analyze_reviews.py --reviews reviews.jsonl.gz \
  --papers papers.jsonl.gz --n 100 --seed 0 --out summary
```

## 数据来源与依据

- 各场次标准来自官方审稿指南与审稿表单。
- 统计部分使用公开数据集 LLMscore-ICLR-OpenReview（CC BY 4.0），包含 ICLR 2023–2025 的论文元数据与审稿意见。原始审稿内容归属 OpenReview 与相应 ICLR 场次。
- 该数据集不含录用决定，分数段按论文平均分划分。

## 已知局限

- 统计基于 ICLR 会议论文，期刊侧（TPAMI、Nature 系）只有官方标准，没有对应的真实审稿数据。
- 评分换算是透明的启发式规则，不是任何场次的官方公式。任何场次都没有公布子分数如何合成总评。
- 审稿报告是草稿，引述与页码需要人工核对。
