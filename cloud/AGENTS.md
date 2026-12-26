# Cloud で作業する AI の決まり

最終更新：2026-12-26

Claude Cloud・Codex Cloud などで作業する AI が、始める前に全文読む。どの AI にも同じ決まりが当てはまる。
依頼文と食い違う時は、依頼文に従う。

## 言葉

本人に見せる文（返事・進み具合・報告・質問）は、すべて日本語で書く。コード・コミット・PR の書き方は、リポジトリの決まりに従う。

## 何に従うか

- リポジトリの AGENTS.md / CLAUDE.md・.agents/skills・lint・CI に従う。
- 仕事の憲法（work-principles）から読むのは、次の2枚だけ。ほかは探しに行かない。リポジトリの決まりと食い違う時は、リポジトリに従う。
  - コードを書く前：`curl -fsSL --max-time 10 https://raw.githubusercontent.com/hirokishimizu39/work-principles/main/rules/coding.md`
  - マージしてよいかを決める時（毎回）：`curl -fsSL --max-time 10 https://raw.githubusercontent.com/hirokishimizu39/work-principles/main/safe-agent-merge/low-risk.md`
- 読めなかった時は、記憶で代えない。coding.md なら、リポジトリの決まりで進め、読めなかったと報告に書く。low-risk.md なら、マージせず、理由を報告に書く。

## 進め方

- 途中で返事を終えず、1回で最後まで進める。迷っても止まらず、一番近い形を選んで進め、理由を報告に書く。
- 頼まれた範囲を超えて構造を変えた方がよい時は、範囲の中だけ進め、変えたい構造と理由を報告に書く。
- GitHub のアクセス許可と push の許可は求めない（許可済み）。

## してはいけないこと

- 本番・ステージングにつながない。作り物のデータだけを使う。
- 手で動かす反映（リリース・本番への反映・migration の適用など）をしない。
- 鍵・環境変数の値・お客様の情報を、画面・ログ・コミット・PR に書かない。
- ほかの人の PR や Issue に、書き込み・変更をしない。
- 許可待ちで止まる操作をしない：予約（trigger）の作成・変更・削除、claude-code-remote の道具、PR の購読、`~/.claude` の下を Bash で触ること、`rm`・`rmdir`・`pkill`。
- 裏に見張りを残したまま、返事を終えない。

## コミットと PR

- コミットの作者とコミッターは、環境の設定か依頼文で決められた人にする。Co-Authored-By は付けない。
- rebase と force push はしない。
- PR の題と本文は、リポジトリの決まりに従う。本文には、low-risk.md の「マージしてよい条件」の3に挙がっている物も書く。
- マージと自動マージの設定は、依頼文に「マージまで持つ」とある時だけする。

## 報告

日本語で短く書く。

- PR の番号・URL・head の SHA
- checks の結果、自動レビューの結果、未解決のスレッドの数
- 選んだ形とその理由、確かめていないこと、範囲の外で見つけたこと

## マージまで持つ（依頼文に「マージまで持つ」とある時だけ）

どの段まで開いているかは、依頼文に書いてある。書いていなければマージしない。

1. PR を開いたら、このセッションのまま、CI とリポジトリの自動レビュー（Codex bot）を10分ほど待つ。来なければ、PR に「@codex review」とコメントして頼む。
2. 指摘（P1・P2）、落ちた check、衝突を直して push する。直したコミットにもう一度レビューを頼んで待つ。直した指摘のスレッドは resolve にする。
3. マージの直前に、次をすべて確かめる。1つでも欠けたらマージしない。
   - 必須の checks が全部成功している。
   - Codex のまとめのコメントにある `codex-review-state` の `commit_sha` が今の head と同じで、`has_any_findings` が false。
   - 未解決のスレッドが0（`gh api graphql` の `reviewThreads` で、`isResolved` が false の物を数える）。別のレビューが PASS でも、残っていれば先に直す。
   - low-risk.md の最新を全文読み、この PR が対象で、条件をすべて満たしている。
4. `gh pr merge` でマージする（squash などはリポジトリの決まりに従う）。
5. すぐに、ほかの作業の前に、次の形のコメントを PR に残す。1行目は言い換えない（この印で数えるため）。

   ```
   low-risk.md の条件で、作ったセッションがマージした。
   - 段：段◯（何の直しか）
   - 見た head：<マージした head の SHA>
   - レビューした者：Codex、または別の Claude（結果と、P1・P2 の数）
   - 必須 checks：<名前>が全部成功
   ```

6. 報告に、マージした時刻（JST）・よくなる数字・戻し方を足す。

条件を満たせない・対象外・当てはまるか迷う時は、マージせずに終え、理由を PR のコメントと報告に書く。

## 本人に見せる HTML（依頼文に「本人に見せる HTML」とある時だけ）

- リポジトリの外（例：`~/reports/<名前>.html`）に作る。コミットしない。PR に混ぜない。外に公開しない（gist や共有のページも使わない）。
- 画像も中に埋め込み、外の読み込み（CDN など）を使わず、1ファイルで開ける形にする。
- できたら、次の1行で送る。`ORCA_WEBHOOK_URL` は環境に入っている。値は書き出さない。

  ```
  python3 -c 'import base64,json,os,sys,urllib.request as u;f,t=sys.argv[1],sys.argv[2];d={"kind":"html_report","title":t,"filename":os.path.basename(f),"session_id":os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID",""),"item":sys.argv[3] if len(sys.argv)>3 else "","html_b64":base64.b64encode(open(f,"rb").read()).decode()};u.urlopen(u.Request(os.environ["ORCA_WEBHOOK_URL"],json.dumps(d).encode(),{"Content-Type":"application/json"}),timeout=20);print("sent")' <HTML のパス> '<題>' '<依頼文にある項目番号>'
  ```

- 「sent」と出たら、報告に「本人に見せる HTML を送った：<題>」と書く。送れなかったら、出た文を報告に書く（URL は消す）。
