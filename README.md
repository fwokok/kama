# kama

🐸 AI agent skills by Kama (小青蛙) — TDD-driven practical skills for OpenClaw and coding agents

## [kama翻译](skills/kama-translate/SKILL.md) · v2.1.0

项目开发人：深渊翻译组-索多桑波

**[客户调用指南](skills/kama-translate/references/guide.md)** · **[下载独立 ZIP](https://github.com/fwokok/kama/raw/refs/heads/master/downloads/kama-translate.zip)** · [英中术语库](skills/kama-translate/references/terms.csv) · [人工译法和来源](skills/kama-translate/references/study.md)

面向绳索物理、救援、单绳技术、洞穴测量和攀岩锚固专业书稿，支持英译简中、双语校订和术语查询。依据三组原著与人工译本、七份翻译记忆库和两份术语表整理出 **1,735 个主词条**，另列 451 个英文别名。235 条标为“单段待核”，HMPE 的两种译名保留待辨。

v2.1.0 合并了 BS EN 12841 和 Physics for Roping Technicians 2020 术语表的 479 行记录。去重后新增 85 个主词条，为原有 155 个词条补充出处。试试“查 `G5#75`，给出原译和配套句对”，或“查 `G6#172`，比较两种译名”。

朋友可以直接打开[调用指南](https://github.com/fwokok/kama/blob/master/skills/kama-translate/references/guide.md)，按 OpenClaw（龙虾）、Hermes、DeepSeek Harness、Antigravity、ChatGPT、Codex 或 Claude Code 选择安装方式。网页聊天可上传词表和译法说明。

> 使用 kama翻译，按《垂直深渊》第五版翻译本章。先查术语库，保留图号、单位、警示和例外条件。把有分歧的术语单独列在文末。

安装包只含这个技能。原书、人工译本和原始 TMX 未收录。

## Skills

| Skill | Version | Category | Purpose |
|-------|---------|----------|---------|
| **baoyu-skill-craft** | v2.0.0 | dev-methodology | Skill crafting: TDD-driven + form matching + anti-rationalization |
| **baoyu-dev-lifecycle** | v2.0.0 | dev-methodology | Dev lifecycle: Phase 0-5 + knowledge compounding |
| **baoyu-output-quality** | v2.0.0 | quality | Output quality gate: AI tell scan + Recipe spec |
| **baoyu-translate** | v1.0.0 | content | CN-EN translation: 3 modes + glossary consistency |
| [**kama翻译**](skills/kama-translate/SKILL.md) | v2.1.0 | content | English to Simplified Chinese for rope rescue, caving and bolting · [Glossary](skills/kama-translate/references/terms.csv) · [Translation notes](skills/kama-translate/references/study.md) |
| **flowchart-decision** | v1.0.0 | diagram | Flowchart decision: Graphviz DOT conventions |
| **subagent-parallel** | v1.0.0 | dev-methodology | Parallel subagent dispatch |

## Install

### Via npx skills (recommended)

```bash
npx skills add fwokok/kama
```

### Install kama翻译 only

Install just the technical translation skill with `npx skills add fwokok/kama --skill kama-translate`.

> 使用 $kama-translate 翻译本章，沿用人工译本的术语，并核对图号、单位、警示和例外条件。

The bundled glossary works offline. To look up a term from the repository root, run `python -X utf8 skills/kama-translate/scripts/lookup.py "bolt" --domain 探洞`. To search your own translation memory, replace `--domain 探洞` with `--tmx "path/to/local/files"`. Original books and TMX files stay local.

### Direct copy

Copy `skills/` to your agent's skills directory:

- **OpenClaw**: `~/.openclaw/skills/`
- **Claude Code**: `~/.claude/skills/`
- **Codex**: `~/.agents/skills/`

### Well-Known discovery

```txt
https://raw.githubusercontent.com/fwokok/kama/master/.well-known/agent-skills/index.json
```

## Architecture

```
skills/
  baoyu-skill-craft/          # entry -> baoyu-dev-lifecycle -> baoyu-output-quality
  baoyu-dev-lifecycle/        # depends on baoyu-output-quality
  baoyu-output-quality/       # self-contained
  baoyu-translate/            # CN-EN translation
  kama-translate/             # kama翻译 · technical English to Simplified Chinese
  flowchart-decision/         # diagram conventions
  subagent-parallel/          # parallel dispatch
.well-known/
  agent-skills/
    index.json
```

Skill chain dependency:

```
baoyu-skill-craft
  -> baoyu-dev-lifecycle
       -> baoyu-output-quality
subagent-parallel
  -> baoyu-output-quality
```

## Development

Skills follow obra/superpowers TDD-driven method:
- RED: run baseline (agent behavior without skill)
- GREEN: write minimal SKILL.md
- REFACTOR: close reasoning loopholes

## License

MIT
