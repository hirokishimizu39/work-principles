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
- 許可待ちで止まるので使わない：予約（trigger）の操作、claude-code-remote の道具、PR の購読、`~/.claude` の下への Bash、`rm`・`rmdir`・`pkill`。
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
- 最後の行には、頼まれたことを終えたら「【完了】」、終えられずに終わる時は「【止まった】」とだけ書く。終わった知らせが、この行で結果を決める。

- 確かめ用の行：みかん（確かめたら消す）

## 必要な時だけ読む

依頼文に次の言葉がある時だけ、その URL を `curl -fsSL --max-time 10` で全文読んで従う。

- 「マージまで持つ」：https://raw.githubusercontent.com/hirokishimizu39/work-principles/main/cloud/merge.md 。読めなければマージしない。
- 「本人に見せる HTML」：https://raw.githubusercontent.com/hirokishimizu39/work-principles/main/cloud/html-report.md 。読めなければ送らない。
