# human-doc-writing

[English](README_EN.md) | 简体中文

一个中文写作与编辑 Skill，当前版本 **2.2.0**，Codex 和 Claude Code 都能用。你给材料、说清给谁看，它来判断该写成什么文体、用什么文风：公众号文章、PRD、教程、README、发布说明、业务复盘都行，也能照着你的样文学你的写法。

一份通知要让人马上找到安排，一篇人物稿可以在细节处停一停，一篇评论得讲清判断的依据。这个 Skill 把这些阅读需要带进取材、结构、节奏和用词，交稿前还会自己过一遍 AI 腔。

## 安装

macOS 或 Linux，一行命令：

```bash
# Codex（默认装到 ${CODEX_HOME:-$HOME/.codex}/skills/human-doc-writing）
curl -fsSL https://raw.githubusercontent.com/AKin-lvyifang/human-doc-writing/main/install.sh | bash

# Claude Code
curl -fsSL https://raw.githubusercontent.com/AKin-lvyifang/human-doc-writing/main/install.sh \
  | bash -s -- --dest "$HOME/.claude/skills"

# 其他 Agent：换成它的 Skills 目录
curl -fsSL https://raw.githubusercontent.com/AKin-lvyifang/human-doc-writing/main/install.sh \
  | bash -s -- --dest "$HOME/.agents/skills"
```

需要 Bash、`curl` 和 `tar`。辅助脚本只用 Python 3 标准库，不用另装包。装之前可以先看一眼 [install.sh](install.sh)。目标位置已有同名目录时脚本会停下，不覆盖旧文件；升级见文末「从旧版升级」。

想固定版本或手动装，到 [Releases](https://github.com/AKin-lvyifang/human-doc-writing/releases) 下载压缩包，把里面的 `human-doc-writing/` 子目录（含 `SKILL.md` 的那层）放进 Skills 目录。不要把整个仓库当成 Skill 装。

装完新开一个会话，Skill 列表里能看到 `human-doc-writing` 就成了。

## 怎么用

### 三种叫法

| 方式 | Codex | Claude Code |
|---|---|---|
| 点名调用 | 消息开头写 `$human-doc-writing` | 输入 `/human-doc-writing` |
| 自然触发 | 直接说“帮我写一篇公众号”“改改这份 PRD” | 同左 |
| 指定文件 | 附上材料文件或贴原文，说清读者和用途 | 同左 |

自然触发靠 Agent 自己判断，偶尔会漏。要确保生效，就点名调用。

### 一条好需求包含什么

不用写长提示词，说清这四样就够：

1. **材料**：事实、数据、草稿、聊天记录、链接，贴进来或给文件路径。
2. **给谁看**：老板、用户、开发、普通读者。
3. **拿去干什么**：发公众号、过评审、放仓库首页、周会汇报。
4. **限制**：字数、必须保留的内容、不能写的东西。

文风可以不说，Skill 会按文体和场合挑。要求清楚时它直接写，不会先发一张确认卡让你选风格。材料明显不够时，它会先问一两个关键问题。

### 例子

下面的例子 Codex 用 `$human-doc-writing` 开头，Claude Code 换成 `/human-doc-writing`。

**1. 公众号文章**

```text
$human-doc-writing
这是我这两周用 *** 搭笔记系统的过程记录（附件）。
写一篇公众号，给刚开始折腾笔记工具的人看，1500 字左右。
要有我自己踩坑的经历，别写成教程。
```

它会按评论/纪实的写法起稿，开头先写“本来以为、结果、所以”的落差，段落之间靠因果推进。材料里没写的犹豫和情绪细节，它可以合理补写，但会标出来请你确认，数据和功能一律不编。

**2. PRD**

```text
$human-doc-writing
根据这份会议纪要写一份 PRD：*** 页面加一个 *** 功能。
读者是开发和测试，要写清范围、交互规则、异常情况和验收标准。
纪要里没定的地方列成待确认，不要自己补。
```

**3. 业务复盘（2.2.0 新增）**

```text
$human-doc-writing
这是 Q3 的指标表和项目清单。帮我写季度复盘，给部门负责人看。
没达标的指标和失败的实验也要写，别藏。
```

它会把整体完成度和最重要的增量放最前面，指标写清口径和对比基线，实验写显著性，已推全、实验中、已回退分开标。

**4. GitHub README**

```text
$human-doc-writing
给这个仓库写 README。读者是第一次点进来的开发者，
要让他 30 秒内知道这是干什么的、怎么装、跑一个最小例子。
```

**5. 发布说明**

```text
$human-doc-writing
根据 v1.3.0 到 v1.4.0 的提交记录写 Release Notes。
只写用户看得到的变化，有不兼容改动要单独列出升级步骤。
```

**6. 教程**

```text
$human-doc-writing
写一篇教程：怎么在 Mac 上配置 ***。
读者完全没用过命令行，每一步要说清做完应该看到什么，出错了怎么办。
```

**7. 只改一段**

```text
$human-doc-writing
只改第二段，让第一次接触这个产品的人能读懂。
其他段落一个字都别动，不要加原稿没有的功能。
```

**8. 去 AI 腔**

```text
$human-doc-writing
这篇是 AI 写的初稿，读起来很假。帮我去掉 AI 腔，意思不变。
```

它会改整篇，分三步：

1. 对照内置的 [AI 腔对照表](human-doc-writing/references/ai-tone-table.md)（22 条，比如“不是 X 而是 Y”、三连排比、金句收尾、开头写“先说结论”）扫全文，命中的句子全部重写。
2. 再兜一次底：就算没命中任何一条，也要挑出全文最像 AI 的至少 5 句（太工整、太像总结、换个主题也能用的）重写。对照表抓不到的腔调靠这一步补。
3. 整篇连读一遍，补回被删掉的过程、原因和虚词，太挤的段落拆开。

它不会把整篇推倒重写：那样很容易换成另一种 AI 腔，原文的意思和你的说法也会丢。

**9. 学你的写法**

```text
$human-doc-writing
学习这篇人物稿怎样选细节、安排节奏，保存为 narrative 类型下的
warm-observation 画像。保留已有画像，不替换默认写法。
```

只想这一次借鉴、不保存，就说“本次参考这种写法，不保存画像”。也可以在 `user/voice-samples.md` 放几段你亲手写的文字，写作时用来校准语感。

### 它不做什么

- 不写完整小说、虚构故事、剧本。
- 不编数据、产品没有的功能、真实人物的言行和用户评价。
- 产品界面上的按钮、提示、报错文案不归它管，按你项目的界面文案规范写。

## 2.2.0 更新

| 新增 | 做什么 | 适用 |
|---|---|---|
| [结构写法与检查](human-doc-writing/references/story-structure.md) | 写前一句话定主线；段与段之间只接“但是”或“所以”，能接“然后”的就改或删；初稿写完过五条检查 | 文章、评论、公众号、小红书、口播稿 |
| [业务复盘文体](human-doc-writing/references/types/business-review.md) | 结论先行、指标有口径、状态分开、负面结果照写、下阶段目标可验收 | QBR、季度/年度复盘、述职 |
| 合理演绎边界（见 [材料与篇幅](human-doc-writing/references/material-gate.md)） | 创作内容里允许补合乎常理的经历细节和情绪，交稿时标出来请你确认；数据、功能、真人言行、头衔、用户评价不能编 | 公众号、口播、小红书；PRD 和教程不适用 |
| AI 腔第 22 条 | 不写“先说结论”“结论先行”这类宣告，直接写结论；检查器同步加了这条提醒 | 所有文体 |

2.1.0 加入的 AI 腔对照表、交稿前强制去 AI 腔改写、用户原话样本继续保留。

## 怎样写作

### 文体和发表平台分开判断

先判断读者需要理解什么、感受什么或完成什么，再选择表达方式。公众号、小红书、知乎和博客提供阅读场合，不再单独决定文章的声音。

内置十种实质文体：

| 文体 | 重点 |
|---|---|
| 说明文 | 概念、关系、例子与适用条件 |
| 产品文档 | 产品用途、能力边界与上手路径 |
| 教程 | 前置条件、操作步骤、成功标志与故障处理 |
| PRD | 目标、范围、行为规则与验收标准 |
| 业务复盘 | 成绩与口径、没做好的部分、下阶段可验收目标 |
| GitHub README | 项目用途、最短上手路径与使用限制 |
| GitHub Release | 用户可见变化、兼容性与升级动作 |
| 观点评论 | 判断、依据、取舍与结论边界 |
| 纪实叙述 | 有来源的人物、动作、关系与变化 |
| 随笔散文 | 具体观察、联想、节奏与余味 |

文体卡的必要内容始终保留。例如，有个人画像的教程仍须让读者判断操作是否成功。完整小说、虚构故事、对白和剧本不属于本 Skill 的默认创作范围。

### 根据文章选择文风

创作指导覆盖观察、作者位置、材料的揭示顺序、详略、叙述距离和语言节奏。说明可以明净耐心，人物稿可以温厚细腻，评论可以鲜明而有分寸。

设问、比喻、排比、重复、留白和照应都可按文章需要使用；检查其作用与准确性，不把某种标点或句式一概判成 AI 腔。文学表达仍受材料约束，不能为真实人物补造心理、对白或现场细节。

要求清楚时直接写，不例行发送确认卡或要求选择风格菜单。局部改稿只处理指定部分及其衔接，保留未要求改动的内容。

### 从读者位置编辑

编辑先保留有效的观察、声音与表达，再修理解断点、事实越界、无效重复和失去分寸的修辞。按具体问题回改，不规定固定终审遍数。段落可以承担理解、叙事、感受或阅读停顿，不要求每段都新增事实。

## 画像管理

一篇完整、可读的样文就能建立画像。画像记录“创作选择 → 读者效果 → 适用条件”，不把原作者的身份、经历、观点或独特句子带进新稿。只有明确说“学习、记住、保存”时才长期保存。同一文体可以有多份具名画像，写作时挑最匹配的一份；当前明确要求永远优先。

在已安装的 Skill 目录里查看画像：

```bash
python3 scripts/portrait_store.py list
python3 scripts/portrait_store.py show --type narrative --name warm-observation
```

具名画像存在 `user/portraits/<type_id>/<name>.md`，反例存在 `user/anti-patterns/<type_id>/<name>.md`。替换或移除前会自动备份，详见 [画像学习](human-doc-writing/references/portrait-ingestion.md)。

## 检查器能做什么

在 Skill 目录中，可检查一份 Markdown 或纯文本成稿：

```bash
python3 scripts/lint_ai_style.py /absolute/path/article.md --strict
```

`--strict` 仅在发现内部过程标注残留，或显式设置的最低汉字数未满足时返回失败。需要最低汉字数时加 `--min-han N`。`universal`、`social-longform`、`wechat-longform` 保留为兼容提示档位，风格提示不阻断，也不要求清零。

多稿比较脚本 `compare_draft_shapes.py` 可提示可能共用的结构，改写比较脚本 `de_ai_diff.py` 可显示文字变化。相同段数和改写比例不代表写作质量；脚本通过也不能证明事实可信、文章自然或已有文学性。

**自动流程的行为变化：** 旧命令行参数继续兼容，但风格命中和批量结构提醒不再让 `--strict` 返回失败。原先据此拒收稿件的自动流程需要调整，改由读者理解、文体要求与实际表达效果判断是否需要回改。

## 从旧版升级

**先备份整个旧 Skill，完整保留原有 `user/`。**

1. 将当前 `human-doc-writing` 目录备份到 Skills 搜索目录之外，保留可恢复的完整副本。
2. 从 [Releases](https://github.com/AKin-lvyifang/human-doc-writing/releases) 下载并解压最新发布包（有 `SHA256SUMS.txt` 时用它核对），或直接克隆本仓库 `main` 分支。
3. 打开其中的 `human-doc-writing/` 子目录，替换旧 Skill 的所有公开文件与目录，包括 `SKILL.md`、`VERSION`、`references/`、`scripts/`、`agents/` 和 `tests/`。唯一保留的是原 `user/` 全部内容，包括偏好、画像、索引和历史；不要用发布包的用户目录覆盖它。
4. 新开一个会话，确认 Skill 可用，并查看原画像是否仍能列出。

安装脚本不提供原地升级。公开包不预装任何人的个人画像；没有画像时，直接使用文体卡和通用创作指导。

## 进一步阅读

- [Skill 完整说明](human-doc-writing/SKILL.md)
- [文体与场合路由](human-doc-writing/references/type-router.md)
- [文风选择](human-doc-writing/references/style-selection.md)与[创作方法](human-doc-writing/references/writing-craft.md)
- [画像模板](templates/portrait-template.md)与[画像示例](templates/portrait-example.md)
- [必要时的简短澄清](templates/brief-template.md)

[历史评测说明](docs/evaluation.md)与[历史对照样稿](examples/evaluation/README.md)保留了早期版本的探索和纠偏。那些评分、样稿和检查结果属于旧版证据，不能证明 2.x 的写作效果，也不能据此声称新版在所有题材上更好。

## 来源与许可

本项目的材料核对、作者位置、社媒起稿、句段节奏与部分检查设计，吸收并改编自 [KKKKhazix/human-writing](https://github.com/KKKKhazix/human-writing) 1.1.0，参考基线提交为 `4fda173f3fef7fb808f3eba991eeb2528ea4b189`。当前版本在此基础上加入文体与文风分离、文学表达选择和读者编辑。

自然中文、正文解释、标题依据和可选结构抽查的部分方法吸收并改编自 [oil-oil/oil-tone](https://github.com/oil-oil/oil-tone)，参考基线提交为 `39cbf92f76c90b7bb27a5b5d4ed88a1fc5fa31f6`。这些方法融入已有写作与编辑流程，按文体选用；来源、适用边界与完整 MIT 许可见 [oil-tone 来源说明](human-doc-writing/references/oil-tone-origin.md)。

这是独立衍生项目，不代表上游官方，也不要求模仿其作者的固定人设或口吻。项目采用 [MIT License](LICENSE)，上游署名和许可文本保留于 [NOTICE.md](NOTICE.md) 与 [来源和许可证](human-doc-writing/references/human-writing-origin.md)。
