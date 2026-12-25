# kama翻译 · 安装和调用指南

项目开发人：深渊翻译组-索多桑波

[下载单独安装包](https://github.com/fwokok/kama/raw/refs/heads/master/downloads/kama-translate.zip) · [浏览技能](https://github.com/fwokok/kama/tree/master/skills/kama-translate) · [词表](terms.csv) · [译法和出处](study.md)

**分享给朋友时，发这个指南的链接就够了。** 仓库公开，可以直接查看和下载。技能名为 `kama-translate`，显示名为“kama翻译”。v2.1.0 收录 1,735 个英中主词条，覆盖绳索物理、救援、单绳技术、探洞、测量、锚固和试验用语。

## 1. 先选一种用法

- **只用网页或手机聊天**　直接看[上传词表](#files)。只发 GitHub 链接时，聊天工具可能读不到词表。
- **使用智能体或编程助手**　下载上方 ZIP，解压，找到含 `SKILL.md` 的 `kama-translate` 文件夹。按下表把这个文件夹放到所用平台的目录。打开新会话，再运行测试。
- **只想在电脑上查词**　解压后用 Excel 或表格软件打开 `references/terms.csv`。要离线搜索整句、扫描书稿或检索自己的 TMX，可用[本地命令](#offline)。

下载包只包含这个技能。正确结构如下，注意避免解压成两层同名目录。

```text
kama-translate/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── terms.csv
│   ├── study.md
│   └── guide.md
└── scripts/
    ├── lookup.py
    └── check.py
```

## 2. 按智能体安装

下表中的路径都已包含最后一层 `kama-translate`。`~` 代表当前用户的主目录，在 Windows 文件资源管理器地址栏可用 `%USERPROFILE%`。例如 Hermes 的技能文件应当位于 `%USERPROFILE%\.hermes\skills\kama-translate\SKILL.md`。项目路径从智能体当前打开的项目根目录算起。远程或容器环境要把文件放在智能体能实际读取的目录里。

|客户端|文件夹放在哪里|发到聊天框的示例|
|---|---|---|
|OpenClaw（龙虾）|当前工作区的 `skills/kama-translate/`，或个人目录 `~/.openclaw/skills/kama-translate/`。 [位置说明](https://docs.openclaw.ai/tools/skills)|`/skill kama-translate 查 WLL、PCD 和 double sheet bend，给出出处。` [命令说明](https://docs.openclaw.ai/tools/slash-commands)|
|Hermes Agent|`~/.hermes/skills/kama-translate/`。已开会话可先输入 `/reload skills`。 [Hermes 文档](https://hermesagent.com/docs/user-guide/features/skills)|`/kama-translate 按探洞第五版翻译 bolt kit 和 traverse line。`|
|DeepSeek Harness（dsh）|项目的 `.dsh/skills/kama-translate/`，也可用 `.agents/skills/kama-translate/`。同一项目选一处即可。 [技能目录](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)|`/kama-translate 区分 working load limit 和 safe working load。` 可在斜杠菜单中选择技能。 [客户端说明](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/client/ui-skill/README.md)|
|Google Antigravity|本地项目 `.agents/skills/kama-translate/`。旧项目也可能使用 `.agent/skills/`。 [Google 文档](https://antigravity.google/docs/skills/)|在 `/` 菜单选择 `kama-translate`，输入 `按螺栓卷翻译 bolt、nut、thread。`|
|OpenAI Codex|项目 `.agents/skills/kama-translate/` 或个人 `~/.agents/skills/kama-translate/`。 [OpenAI 文档](https://developers.openai.com/codex/skills/)|`$kama-translate 查 AHD、PCD 和 WLL，列出领域与来源。` CLI 或 IDE 扩展也可输入 `/skills` 查看列表。|
|Claude Code|项目 `.claude/skills/kama-translate/` 或个人 `~/.claude/skills/kama-translate/`。 [Claude Code 文档](https://code.claude.com/docs/en/skills)|`/kama-translate 校对本章的术语、单位和图号，保留所有警示。`|

**使用 Hermes 或 OpenClaw 接入 DeepSeek 模型**时，按运行智能体的那一行安装和调用。模型名称本身不能决定技能目录。普通 DeepSeek 网页聊天可以使用下面的文件方式。

<a id="files"></a>
## 3. ChatGPT、DeepSeek 网页和其他聊天工具

**ChatGPT 有 Skills 入口**时，打开 Skills → Add → Upload from your computer，按界面接受的格式导入。成功后在输入框键入 `@`，选中对应技能，再粘贴下节的测试。该入口受账号和工作区设置影响。若不接受下载包，可用下面的项目方式。 [ChatGPT 技能说明](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) [显式调用方式](https://developers.openai.com/codex/skills/)

**ChatGPT 项目方式**可新建一个翻译项目，把 `references/terms.csv` 和 `references/study.md` 作为项目资料，把下面的文字放进项目指令。若界面支持，再添加 `SKILL.md`。 [ChatGPT 项目说明](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

**其他允许上传附件的聊天工具**可在同一次对话中上传这几个文件并发送以下指令。若不接受 Markdown，把其中所需段落粘贴为纯文本。若无法读取 CSV，先在电脑上查出相关行再粘贴。不要假定聊天工具能执行本地脚本。

```text
请用 kama翻译处理我发来的英文专业书稿，译成简体中文。
先读取 terms.csv 和 study.md。优先匹配完整复合词，再结合领域、原书版次和图示选词。
将单段待核、编校建议、译名待辨及无法消除的分歧单列，保留原文数字、单位、图表编号、否定和例外。
如读不到文件，请直接说明缺少哪个文件。不要编造词条、页码或记忆库编号。
先给译稿，必要时附简短校注。
```

## 4. 验证是否真的读到了词表

在已选中技能或已上传词表的对话里发送这一段。测试句是自拟的，不来自原书。

```text
请实际读取 kama翻译 的 terms.csv。
按《垂直深渊》第五版译这句话，并分别列出 bolt、traverse line、double sheet bend 的译名。
The diagram shows a bolt, a traverse line and a double sheet bend.
请另外给出 traverse line 的记忆库编号、句对序号、记忆库译形，以及 double sheet bend 的双语 PDF 页码。
```

可接受译文为“图中标出了一个锚栓、一条横移线和一个双接绳结。”重点核对这两个细节。

- `traverse line` 对应 **T2 第 1870 对**，旧译“横切线”，本版用“横移线”。
- `double sheet bend` 对应 **B2 英文 PDF 第 61 页、中文 PDF 第 97 页**，没有对应的可靠 TMX 序号。

如果回答只给译文，继续要求它展示两条实际记录。回答不符时，先检查文件是否可读、目录是否多嵌套一层，以及是否仍加载着旧版。

**核对两份新增术语表**时，可在聊天中发送下面的要求。

> 使用 kama翻译，查 G5#75 和 G6#172。请分别列出英文、当前译名、原表译名和依据。遇到同一缩写有两种译名时，说明按哪个版本取舍。

第一条应为 working line ascender（工作绳索上升器），配套句对为 `T5#501`。第二条是 HMPE，需同时列出 G6 第 172 和 173 行的两种写法，并说明物理卷第 1197 段采用“超高分子量聚乙烯”。

## 5. 日常可复制的请求

**译一章**

> 使用 kama翻译。按《垂直深渊》第五版译风，把附件第 3 章译成简体中文。保留图号、表号、绳结名称和警示语气。按节交付，尚有分歧的译名放在文末。

**校对已有译稿**

> 使用 kama翻译，比较英文与中文。只列出会影响含义的漏译、数字或单位变化、否定丢失和术语不一致。逐条给出位置、原译和建议，不改动未发现问题的段落。

**给项目建增补词表**

> 使用 kama翻译，扫描本章。按英文、建议译名、领域、首次位置、依据、待确认原因输出。把主库未收录的候选分开，不覆盖主库。

<a id="offline"></a>
## 6. 离线查词和批量检查

在解压后的 `kama-translate` 文件夹内打开终端。建议 Python 3.9 或更新版本，无需安装第三方库。Windows 可尝试 `py -3`，macOS 或 Linux 可用 `python3` 替代下面的 `python`。

```sh
python -X utf8 scripts/check.py
python -X utf8 scripts/lookup.py --stats
python -X utf8 scripts/lookup.py "bolt" --domain 探洞
python -X utf8 scripts/lookup.py "bolt" --domain 螺栓
python -X utf8 scripts/lookup.py "梅隆锁"
python -X utf8 scripts/lookup.py "WLL, SWL, MBS, AHD and PCD" --json
python -X utf8 scripts/lookup.py "anchor" --related --limit 12
```

- `check.py` 会检查词条、别名、来源结构和测试句。v2.1.0 应报告 1,735 个主词条、451 个英文别名和 30 个分域词条。两份术语表共覆盖 479 行。
- 扫描自己的 UTF-8 纯文本文件可用 `python -X utf8 scripts/lookup.py --scan "chapter.txt" --domain 探洞 --json`。脚本按出现顺序列出术语，每个概念显示一次。PDF 和 DOCX 需要先提取文本。
- 本地有 TMX 时可用 `python -X utf8 scripts/lookup.py "rebelay" --tmx "D:\翻译记忆库" --limit 5`。将示例路径改成自己的文件或目录。这个模式按原词串检索、去除重复句对，不对原文做术语替换。
- 默认查词显示最多 10 条，文件扫描默认显示全部。互有重叠的英语短语优先取最长项。中文反查可能命中不同的英文词，结合“辨析”列选择。

### 按原表或行号核对

G5 对应 BS EN 12841 文件，G6 对应 Physics for Roping Technicians 2020 文件。两份表已经合并在 `terms.csv` 中，使用时无需提供原 TXT。直接打开 CSV 时，可筛选“术语表记录”中含 `G5#` 或 `G6#` 的单元格。表格的行号和 TXT 的原始行号不同。

```sh
python -X utf8 scripts/lookup.py "working line ascender" --glossary G5 --json
python -X utf8 scripts/lookup.py "G5#62"
python -X utf8 scripts/lookup.py "HMPE" --glossary G6
python -X utf8 scripts/lookup.py "rigging" --glossary G6 --domain 绳索物理
python -X utf8 scripts/lookup.py --glossary G6 --limit 10
```

`--glossary` 限定收录范围，展示原表中的对应写法。省略查词内容时，按原表首次出现的顺序列出主词条。`--domain` 按语境选译名。两者可以一起用。G5 也包含与 G6 重复的内容，使用 G5 并不表示全都按标准译法处理。

按 `G5#62` 查到的原译“试验安”疑似截断，建议译名“试验安排”有 T5 第 438 对可查。需要原表行号、附注、配套句对或不同领域的译名时，添加 `--json`。详见[两表的合并说明和核对示例](study.md)。

## 7. 更新、权限与隐私

升级时先保留自己添加的词表或说明，再用新版替换这个技能目录，重新打开会话。若同一智能体同时发现个人版和项目版，请检查正在使用的文件路径。不同客户端、版本和组织策略可能会限制脚本或文件访问，本项目未逐一实机测试所有平台。

公开包包含技能说明、术语库、分析和离线脚本。词库保留两份术语表的英中词对、原行号和附注，未附原始 TXT、书稿或 TMX 文件。查词脚本不联网。在线聊天工具会接收你提交的内容，上传前确认书稿与客户资料的使用权限。翻译中的风险说明、操作约束和标准条文须按指定版本复核。

[返回 GitHub 项目](https://github.com/fwokok/kama) · [下载 kama翻译](https://github.com/fwokok/kama/raw/refs/heads/master/downloads/kama-translate.zip)
