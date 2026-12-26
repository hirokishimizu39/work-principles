# cloud/ — Cloud で動く AI の設定

最終更新：2026-12-26

原則ではなく、設定の置き場。ここを直して main に入れると、次に始めた Cloud のセッションから新しい決まりで動く（届くまで最大5分）。

| ファイル | 中身 | 読む・走らせる物 |
|---|---|---|
| `AGENTS.md` | Cloud で作業する AI の決まりのうち、毎回要る物だけ。9,000字までにする | どの AI も、始める時 |
| `merge.md` | PR を作ったセッションが、マージまで持つ時の手順 | 依頼文に「マージまで持つ」とある時だけ |
| `html-report.md` | 本人に見せる HTML の作り方と送り方 | 依頼文に「本人に見せる HTML」とある時だけ |
| `start.sh` | 決まりを AI に渡し、終わった知らせを置く | Claude の SessionStart hook |
| `notify-orca.sh` | 終わったことを Orca に知らせる | Claude の Stop hook |
| `setup-claude.sh` | Claude Cloud の Setup script に貼る文 | 環境を作る時に一度だけ |
| `setup-codex.sh` | Codex Cloud の Install script に足す文 | 環境を作る時に一度だけ |

- 公開リポジトリなので、メールアドレス・URL の値・鍵・社内の事情は書かない。次の物は環境変数に入れる。
  - `ORCA_WEBHOOK_URL`：終わった知らせの送り先
  - `GIT_AUTHOR_NAME`・`GIT_AUTHOR_EMAIL`・`GIT_COMMITTER_NAME`・`GIT_COMMITTER_EMAIL`：コミットの作者
- 許可するドメインに、`ORCA_WEBHOOK_URL` の送り先を足す（無いと、作業は進むが終わった知らせが届かない）。Codex Cloud では `raw.githubusercontent.com` も足す。
- `start.sh` と `notify-orca.sh` は、main に入れると次のセッションでそのまま走る。直す時は特によく見る。
