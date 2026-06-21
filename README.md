# 国家社科基金年度项目写作 Skill

`develop-chinese-social-science-grant` 是一个面向国家社会科学基金年度项目的 Agent Skill，帮助申请人完成选题构思、论证框架、分节写作、初稿诊断、模拟评审、合规检查和 Word 交付。

本 Skill 采用 [Agent Skills 开放标准](https://agentskills.io)，可用于支持该标准的 Agent 工具（如 [Claude Code](https://code.claude.com/docs/en/skills)、[Codex](https://developers.openai.com/codex/skills) 等）。内置年度规则以 2026 年国家社科基金年度项目材料为基线，正式申报时必须核对申报当年的官方公告与模板。

## 能做什么

| 工作 | 主要输出 |
|---|---|
| 选题构思 | 关键问题清单、候选方向比较、课题名称建议、选题边界 |
| 选题说明 | 300 字以内的选题说明草案及篇幅检查 |
| 整体框架 | 核心问题、研究缺口、研究目标、研究模块和全文论证关系 |
| 分节写作 | 选题依据、研究内容、创新、成果、研究基础和经费说明 |
| 初稿诊断 | 致命问题、重要问题、表达问题、证据位置和修改顺序 |
| 语言修改 | 学术、专业、严谨、客观、精准和简洁的改写稿 |
| 模拟评审 | 十项维度评审、一致性检查、待核验事项和终审结论 |
| 合规检查 | 章节、篇幅、题目、关键词、匿名线索、占位符和表述风险检查 |
| Word 交付 | 基于官方模板的评阅版或清洁版 DOCX，以及逐页视觉验收 |

## 不能替代什么

- 不能替申请人虚构原创观点、研究数据、文献、前期成果或团队经历。
- 不能替代申报当年的正式公告、模板、单位内部通知和科研管理部门审核。
- 不能替代领域专家对理论判断、方法适用性和学术贡献的审核。
- 不能给出可信的中标概率，也不模拟真实会评专家身份。
- 不默认适用于重大项目、教育部人文社科项目或省级项目（扩展到其他项目需用户提供对应规则）。

## 运行要求

- 支持 Agent Skills 的 Agent 工具。
- Python 3.9+（脚本仅使用标准库，读取 `.docx` 无须额外包）。
- 处理 DOCX 时需要 Agent 具备 Word 创建、编辑和渲染能力；没有该能力时仍可完成文本诊断和 Markdown 草稿。

## 安装

将 `develop-chinese-social-science-grant/` 目录复制到 Agent 的 skills 目录：

**Claude Code**
```bash
mkdir -p ~/.claude/skills
cp -R develop-chinese-social-science-grant ~/.claude/skills/
```

**Codex**
```bash
mkdir -p ~/.agents/skills
cp -R develop-chinese-social-science-grant ~/.agents/skills/
```

也可以直接将仓库链接发给 Agent，由 Agent 自动完成安装。安装后重启或刷新 Agent，确认 Skill 出现在列表中（Claude Code 输入 `/develop-chinese-social-science-grant`；Codex 运行 `/skills` 或输入 `$develop-chinese-social-science-grant`）。项目级安装只需将目录复制到目标项目的 `.claude/skills/` 或 `.agents/skills/` 下。

## 快速开始

1. 为每项申请建立独立目录，放入官方公告、申请书模板、论证活页、单位通知和已有材料。
2. 在项目目录中初始化上下文文件：
   ```bash
   python3 <skill-root>/scripts/init_project.py \
     --path <项目目录> \
     --project-name <课题简称> \
     --year <申报年份> \
     --category <项目类别> \
     --discipline <学科>
   ```
3. 调用 Skill 开始工作。以下为 Codex 的显式调用示例；在 Claude Code 中，将首行改为 `/develop-chinese-social-science-grant`：
   ```text
   $develop-chinese-social-science-grant
   我准备申报 2027 年国家社科基金一般项目，学科是社会学。目前只有研究兴趣和三项前期成果。
   请先检查目录中的官方材料，再通过提问帮助我收敛选题。不要直接生成完整申请书。
   ```

Skill 也支持隐式调用。显式调用更适合首次使用和需要严格控制工作范围的任务。

## 工作模式

| 模式 | 适用阶段 | 核心行为 |
|---|---|---|
| A：构思与选题打磨 | 只有研究兴趣或材料线索 | 提问→比较方向→检查题目→确认核心命题 |
| B：整体方向与大纲 | 已有课题方向 | 确定论证链→选题说明→各节功能和字数→确认后展开 |
| C：初稿诊断与修改 | 已有初稿 | 分级诊断→最小修改方案→等待确认→改写+一致性检查 |
| D：模拟评审与终审 | 提交前 | 合规→逐项评审→证据+修改动作→区分已证实/需专家判断 |
| E：Word 交付 | 需要 DOCX | 模板局部编辑→评阅版/清洁版→逐页渲染检查 |

## 自动检查脚本

```bash
# 基本文本检查
python3 <skill-root>/scripts/check_application.py <申请文件>

# 匿名活页检查
python3 <skill-root>/scripts/check_application.py <申请文件> \
  --anonymous --identity-term <姓名> --identity-term <单位>
```

脚本检查章节齐全性、篇幅、题目和关键词数量、高风险表述、占位符和匿名线索。`[ERROR]` 表示机械规则未通过（退出码 1），`[WARN]` 需人工核验。脚本不能替代学术质量判断和 Word 完整结构检查。

## 目录结构

```text
develop-chinese-social-science-grant/
├── SKILL.md              # Skill 入口和执行规则
├── agents/
│   └── openai.yaml       # Codex 接口定义
├── references/
│   ├── academic-writing-style.md  # 语言门禁规则
│   ├── grant-writing-methods.md   # 通用基金写作方法
│   ├── nopss-annual-project.md    # 年度项目结构与规则
│   ├── review-rubric.md           # 评审维度与诊断标准
│   ├── section-playbook.md        # 各章节写作要求
│   ├── source-map.md              # 方法来源对应关系
│   └── word-delivery.md           # Word 交付流程
└── scripts/
    ├── check_application.py       # 合规与篇幅检查
    └── init_project.py            # 项目上下文初始化
```

## 推荐协作方式

1. 先让 Agent 检查材料并说明当前阶段、缺失信息和风险。
2. 让 Agent 给出修改方案、影响范围和验收方式，确认后再写作或修改。
3. 每次只处理一个明确任务，长文按章节推进；完成局部修改后执行全文一致性检查。
4. 由申请人在本地运行长耗时流程，把日志交给 Agent 验收。
5. 提交前安排领域同行和科研管理部门人工审核。

## 隐私与事实安全

- 未经明确授权，不把完整选题、草稿、姓名、单位、未公开数据或评审意见上传到外部服务。
- 外部检索时只提交必要关键词，不发送完整未公开申请文本。
- 所有文献、数据、项目编号和前期成果须追溯到原始材料；无法核验的内容标记为待核验。
- 使用 AI 辅助申请时，遵守申报机构、所在单位和数据提供方的相关规定。

## 更新年度规则

每个申报年度开始时：从[全国哲学社会科学工作办公室](https://www.nopss.gov.cn/)获取当年公告、申请书和论证活页，比较规则变化，更新 `references/nopss-annual-project.md` 中的基线和日期，并重新运行 Skill 验证和脚本测试。

## 许可

本仓库的原创代码和文档使用 [MIT License](LICENSE)。国家社科基金公告、申请书、课题论证活页及其他官方材料不随本仓库再分发，其权利归原权利人所有；请从官方来源下载并遵守适用要求。
