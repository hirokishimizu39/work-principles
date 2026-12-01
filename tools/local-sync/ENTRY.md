## 開発時の原則：開始時に同期し、作業内はlocalの版を固定する
<!-- constitution-local-sync 2026-12-01 -->

人生の正本は GitHub `hirokishimizu39/hirokishimizu39` の main `README.md`、仕事の正本は `hirokishimizu39/work-principles` の main。localは生成した参照用コピーで、手編集の別正本にしない。

- 開発・UIモック制作・設計を始める時、成果を作る前に同期する。単なる一般質問・翻訳・文章修正には同期も原則本文の読取りも不要。
- **単位は新しい作業**。会話内で同じ依頼を続ける時は同じ作業IDを使い、新しい独立した依頼・新セッションでは新IDを作る。Orca/providerのsession IDと短い作業名、またはUUIDを使い、固定の`default`や日付だけのIDを使い回さない。引継ぎ時はIDと版を渡す。
- 最初に `python3 "$HOME/.local/share/work-principles/principles.py" begin --task "<今回の一意な作業ID>"` を実行。出力の人生/仕事SHA・checked_at・snapshotを記録する。同じIDの再実行はlocalの検証だけで外部取得しない。新しい依頼は新IDでmainを更新確認し、その作業の版を固定する。
- 続いて `python3 "$HOME/.local/share/work-principles/principles.py" read --task "<同じID>" life/README.md` と、`work/AGENTS.md` を**実toolで全文読む**。これはglobal共通の仕事の原則への入口で、本文の自動注入ではない。リンク・beginの成功・一覧だけを読了に数えない。
- 依頼の内容で必要本文を選び、同じ`read`でlocal全文を読む。画面・見た目・文言・HTMLだけのモックは `work/frontend/AGENTS.md`。テーブル・API・ドメイン・外部サービスの設計（設計メモだけも含む）は `work/backend/AGENTS.md`。両方必要な時だけ両方読む。拡張子やpathsだけで判断しない。
- 開発では `work/rules/security.md`、コードを書く時は `work/rules/coding.md` と `work/rules/commenting.md`、テストを書く時は `work/rules/testing.md`、commit/PR作成時は `work/rules/version-control.md`、必要時のみ `work/lint.md`。必要本文を揃えるまで成果生成へ進まない。
- 1本文ずつ出力する。tool出力が省略されたら、その本文を分割して残りまで読む。全文を読んだ同じ本文は同じ作業中に再取得不要。追加領域が必要になっても同じsnapshotから読む。作業中の再同期や個別GitHub本文取得はしない。
- 未配置・同期失敗・ネットワーク/認証/権限拒否・dirty clone・競合・snapshot改変は明示し、未同期の作業では成果生成を止める。古いsnapshotを無言で最新版と呼ばず、勝手にofflineへfallbackしない。既に成功した作業IDはその同期時点の版で継続できる。dirtyを捨てたりresetしたり認証を迂回しない。`PRINCIPLES_HOME`で参照storeを変更可能。
- projectの`AGENTS.md`/`CLAUDE.md`は製品固有の設計・構成・build/test等を保持し、憲法だけで上書きしない。本人の原則を一般スキルの既定で置き換えない。システム制約・本人の明示指示・project契約を守り、矛盾は具体的に伝える。
- Claudeのglobal `@` importはこの入口のみを自動注入する。paths rulesは必要local本文への補助入口で、本文の自動注入・最新同期・全文読了の証明ではない。既存cloneは保持するが最新版の代わりにしない。
- Codex homeのスキルを実際に編集する時だけ `$HOME/.codex/skills/AGENTS.md` を読む。スキル専用Repository Guidelinesを製品開発・一般会話へ持ち込まない。

Cloud等の新環境は同梱`install.py`でユーザー配下へ入口とスクリプトを配置し、通常の既存GitHub認証を用意してから最初の開発作業で`begin`する。新サービス・hook・plugin・定期監視は不要。
