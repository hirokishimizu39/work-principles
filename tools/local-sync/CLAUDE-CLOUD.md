# Claude Code on the web の原則準備

`claude-bootstrap.py --cloud` はClaude専用の追加入口。既存のCodex用install/bootstrap/入口を変更しない。
別途渡すhash検証付きSetup scriptで、`principles.py`、このbootstrap、ENTRY-CLAUDE-CLOUDの3ファイルを取得して実行する。
ユーザーの `~/.claude/CLAUDE.md` に入口を追記し、既存の文は保持する。Macで実行しない。

環境準備のたびに公開rawのmainから10本文を2回取得し、一致した本文をlocalに固定する。
GitHub API/archiveはClaude Cloudでセッションに紐づくrepoへ限定されるため使わない。
版は取得時刻・各本文のSHA256・全体のcontent_hashで識別し、Git commit SHAとは呼ばない。
本文更新だけなら貼り直し不要。次の環境準備に新本文が入る。配布scriptは仕組みの3ファイルだけhash検証する。
仕組みの更新時だけ配布scriptを更新する。環境cache再利用時は準備自体が走らない点に注意する。
2回の本文が違えば停止するが、同一Git commitの原子的snapshotを保証する方式ではない。
checked_atは2回の取得を終えた時刻、prepared_atは環境への配置完了時刻。作業中は同snapshotを固定する。

Setup scriptは取得・準備失敗をclaude-preparation-error.txtに残し、通常はexit 0でセッションを開ける。
入口はエラーがあれば開発を止める。厳格に起動も止めたい場合は配布scriptのstrictをTrueにする。
本bootstrap単体は失敗時に0以外で終了するため、配布wrapperと組み合わせる。
認証情報、既存clone、製品コード、原則本文、hooksは変更しない。

公式の環境・許可ドメイン・GitHub proxy・setup/memoryの説明：
https://code.claude.com/docs/en/cloud-environments （参照 2026-12-01）
