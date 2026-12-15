# human-doc-writing

English | [简体中文](README.md)

A Chinese writing and editing skill, currently **3.0.0**, for Codex, Claude Code, and other agents that load skills. Give it your material and say who will read it; it picks the genre and voice. It handles WeChat articles, PRDs, tutorials, READMEs, release notes, and business reviews, and it can learn your style from sample texts.

## Install

On macOS or Linux:

```bash
# Codex (installs to ${CODEX_HOME:-$HOME/.codex}/skills/human-doc-writing)
curl -fsSL https://raw.githubusercontent.com/AKin-lvyifang/human-doc-writing/main/install.sh | bash

# Claude Code
curl -fsSL https://raw.githubusercontent.com/AKin-lvyifang/human-doc-writing/main/install.sh \
  | bash -s -- --dest "$HOME/.claude/skills"

# Any other agent: point --dest at its skills directory
curl -fsSL https://raw.githubusercontent.com/AKin-lvyifang/human-doc-writing/main/install.sh \
  | bash -s -- --dest "$HOME/.agents/skills"
```

Requires Bash, `curl`, and `tar`. Helper scripts use only the Python 3 standard library. You can read [install.sh](install.sh) first. The installer stops if a directory with the same name already exists; see "Upgrade from an earlier version" below.

For a fixed version or manual install, download a package from [Releases](https://github.com/AKin-lvyifang/human-doc-writing/releases) and place its inner `human-doc-writing/` directory (the one containing `SKILL.md`) in your skills directory. Do not install the whole repository as a skill.

Start a new session afterwards and check that `human-doc-writing` appears in the skill list.

## How to use it

| Method | Codex | Claude Code |
|---|---|---|
| Invoke by name | Start the message with `$human-doc-writing` | Type `/human-doc-writing` |
| Natural trigger | Just ask: "write a WeChat article", "revise this PRD" | Same |

Natural triggering depends on the agent and can miss; invoke by name when it matters.

A good request covers four things: **material** (facts, data, drafts, links), **reader** (boss, users, developers, general readers), **purpose** (publish, review meeting, repo homepage), and **limits** (length, what to keep, what not to write). You can leave the voice to the skill. When the request is clear it writes directly; when material is clearly missing it asks one or two key questions first.

### Examples

Examples use Codex syntax; in Claude Code replace `$human-doc-writing` with `/human-doc-writing`. Prompts are in Chinese because the skill writes Chinese. `***` is a placeholder for your own product, feature, or tool name. The Chinese README explains, step by step, what the skill does with each prompt.

| Scenario | Prompt |
|---|---|
| WeChat article | `$human-doc-writing` 这是我用 *** 搭笔记系统的过程记录。写一篇公众号给刚开始折腾笔记工具的人看，1500 字左右，要有踩坑经历，别写成教程。 |
| PRD | `$human-doc-writing` 根据这份会议纪要写 PRD：*** 页面加一个 *** 功能。读者是开发和测试，写清范围、交互规则、异常和验收标准，没定的列成待确认。 |
| Business review (new in 2.2.0) | `$human-doc-writing` 这是 Q3 的指标表和项目清单，写季度复盘给部门负责人看。没达标的指标和失败的实验也要写。 |
| README | `$human-doc-writing` 给这个仓库写 README，让第一次来的开发者 30 秒内知道它是干什么的、怎么装、怎么跑最小例子。 |
| Release notes | `$human-doc-writing` 根据 v1.3.0 到 v1.4.0 的提交记录写 Release Notes，只写用户看得到的变化，不兼容改动单独列升级步骤。 |
| Tutorial | `$human-doc-writing` 写一篇教程：怎么在 Mac 上配置 ***。读者没用过命令行，每步写清做完应该看到什么、出错怎么办。 |
| Edit one paragraph | `$human-doc-writing` 只改第二段，让第一次接触这个产品的人能读懂，其他段落不动。 |
| Remove AI tone | `$human-doc-writing` 这篇是 AI 写的初稿，读起来很假，帮我去掉 AI 腔，意思不变。 |
| Learn a style | `$human-doc-writing` 学习这篇人物稿怎样选细节、安排节奏，保存为 narrative 类型下的 warm-observation 画像。 |

What it does not do: full fiction or scripts; inventing data, features, real people's words, or user reviews; UI microcopy (buttons, errors), which should follow your product's UI copy guidelines.

## Style library and self-improvement

The Chinese README has the full walkthrough, including the same material written in four voices (explainer, commentary, narrative, essay) and a before/after de-AI example. In short:

| Kind | Content | Path (inside the skill directory) |
|---|---|---|
| Built-in recipes | 10 genre cards, style selection, craft notes, story structure, AI-tone table | `references/` |
| Your style profiles | Writing choices learned from your samples; several per genre | `user/portraits/<genre>/<name>.md` |
| Your anti-patterns | Writing you dislike, with better alternatives | `user/anti-patterns/<genre>/<name>.md` |
| Your preferences | Cross-genre rules you asked it to remember | `user/preferences.md` |
| Your voice samples | A few paragraphs you wrote yourself, for calibrating voice | `user/voice-samples.md` |
| History | Backups made before any profile is replaced or removed | `user/history/` |

The skill directory is `~/.claude/skills/human-doc-writing/` for Claude Code and `~/.codex/skills/human-doc-writing/` for Codex. Personal files under `user/` are git-ignored and never shipped. Keep `user/` when upgrading.

Self-improvement loop: it writes with your current profiles, you give feedback, it distills the feedback into "choice → effect on the reader → when it applies", saves it (good writing to a profile, bad writing to an anti-pattern, cross-genre rules to preferences), and uses it automatically next time. Style profiles are saved only when you explicitly say "learn" or "remember". Small writing habits (ordering, presentation, banned wording) are learned automatically from your feedback since 3.0.0: tried once, enabled after you approve, and revocable one by one. It is a recursive self-improvement (RSI) loop with guardrails.

## What's new in 3.0.0

| Addition | What it does |
|---|---|
| Director + recipe library | `SKILL.md` only runs the workflow. How to write lives in the [library index](human-doc-writing/references/README.md): three lookup tables for genre recipes, structure and presentation, and delivery targets |
| Pre-writing alignment | Vague request: it asks up to 3 multiple-choice questions. Clear request: it shows a one-screen confirmation card (its understanding, recipe choices, outline, missing material) and writes after you say OK. No recipe for this kind of piece: it researches well-regarded examples online and builds a provisional recipe first. Say "just write it" to skip |
| Presentation rules | When to use tables, steps, lists, diagrams, or HTML. Headings must say what the section covers, one bolded key sentence per section, quoted speech in blockquotes, clean list items |
| Delivery recipes | Local Markdown and Lark/Feishu docs: how to write, read back, and verify |
| Automatic learning | You correct a piece of writing once; the next similar draft tries it once; it is enabled only after you approve ("good", "ok" count); three approvals make it durable; "undo that one" revokes a single rule. Only ordering, presentation, and banned wording are learned. Facts, numbers, and business rules never carry over. Records stay on your machine in `user/学习记录/` |
| Tighter dramatization | In creative pieces it may add only your own feelings and thoughts, never details of what happened, and lists every addition for you to confirm |

Behavior change when upgrading: new pieces and major rewrites now start with a confirmation card.

## What's new in 2.2.0

| Addition | What it does | Applies to |
|---|---|---|
| [Structure and checks](human-doc-writing/references/story-structure.md) | One-sentence spine before writing; paragraphs connect by "but" or "so", never "and then"; five checks after the first draft | Articles, commentary, social posts, video scripts |
| [Business review genre](human-doc-writing/references/types/business-review.md) | Headline results first, metrics with baselines, status separated, failures reported, next-period goals verifiable | QBRs, quarterly/annual reviews |
| Plausible dramatization (see [material gate](human-doc-writing/references/material-gate.md)) | Creative pieces may add plausible personal details and feelings, flagged for the user to confirm; never data, features, real people's actions, titles, or reviews | Articles, scripts, social posts; not PRDs or tutorials |
| AI-tone rule #22 | No "let me start with the conclusion" announcements; the linter flags them too | All genres |

The 2.1.0 AI-tone table, mandatory de-AI pass, and optional voice samples remain.

## How the skill approaches writing

### Genre and publishing platform are separate choices

The skill first considers what the reader needs to understand, feel, or accomplish, then chooses how to express it. WeChat, Xiaohongshu, Zhihu, and blogs provide a reading context; they do not prescribe one voice.

Ten substantive genres are included:

| Genre | Focus |
|---|---|
| Explainer | Concepts, relationships, examples, and conditions |
| Product documentation | Purpose, capability boundaries, and getting started |
| Tutorial | Prerequisites, steps, signs of success, and troubleshooting |
| PRD | Goals, scope, behavior, and acceptance criteria |
| Business review | Results with baselines, what fell short, verifiable next goals |
| GitHub README | Project purpose, a short path to use, and limitations |
| GitHub release | User-visible changes, compatibility, and upgrade steps |
| Commentary | Judgment, evidence, tradeoffs, and limits |
| Factual narrative | Sourced people, actions, relationships, and change |
| Essay | Concrete observations, associations, rhythm, and resonance |

The essential requirements of each genre always apply. For example, a tutorial must still explain how to recognize success when a personal profile is in use. Full novels, fictional stories, dialogue, and scripts are outside this skill's default creative scope.

### Voice follows the piece

The writing guidance covers observation, the author's position, the order in which material is revealed, emphasis, narrative distance, and sentence rhythm. An explanation can be clear and patient, a character sketch warm and attentive, and a commentary pointed but measured.

Questions, metaphor, parallelism, repetition, pauses, and callbacks may all be used when they contribute. The skill checks their purpose and accuracy rather than treating a punctuation mark or sentence pattern as inherently AI-like. Literary expression remains bounded by the material: it cannot invent thoughts, dialogue, or scene details for real people.

When the request is clear, writing starts directly, without a routine confirmation card or style menu. A local edit covers only the requested passage and its connections, preserving text outside the requested change.

### Edit from the reader's position

Editing protects effective observations, voice, and expression before repairing gaps in understanding, unsupported claims, redundant passages, or excessive rhetoric. Revisions address specific problems, without a fixed number of review passes. A paragraph may support understanding, narrative, feeling, or a useful reading pause; it need not introduce a new fact every time.

## Writing, revision, and profile learning

Provide the material, audience, purpose, and necessary constraints. You can leave ordinary voice choices to the skill.

**Make a local edit:**

```text
$human-doc-writing
Revise only the second paragraph so a first-time reader can understand it.
Keep all other text and do not add capabilities absent from the draft.
```

**Borrow a style for this task only:**

```text
$human-doc-writing
Analyze this essay's narrative distance and pacing. Use those choices for
this revision only; do not save a profile.
```

**Save a particular approach:**

```text
$human-doc-writing
Learn how this character sketch selects details and controls pacing.
Save it as warm-observation under narrative. Keep existing profiles and
do not replace the default.
```

One complete, readable sample can establish a profile. Profiles record “creative choice → reader effect → conditions for use.” They do not transfer the original author's identity, experiences, opinions, or distinctive sentences into a new piece. Analysis and one-time references stay local to the task; persistent preferences are saved only when explicitly requested.

Multiple named profiles can coexist within a genre, with the closest match selected for each task. Legacy platform profiles and default profiles remain readable, but apply only when their declared genre, purpose, and occasion match. Current instructions take precedence; a single piece of feedback does not become a rule for all writing.

From the installed skill directory, you can also inspect profiles:

```bash
python3 scripts/portrait_store.py list
python3 scripts/portrait_store.py show --type narrative --name warm-observation
```

The second command assumes that profile has been saved. Named profiles live at `user/portraits/<type_id>/<name>.md`; negative profiles live at `user/anti-patterns/<type_id>/<name>.md`. Legacy default paths remain supported. A backup is kept before a profile is replaced or removed. See [profile learning](human-doc-writing/references/portrait-ingestion.md) for details.

## What the checkers do

From the skill directory, check a complete Markdown or plain-text draft with:

```bash
python3 scripts/lint_ai_style.py /absolute/path/article.md --strict
```

`--strict` returns failure only for internal process annotations left in the text or an unmet, explicitly configured minimum Chinese-character count. Add `--min-han N` when such a minimum applies. `universal`, `social-longform`, and `wechat-longform` remain available as compatible advisory profiles. Style warnings do not block delivery and need not be reduced to zero.

`compare_draft_shapes.py` can flag potentially shared structures across drafts, and `de_ai_diff.py` can show how much text changed. Matching paragraph counts and rewrite percentages do not measure writing quality. Passing a script does not establish factual accuracy, natural voice, or literary merit.

**Behavior change for automated workflows:** legacy command-line options remain compatible, but style matches and batch-structure warnings no longer make `--strict` fail. Workflows that used those failures to reject drafts need adjustment. Decisions to revise should follow reader understanding, genre requirements, and the actual effect of the writing.

## Upgrade from an earlier version

**Back up the entire old skill and preserve its complete `user/` directory.**

1. Copy the current `human-doc-writing` directory to a backup location outside the directories searched for skills. Keep this complete copy for recovery.
2. Download and extract the latest package from [Releases](https://github.com/AKin-lvyifang/human-doc-writing/releases) (verify with `SHA256SUMS.txt` when provided), or clone the `main` branch.
3. Open its `human-doc-writing/` subdirectory and replace all public files and directories in the old skill, including `SKILL.md`, `VERSION`, `references/`, `scripts/`, `agents/`, and `tests/`. The sole exception is the complete existing `user/`, including preferences, profiles, the index, and history. Do not overwrite it with the package's user directory.
4. Start a new session, confirm that the skill is available, and check that your existing profiles can still be listed.

The installer does not perform in-place upgrades. The public package includes no active personal profiles. Without a profile, the skill uses genre cards and general writing guidance directly.

## Further reading

- [Complete skill instructions](human-doc-writing/SKILL.md)
- [Genre and platform routing](human-doc-writing/references/type-router.md)
- [Voice selection](human-doc-writing/references/style-selection.md) and [writing craft](human-doc-writing/references/writing-craft.md)
- [Profile template](templates/portrait-template.md) and [profile example](templates/portrait-example.md)
- [Brief clarification when needed](templates/brief-template.md)

The [historical evaluation notes](docs/evaluation.md) and [paired historical samples](examples/evaluation/README.md) document experiments and corrections in earlier versions. Those scores, drafts, and checks are evidence about old versions. They do not establish the writing quality of 2.x or show that it is better for every subject.

## Origin and license

The project's material checks, author position, social-prose drafting, sentence and paragraph rhythm, and parts of the checker design incorporate and adapt [KKKKhazix/human-writing](https://github.com/KKKKhazix/human-writing) 1.1.0, using commit `4fda173f3fef7fb808f3eba991eeb2528ea4b189` as the reference baseline. The current version builds on that work with separate genre and voice choices, literary expression, and reader-oriented editing.

Some guidance on natural Chinese phrasing, sufficient explanation in the body, evidence for title claims, and optional structural checks is adapted from [oil-oil/oil-tone](https://github.com/oil-oil/oil-tone), using commit `39cbf92f76c90b7bb27a5b5d4ed88a1fc5fa31f6` as the reference baseline. These methods are integrated into the existing drafting and editing workflow and selected by genre. See the [oil-tone origin notice](human-doc-writing/references/oil-tone-origin.md) for attribution, scope, and the full MIT license.

This is an independent derivative project, not an official upstream release. It does not require imitation of the original author's fixed persona or voice. The project uses the [MIT License](LICENSE); upstream attribution and license text are retained in [NOTICE.md](NOTICE.md) and [the origin and license notice](human-doc-writing/references/human-writing-origin.md).
