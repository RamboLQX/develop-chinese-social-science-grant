# 写国社科基金本子的 Agent Skills

这是一套面向“写基金本子”“写国社科本子”和“国家社科基金申请书写作”场景的开源 Agent Skills，支持 Codex、Claude Code 等工具，分别处理选题设计、申请写作、语言润色、模拟评审、合规检查和 Word 交付。

本仓库采用“一类完整任务对应一个 Skill”的组织方式。每个 Skill 都有独立触发条件、输入边界、工作流、产物和完成门禁；稳定的共同原则、年度基线和项目上下文脚本放在 `skills/_shared/`。

本套件遵循 [Agent Skills 开放标准](https://agentskills.io)。内置年度规则以 2026 年国家社科基金年度项目材料为基线，正式申报时必须核对申报当年的官方公告、申请书、课题论证活页和单位内部通知。

## Skill 索引

| Skill | 职责 | 主要产物 |
|---|---|---|
| [`nopss-topic-design`](skills/nopss-topic-design/SKILL.md) | 选题、题目、选题说明和整体论证框架 | 方向对比、课题名称、300 字选题说明、论证链和大纲 |
| [`nopss-proposal-writing`](skills/nopss-proposal-writing/SKILL.md) | 依据已确认框架分节起草或实质修改 | 选题依据、研究内容、创新、成果、研究基础等分节文本 |
| [`nopss-proposal-polishing`](skills/nopss-proposal-polishing/SKILL.md) | 不改变实质主张的语言润色、压缩和术语统一 | 清洁修订稿、字数结果和需要实质确认的问题 |
| [`nopss-proposal-review`](skills/nopss-proposal-review/SKILL.md) | 初稿诊断、模拟评审和全文一致性检查 | 分级问题、证据与影响、修改优先级和终审意见 |
| [`nopss-proposal-compliance`](skills/nopss-proposal-compliance/SKILL.md) | 年度规则、章节、篇幅、占位符和匿名检查 | 合规报告、机械检查结果和待人工确认事项 |
| [`nopss-word-delivery`](skills/nopss-word-delivery/SKILL.md) | 基于官方模板编辑、清理和视觉验收 DOCX | 评阅版或清洁申报版 Word 文件 |

## 设计边界

- 每个 Skill 只完成自己声明的任务，不保留一个包办全流程的总 Skill。
- Skill 不相互引用内部参考文件或脚本；只共享 `skills/_shared/` 中的稳定横切规则。
- 多阶段协作通过申请项目目录中的已确认稿件、`task_plan.md`、`findings.md` 和 `progress.md` 交接，不依赖隐式 Skill 调用链。
- 多个 Skill 可在同一项目中先后使用，但每一阶段都先完成本 Skill 的确认与验收。

## 不能替代什么

- 不能替申请人虚构原创观点、研究数据、文献、前期成果或团队经历。
- 不能替代申报当年的正式公告、模板、单位通知和科研管理部门审核。
- 不能替代领域专家对理论判断、方法适用性和学术贡献的审核。
- 不给出可信的中标概率，不模拟真实会评专家身份。
- 不默认适用于重大项目、教育部人文社科项目或省级社科项目。

## 运行要求

- 支持 Agent Skills 的 Agent 工具。
- Python 3.9+；内置脚本仅使用标准库，读取 `.docx` 无需额外 Python 包。
- 处理 DOCX 时，Agent 需具备 Word 创建、编辑、渲染和逐页视觉检查能力。

## 安装

安装完整套件时，必须同时复制 `skills/_shared` 和 6 个 `skills/nopss-*` 目录，不要只复制 `SKILL.md`。

### Codex

```bash
mkdir -p ~/.codex/skills
cp -R skills/_shared skills/nopss-* ~/.codex/skills/
```

### Claude Code

```bash
mkdir -p ~/.claude/skills
cp -R skills/_shared skills/nopss-* ~/.claude/skills/
```

如果只安装某一个 Skill，仍需同时复制 `skills/_shared`。例如：

```bash
cp -R skills/_shared skills/nopss-proposal-review ~/.codex/skills/
```

安装后开启新会话或刷新 Skill 列表。

## 快速开始

为每项申请建立独立目录，放入已有的官方公告、申请书模板、论证活页、单位通知和申报材料。然后按当前任务调用对应 Skill。

例如，从初步方向开始：

```text
$nopss-topic-design

请检查当前目录中的材料，先说明已知信息、缺失信息和待核验事项，
再通过提问帮助我比较候选方向。在我确认前，不要展开完整申请书。
```

对现有初稿做评审：

```text
$nopss-proposal-review

请先诊断这份初稿，按致命问题、重要问题和表达问题分级，
每条给出原文证据、影响和修改动作。在我确认修改方案前不要重写。
```

## 推荐协作顺序

不同项目可从任意阶段开始。完整流程通常为：

1. `nopss-topic-design`：确认选题、题目和论证框架。
2. `nopss-proposal-writing`：按已确认框架分节起草或实质修改。
3. `nopss-proposal-polishing`：在内容稳定后单独做语言和篇幅修订。
4. `nopss-proposal-review`：从评审者视角找出实质问题并确定修改优先级。
5. `nopss-proposal-compliance`：核对年度规则、匿名、章节和篇幅。
6. `nopss-word-delivery`：在官方模板中生成并验收最终 DOCX。

这是协作建议，不是 Skill 之间的运行时依赖链。

## 自动合规检查

```bash
# 基本文本检查
python3 skills/nopss-proposal-compliance/scripts/check_application.py <申请文件>

# 匿名活页检查
python3 skills/nopss-proposal-compliance/scripts/check_application.py <申请文件> \
  --anonymous --identity-term <姓名> --identity-term <单位>
```

脚本检查章节齐全性、篇幅、题目和关键词数量、高风险表述、占位符和匿名线索。`[ERROR]` 表示机械规则未通过，`[WARN]` 需要人工核验。脚本不能替代学术质量判断、Word 完整格式检查或科研管理部门审核。

## 目录结构

```text
develop-chinese-social-science-grant/
├── README.md
├── LICENSE
└── skills/
    ├── _shared/
    │   ├── core-principles.md
    │   ├── project-context.md
    │   ├── references/nopss-annual-project.md
    │   └── scripts/init_project.py
    ├── nopss-topic-design/
    ├── nopss-proposal-writing/
    ├── nopss-proposal-polishing/
    ├── nopss-proposal-review/
    ├── nopss-proposal-compliance/
    └── nopss-word-delivery/
```

每个 `nopss-*` 目录至少包含 `SKILL.md` 和 `agents/openai.yaml`；按需包含 `references/` 或 `scripts/`。

## 更新年度规则

每个申报年度开始时，从[全国哲学社会科学工作办公室](https://www.nopss.gov.cn/)获取当年公告、申请书和论证活页，比较规则变化，更新 `skills/_shared/references/nopss-annual-project.md` 中的基线、来源和日期，然后重新执行 Skill 结构验证和合规脚本测试。

## 隐私与事实安全

- 未经明确授权，不把完整选题、草稿、姓名、单位、未公开数据或评审意见发送到外部服务。
- 外部检索时只提交必要关键词，不发送完整未公开申请文本。
- 所有文献、数据、项目编号和前期成果都必须追溯到原始材料；无法核验的内容标记为待核验。
- 使用 AI 辅助申请时，遵守申报机构、所在单位和数据提供方的相关规定。

## 许可

本仓库的原创代码和文档使用 [MIT License](LICENSE)。国家社科基金公告、申请书、课题论证活页及其他官方材料不随本仓库再分发，其权利归原权利人所有。
