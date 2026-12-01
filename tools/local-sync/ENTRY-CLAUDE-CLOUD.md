## 開発時の原則：Claude Cloudで取得したmain本文をlocalで読む
<!-- constitution-local-sync claude-cloud 2026-12-01 -->

人生の正本は `hirokishimizu39/hirokishimizu39` main README、仕事の正本は `hirokishimizu39/work-principles` main。localは参照用で手編集しない。

- 開発・UIモック・設計の前に行う。一般質問・翻訳・その場の文章修正は不要。
- 最初に実toolで `$HOME/.local/share/work-principles/claude-preparation-error.txt` の有無を確認する。存在すれば内容を示し、原則の準備が未完了なので成果生成を止める。セッションが起動できたことを原則の準備成功と数えない。
- エラーが無ければ同じ場所の `claude-preparation.json` を実toolで読む。checked_at・prepared_at・content_hash・filesのSHA256・snapshot・taskを確認する。無い/不整合なら止める。
- 環境準備が実行されるたびに公開rawのmain本文を取得する。取得時刻と本文hashで版を識別し、Git commit SHAとは呼ばない。2回の取得で本文が違えば停止するが、同一commitの原子的取得を保証する方式ではない。環境cache再利用中は再取得しない。本文更新だけなら貼り直し不要で、次の準備に入る。仕組みのファイル更新時だけ配布スクリプトを更新する。進行中作業の版は変えない。
- 新しい作業/セッションに一意のID（session IDと短い作業名、またはUUID）を作り、`python3 "$HOME/.local/share/work-principles/principles.py" begin --task "<今回ID>" --from-task "<準備JSONのtask>"` を実行。本文hash・時刻・snapshotを記録し引継ぎにも渡す。同じ依頼の続きは同じID。default・日付だけのIDは使わない。
- 同じIDで `read --task "<今回ID>" life/README.md` と `work/AGENTS.md` を1本文ずつ実toolで全文読む。入口・一覧・begin成功・リンクは本文読了ではない。省略されたら残りまで読む。
- 画面・見た目・文言・HTMLモックは `work/frontend/AGENTS.md`、テーブル・API・ドメイン・外部サービス設計は `work/backend/AGENTS.md`。両方必要なら両方。内容で選ぶ。
- 開発時は `work/rules/security.md`、コードを書く時は `work/rules/coding.md` と `work/rules/commenting.md`、テストを書く時は `work/rules/testing.md`、commit/PR時は `work/rules/version-control.md`、必要時は `work/lint.md`。必要な全文が揃ってから成果を作る。
- readはlocalのみ。追加領域も同じsnapshotから読む。欠落・改変・未同期は明示して止め、古い版への自動fallback、権限/認証拒否の迂回、cloneのreset/pullをしない。製品固有のAGENTS/CLAUDEとbuild/test規約は保持する。
