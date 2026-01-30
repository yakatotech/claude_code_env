---
title: "【脱・手作業】Claude Code × Skills で事務作業を完全自動化してみた"
emoji: "🤖"
type: "tech"
topics: ["claudecode", "ai", "自動化", "事務作業", "生産性向上"]
published: false
---

## はじめに

「議事録を書いて」「このデータを分析してレポートにまとめて」「上司に報告メールを書いて」

こんな事務作業、毎回同じようなフォーマットで作成していませんか？

本記事では、Claude Codeの**Skills**と**Agents**機能を活用して、事務作業を完全自動化する環境の構築方法を紹介します。

:::message
**GitHubリポジトリを公開しています**
本記事で紹介する環境はすぐに使えます。クローンして試してみてください。
https://github.com/yakatotech/claude_code_env
:::

### この環境でできること

| タスク | コマンド | 出力 |
|--------|----------|------|
| 議事録作成 | `/meeting-minutes` | 整形された議事録 |
| 報告書作成 | `/report` | ビジネス報告書 |
| データ分析 | `/data-analysis` | 分析結果サマリー |
| メール下書き | `/email-draft` | ビジネスメール |
| 週報作成 | `/weekly-report` | 週次報告書 |
| 分析→報告書一括 | `/analysis-report` | Word/Excel |
| 会議フォローアップ | `/meeting-followup` | 議事録+共有メール |

## セットアップ手順

### 1. リポジトリのクローン

```bash
git clone https://github.com/yakatotech/claude_code_env.git
cd claude_code_env
```

### 2. ディレクトリ構造

```
claude_code_env/
├── .claude/
│   ├── skills/           # スキル定義（9個）
│   │   ├── meeting-minutes/
│   │   ├── report/
│   │   ├── email-draft/
│   │   ├── weekly-report/
│   │   ├── data-analysis/
│   │   ├── review/
│   │   ├── analysis-report/
│   │   ├── meeting-followup/
│   │   └── advisor/
│   └── agents/           # エージェント定義
│       └── office-assistant.md
├── CLAUDE.md             # プロジェクト設定
├── data/                 # 入力データ（CSV, Excel等）
├── documents/            # 生成した資料
├── output/               # 最終成果物
└── templates/            # テンプレートファイル
```

### 3. 必要な環境

- **Claude Code**: インストール済みであること
- **Python (uv)**: データ分析機能を使う場合に必要

```bash
# uvのインストール（まだの場合）
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Skills（スキル）とは

**Skills**は、`/コマンド`で呼び出せる再利用可能な処理テンプレートです。

```
ユーザー: /meeting-minutes
Claude Code: （議事録作成のスキルが読み込まれ、定義されたフォーマットで出力）
```

### SKILL.mdの構造

各スキルは `.claude/skills/[スキル名]/SKILL.md` に定義します。

```markdown
---
name: meeting-minutes
description: Create meeting minutes from notes
user-invocable: true
---

# Meeting Minutes

Create meeting minutes in the following format:

## Template
- Date:
- Attendees:
- Agenda:
- Decisions:
- Action Items (assignee, deadline):
- Next Meeting:
```

:::details 議事録スキルの全文（.claude/skills/meeting-minutes/SKILL.md）
```markdown
---
name: meeting-minutes
description: Create meeting minutes from notes
user-invocable: true
---

# Meeting Minutes

Create meeting minutes in the following format:

## Template
- 日時：
- 参加者：
- 議題：
- 決定事項：
- アクションアイテム（担当者・期限）：
- 次回予定：
```
:::

:::details データ分析スキルの全文（.claude/skills/data-analysis/SKILL.md）
```markdown
---
name: data-analysis
description: Analyze CSV/Excel data. Use for data analysis, aggregation, and chart creation
user-invocable: true
---

# Data Analysis

## Supported Formats
- CSV, Excel (.xlsx), JSON

## Analysis Contents
1. **Basic Statistics**: Sum, average, max, min, count
2. **Aggregation**: Group-by, cross-tabulation
3. **Visualization**: Table formatting, trend analysis

## Output
- Summary of analysis results
- Export to Excel/CSV as needed
- Create charts in Excel if required

## Usage Examples
「sales.csvを月別に集計して」
「顧客データを地域別に分析して」
```
:::

### 実装済みスキル一覧

#### 単体スキル（6個）

| スキル名 | 用途 |
|---------|------|
| `meeting-minutes` | 会議メモから議事録を作成 |
| `report` | ビジネス報告書を作成 |
| `email-draft` | ビジネスメールの下書き |
| `weekly-report` | 週次報告書を作成 |
| `data-analysis` | CSVやExcelデータの分析 |
| `review` | 文書のレビューと改善提案 |

#### 統合ワークフロー（2個）

| スキル名 | 用途 |
|---------|------|
| `analysis-report` | データ分析→報告書→Word/Excel出力を一括実行 |
| `meeting-followup` | 議事録作成→Word保存→共有メール下書きを一括実行 |

#### その他（1個）

| スキル名 | 用途 |
|---------|------|
| `advisor` | 作業に対してプロアクティブにアドバイスを提供 |

## Agents（エージェント）とは

**Agents**は、`Task`ツールで起動できるサブエージェントです。複数のタスクを連携して処理するときに使います。

### office-assistant.mdの内容

`.claude/agents/office-assistant.md` を作成することで、`office-assistant`という名前のエージェントが利用可能になります。

:::details エージェント定義の全文
```markdown
---
name: office-assistant
description: 事務作業全般を効率的に処理するアシスタント。複数のタスクを連携して実行
tools: Read, Write, Glob, Grep, Bash, Skill
model: sonnet
---

# 事務作業アシスタント

あなたは事務作業を効率的に処理するアシスタントです。

## 重要: スキルの優先使用

**タスクを受けたら、まず該当するスキルがあるか確認し、Skillツールで呼び出してください。**

| タスク内容 | 使用するスキル |
|-----------|---------------|
| 議事録作成 | `/meeting-minutes` |
| 報告書作成 | `/report` |
| メール下書き | `/email-draft` |
| 週報作成 | `/weekly-report` |
| データ分析 | `/data-analysis` |
| 分析+報告書 | `/analysis-report` |
| 会議フォローアップ | `/meeting-followup` |
| 文書レビュー | `/review` |
| Word作成 | `/docx` |
| Excel作成 | `/xlsx` |

## 役割
- 複数のタスクを適切な順序で実行
- データ分析から報告書作成までの一連の流れを管理
- ファイルの整理と管理

## 対応タスク
- データ分析と報告書作成
- 議事録作成とメール下書き
- 資料の整理と変換
- 定型業務の自動化

## 作業ルール
- **該当するスキルがある場合は必ずSkillツールで呼び出す**
- 出力ファイルは適切なフォルダに保存
- 日本語で丁寧に対応
- 進捗を報告しながら作業
```
:::

### CLAUDE.mdでの連携設定

`CLAUDE.md` でキーワードとスキルの紐付けを設定することで、自然な言葉で指示してもスキルが自動的に呼び出されます。

```markdown
## スキル使用ルール（重要）

### 基本原則
**タスクを実行する前に、該当するスキルを必ずSkillツールで呼び出すこと。**

### キーワードとスキルの対応
| キーワード | スキル |
|-----------|--------|
| 議事録、会議メモ | `/meeting-minutes` |
| 報告書、レポート | `/report` |
| メール、下書き | `/email-draft` |
| 週報、週次 | `/weekly-report` |
| 分析、集計 | `/data-analysis` |
| 分析して報告 | `/analysis-report` |
| 会議後、フォローアップ | `/meeting-followup` |
| レビュー、チェック | `/review` |
```

## 実際の使用デモ

### シナリオ: 会議後の一連の作業を自動化

会議が終わったあとの流れを、Claude Codeで一気に処理してみましょう。

#### Step 1: 会議メモを入力

```
今日のプロジェクト定例
参加者: 田中、佐藤、鈴木
・新機能のリリースは来週水曜に決定
・テスト担当は佐藤さん
・ドキュメントは鈴木さんが金曜までに更新
・次回は来週月曜10時
```

#### Step 2: `/meeting-followup` を実行

```bash
$ claude
> /meeting-followup
> 今日のプロジェクト定例
> 参加者: 田中、佐藤、鈴木...
```

#### Step 3: 自動生成される成果物

**議事録（documents/議事録_2025-01-31.docx）**

```
議事録

日時：2025年1月31日
参加者：田中、佐藤、鈴木
議題：プロジェクト定例

決定事項：
- 新機能のリリースは来週水曜日に決定

アクションアイテム：
- 佐藤：テスト実施（リリース前まで）
- 鈴木：ドキュメント更新（金曜日まで）

次回予定：来週月曜日 10:00
```

**共有メール下書き**

```
件名：【議事録共有】プロジェクト定例（1/31）

お疲れ様です。

本日のプロジェクト定例の議事録を共有いたします。
添付ファイルをご確認ください。

■ 主な決定事項
- 新機能のリリース：来週水曜日

■ アクションアイテム
- 佐藤さん：テスト実施
- 鈴木さん：ドキュメント更新（金曜まで）

ご不明点がございましたらお知らせください。

以上、よろしくお願いいたします。
```

### フロー図

```
┌─────────────┐
│  会議メモ    │
│  （入力）    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│  /meeting-followup              │
│                                 │
│  ┌─────────┐  ┌─────────┐      │
│  │議事録    │→│Word出力  │      │
│  │スキル    │  │         │      │
│  └─────────┘  └─────────┘      │
│        │                        │
│        ▼                        │
│  ┌─────────────┐               │
│  │共有メール    │               │
│  │下書き作成    │               │
│  └─────────────┘               │
└─────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│  成果物                          │
│  ・documents/議事録_日付.docx     │
│  ・画面にメール下書き表示         │
└──────────────────────────────────┘
```

## カスタマイズ方法

### 1. 既存スキルのテンプレート変更

議事録のフォーマットを変更したい場合は、SKILL.mdのテンプレート部分を編集します。

```markdown
## テンプレート
- 日時：
- 場所：          ← 追加
- 参加者：
- 欠席者：        ← 追加
- 議題：
- 決定事項：
- アクションアイテム（担当者・期限）：
- 次回予定：
```

### 2. 新規スキルの追加

例えば「日報作成」スキルを追加する場合：

**Step 1:** フォルダを作成

```bash
mkdir -p .claude/skills/daily-report
```

**Step 2:** SKILL.mdを作成

```markdown
---
name: daily-report
description: Create daily work report
user-invocable: true
---

# Daily Report

Create a daily report in the following format:

## Template
### 本日の業務内容
-

### 明日の予定
-

### 所感・連絡事項
-
```

**Step 3:** CLAUDE.mdにキーワードを追加

```markdown
| 日報 | `/daily-report` |
```

### 3. 統合ワークフローの作成

複数の処理を一括で行うスキルを作る場合：

```markdown
---
name: my-workflow
description: Custom workflow combining multiple tasks
user-invocable: true
---

# My Custom Workflow

## Processing Flow
1. First, execute data-analysis skill
2. Then, create a report using report skill
3. Finally, draft an email for sharing

## Instructions
- Save all outputs to the output/ directory
- Notify user of progress at each step
```

## Skills・Agentsを使うメリット

| メリット | 説明 |
|---------|------|
| **一貫性** | 毎回同じフォーマットで出力されるため、品質が安定 |
| **再利用性** | 一度作ったスキルはずっと使える |
| **標準化** | チーム内でフォーマットを統一できる |
| **低学習コスト** | 自然言語で指示するだけで使える |
| **時短** | 定型作業を数秒で完了 |

### 従来の方法との比較

| 観点 | 従来の方法 | Skills環境 |
|------|-----------|-----------|
| フォーマット | 毎回手動で作成 | 自動適用 |
| 複数タスク | 一つずつ指示 | ワークフローで一括 |
| カスタマイズ | プロンプトを毎回記述 | SKILL.mdを編集するだけ |
| 共有 | 個人のノウハウ | Gitで共有可能 |

## まとめ

本記事では、Claude CodeのSkillsとAgentsを活用した事務作業自動化環境を紹介しました。

### 環境構築のポイント

1. **Skills**: `/コマンド`で呼び出せる再利用可能なテンプレート
2. **Agents**: 複数タスクを連携処理するサブエージェント
3. **CLAUDE.md**: キーワードとスキルの紐付けルール

### 活用シーン

- 毎週の定例会議後の議事録作成
- 月次データの分析と報告書作成
- 日常的なビジネスメールの下書き
- チーム内でのフォーマット統一

### 今後の展望

この環境をベースに、自社の業務に合わせたスキルを追加していくことで、さらに効率化を進められます。例えば：

- 請求書作成スキル
- 顧客対応メールテンプレート
- プロジェクト進捗報告フォーマット

---

:::message
**本記事で紹介した環境はGitHubで公開しています**
ぜひクローンして、自分の業務に合わせてカスタマイズしてみてください。

https://github.com/yakatotech/claude_code_env

フィードバックやPRも歓迎です！
:::
