## 開発時の原則：Cloud準備時の固定版をlocalで読む
<!-- constitution-local-sync cloud 2026-12-01 -->

人生の正本はGitHub `hirokishimizu39/hirokishimizu39` main README.md、仕事の正本は `hirokishimizu39/work-principles` main。localは参照用コピー。手編集しない。

- 開発・UIモック・設計の成果を作る前に行う。一般質問・翻訳・その場の文章修正には不要。
- Cloudは準備時のみネットがある前提。この環境では新作業開始時の外部main確認を行わず、準備スクリプトが明示的に取得した版を引き継ぐ。準備時点の版であり、作業開始時の最新版とは呼ばない。新しいmainが必要なら環境の準備をやり直す。通信失敗時に古い版へ自動fallbackしない。
- 最初に実toolで `$HOME/.local/share/work-principles/cloud-preparation.json` を読み、`task`・両SHA・`checked_at`・snapshotを確認する。未配置・改変・不整合なら成果生成を止める。
- 新しい独立した依頼・セッションに一意の作業ID（session IDと作業名、またはUUID）を決め、`python3 "$HOME/.local/share/work-principles/principles.py" begin --task "<今回ID>" --from-task "<準備JSONのtask>"` を実行する。同じ依頼の続きは同じID。固定default・日付だけのIDは使わない。出力のSHA・準備時刻・snapshotを記録し、引継ぎ時にも渡す。同作業中に版を変えない。
- 同じIDの `read --task "<今回ID>" life/README.md`、`work/AGENTS.md`を実toolで1本文ずつ全文読む。begin成功・一覧・リンクだけは読了ではない。省略時は残りまで読む。
- 画面・見た目・文言・HTMLモックは `work/frontend/AGENTS.md`、テーブル・API・ドメイン・外部サービスの設計は `work/backend/AGENTS.md`。両方必要なら両方読む。領域は内容で判断する。
- 開発時は `work/rules/security.md`、コードを書く時は `work/rules/coding.md` と `work/rules/commenting.md`、テストを書く時は `work/rules/testing.md`、commit/PR時は `work/rules/version-control.md`、必要時だけ `work/lint.md`。必要な全文が揃うまで成果を作らない。追加領域も固定snapshotから読む。
- 読取りはlocalのみ。未同期・欠落・改変・競合で止まったら明示する。認証・権限・ネットワーク拒否を迂回しない。既存cloneをreset/pullせず、projectのAGENTS.md/CLAUDE.mdの製品固有の設計・構成・build/testを保持する。
- Codex homeのスキルを実際に編集する時だけ `$HOME/.codex/skills/AGENTS.md` を読む。一般開発へスキル専用指示を持ち込まない。
