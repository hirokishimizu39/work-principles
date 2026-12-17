---
name: adr
description: Architecture Decision Record (ADR) を作成・更新するときに必ず使用する。最新情報を WebSearch で調査し、参照日付き Sources セクション・可逆性・見直し日を含む構造化された ADR を執筆する。MUST be invoked when creating or modifying any file under `docs/adr/` (excluding the template).
---

# ADR 執筆スキル

Architecture Decision Record を作成するワークフロー。
意思決定の根拠を出典付きで記録し、将来の見直しに耐える ADR を書く。

## ワークフロー

### Step 0: 準備

1. プロジェクトに `docs/adr/` があるか確認する
   - あれば既存テンプレート（`000-template.md`）を読み込む
   - なければ `docs/adr/` を作成し、下記テンプレートを使用する
2. 既存 ADR ファイルの最大番号を検出し、次の番号を採番する
3. ブランチ名: `docs/adr-NNN-短い説明`

### Step 1: Context と Sources の調査

1. ユーザーから決定の背景をヒアリングする
2. **Sources を必ず収集する（鮮度 MUST）** — 以下を確認:
   - 公式ドキュメント・リリースノート
   - ベンチマーク結果・パフォーマンス計測
   - GitHub Issue / RFC / Discussion
   - ブログ記事・技術書（信頼性を明記）
3. **WebSearch を最低 1 回実行する**（`skip` しない）。クエリには **現在年（例: "2026"）** を必ず含めて最新の変更を検出する
   - 例: `"gemini api free tier rate limit 2026"` / `"next.js 15 app router stable 2026"`
   - 学習データは cutoff があり、価格・quota・API 仕様は頻繁に変わる前提で調査する
4. WebFetch で公式 URL の本文を直接取得し、**取得日時**をメモに残す（Sources 内に年月を書く）
5. **鮮度チェック**: ソースが 12 ヶ月以上前の場合、最新情報で上書きされていないか **必ず再検索** する
   - 特に料金・quota・サポート期限・deprecation は短命
   - 再検索で差分があれば、古いソースは却下して最新を採用する
6. 出典が見つからない場合は「チーム内議論」「実測値」等、根拠の種別と日付を明記する

### Step 1.5: 自己チェック（Sources 不足は致命）

Step 2 に進む前に以下を自問する:

- [ ] **Sources が 1 件以上あるか？** 0 件なら ADR を書いてはいけない（決定根拠が不在）
- [ ] **最新年を含む検索を実行したか？**
- [ ] 価格・quota・deprecation に関わる決定で、**公式ソース（ベンダー/リポジトリ）に当たったか？**
- [ ] Rationale で使う主張のうち、Sources で裏付けできない数値・事実がないか？
  - 例:「○○ は公称 N RPD」「△△ は 6 月に廃止」— 全て Sources に番号付き出典を対応させる

いずれか NO なら、Sources 収集に戻る。

### Step 2: ADR 本文の執筆

以下の順序で各セクションを埋める:

1. **Status**: `Proposed`（HILP＝Human-in-the-loop、人のレビューでの承認後に `Accepted` へ変更）
2. **Date**: 作成日
3. **Scope**: 対象範囲と明示的な対象外を記載
4. **Context**: 意思決定を迫られている背景・課題
5. **Sources**: Step 1 で収集した出典を番号付きリストで記載
6. **Decision**: 採用する方針
7. **Rationale**: なぜこれが最善か。Sources の番号を参照して根拠を紐付ける
8. **Alternatives (WHY NOT)**: 却下した選択肢と理由
9. **Consequences**: Positive / Negative / Risks
10. **Reversibility**: Low / Medium / High と判定理由
11. **Review Date**: 再評価トリガー（期日 or イベント）。**各トリガーには検出点（誰が・いつ気づくか）を必ず併記する**。静的な文書はイベントを検出できないため、検出点を書けないトリガーは飾りになる:
    - カレンダー日付型 → 個別リマインダーは作らず、四半期の ADR 棚卸し（定期実行）に委ねる旨を書く
    - 依存イベント型（パッケージ major 更新・モデル変更・ベンダー仕様変更）→ 今は四半期の ADR 棚卸しが、本文に書かれた名前の変化を git の履歴で確かめる。ADR 側は grep で当たる名前（パッケージ名・モデル名）が本文に含まれることを確認する
      - TODO（予定）：イベントごとに気づく形にする。PR の差分で依存の宣言ファイル（package.json・lockfile・go.mod など）が変わったら、変わった名前で `docs/adr/` を grep し、当たった ADR を知らせる。更新 bot（Dependabot・Renovate など）や起動役（CI・エージェント基盤）には依らず、判定はスキルとスクリプトに置く
    - 発生回数しきい値型 → カウントは機能しない。「該当作業をする agent がその場で ADR を参照し、違和感があれば報告する」形に言い換える
12. **Implementation Notes**: 移行戦略・影響範囲・依存関係
13. **HILP Checkpoint**: レビュー待ち状態にする

### Step 3: HILP レビュー

1. ADR の内容をユーザーに提示する
2. フィードバックを反映する
3. 承認後、Status を `Accepted` に変更し、HILP チェックボックスを更新する

## テンプレート

```markdown
# ADR-NNN: [Title]

## Status

Proposed

## Date

YYYY-MM-DD

## HILP Checkpoint

- [ ] Human-in-the-loop review completed
- Reviewer:
- Approved date:

## Scope

- **対象**: ...
- **対象外**: ...

## Context

What is the issue that we're seeing that is motivating this decision or change?

## Sources

判断根拠となった出典を番号付きリストで記載する。

1. [タイトル](URL) — 要旨
2. [タイトル](URL) — 要旨

> 出典が URL でない場合（チーム議論、実測値等）は種別と日付を明記する。

## Decision

What is the change that we're proposing and/or doing?

## Rationale

Why is this the best option given the context?
Sources の番号（例: [1], [2]）を参照して根拠を紐付ける。

## Alternatives (WHY NOT)

### Alternative A: [Name]

- Description:
- WHY NOT: [Technical trade-off reason for rejection]

### Alternative B: [Name]

- Description:
- WHY NOT: [Technical trade-off reason for rejection]

## Consequences

### Positive

- ...

### Negative

- ...

### Risks

- ...

## Reversibility

[Low | Medium | High] — 判定理由を1行で記載。

- **Low**: 設定変更・フラグ切替のみで元に戻せる
- **Medium**: コード変更は必要だが、データ移行は不要
- **High**: DBスキーマ変更・データ移行・外部契約の変更が必要

## Review Date

[YYYY-MM-DD | イベント名] — いつ・何をトリガーに再評価するか。
**各トリガーに検出点を併記する**（例: 「drizzle-orm major 更新時（検出: 四半期 ADR 棚卸しで履歴を確認）」「期日 2027-08-18（検出: 四半期 ADR 棚卸し）」）。検出点の無いトリガーは書かない。

## Implementation Notes

- Migration strategy:
- Affected areas:
- Dependencies:
```

## Sources セクションの書き方ガイド

必須フォーマット: `[タイトル](URL) — 参照日 YYYY-MM-DD / 要旨`

参照日を必ず書く理由: URL 先は変わる。参照日があれば「この決定当時の事実」を後から検証できる。

| 出典の種類 | 記載例 |
|-----------|--------|
| 公式ドキュメント | `[Gemini API Free Tier](https://ai.google.dev/pricing) — 参照日 2026-04-23 / 2.5-flash は 250 RPD` |
| リリースノート | `[Next.js 15 Release](https://nextjs.org/blog/next-15) — 参照日 2026-04-23 / App Router 安定化` |
| GitHub Issue | `[vercel/next.js#12345](https://github.com/vercel/next.js/issues/12345) — 参照日 2026-04-23 / SSR hydration mismatch 報告` |
| ベンチマーク | `チーム内ベンチマーク (計測日 2026-03-15) — レスポンス時間 200ms → 80ms` |
| RFC / Proposal | `[TC39 Temporal Proposal](https://tc39.es/proposal-temporal/) — 参照日 2026-04-23 / Stage 3` |
| チーム内議論 | `チーム内議論 (2026-04-01) — Slack #architecture で合意` |

### アンチパターン

- ❌ `https://example.com/docs` だけ（参照日・要旨なし）
- ❌ 一次ソースでなく二次ブログのみで決定（料金・quota などは必ず公式に当たる）
- ❌ 12 ヶ月以上前のソースのみに依拠（最新で覆されていないか再検索必須）
- ❌ Rationale の数値・事実が Sources と対応していない（何番の出典が根拠か不明）

## Reversibility の判定基準

| レベル | 条件 | 例 |
|--------|------|-----|
| **Low** | 設定・フラグの変更のみ | ライブラリのバージョン戻し、feature flag OFF |
| **Medium** | コード変更が必要だがデータは無影響 | フレームワーク差し替え、API 設計変更 |
| **High** | データ移行・外部システム変更が必要 | DB スキーマ変更、外部 API 契約変更、認証方式変更 |
