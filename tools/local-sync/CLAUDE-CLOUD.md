# Claude Code on the web の原則準備

`claude-bootstrap.py --cloud` はClaude専用の追加入口。既存のCodex用install/bootstrap/入口を変更しない。
別途渡すhash検証付きSetup scriptで、`principles.py`、このbootstrap、ENTRY-CLAUDE-CLOUD、claude-release.jsonを取得して実行する。
ユーザーの `~/.claude/CLAUDE.md` に入口を追記し、既存の文は保持する。Macで実行しない。

公開済みの固定SHAと本文hashをclaude-release.jsonに置き、公開raw URLだけで本文を取得する。
GitHub API/archiveはClaude Cloudでセッションに紐づくrepoへ限定されるため使わない。
この方式はmainの自動更新確認をせず、リリース時の版を使う。原則を更新する時はreleaseと配布スクリプトのhashを更新する。
checked_atはリリースのmain確認時刻、prepared_atは環境への配置時刻。作業開始時の最新版とは呼ばない。

Setup scriptは取得・準備失敗をclaude-preparation-error.txtに残し、通常はexit 0でセッションを開ける。
入口はエラーがあれば開発を止める。厳格に起動も止めたい場合は配布scriptのstrictをTrueにする。
本bootstrap単体は失敗時に0以外で終了するため、配布wrapperと組み合わせる。
認証情報、既存clone、製品コード、原則本文、hooksは変更しない。

公式の環境・許可ドメイン・GitHub proxy・setup/memoryの説明：
https://code.claude.com/docs/en/cloud-environments （参照 2026-12-01）
