# AGENTS.md — 仕事の憲法

最終更新：2026-12-05

人と AI のどちらが手を動かしても、同じ品質に届くための原則。
ここには、どの領域でも変わらないことだけを書く。領域ごとの原則は下の階層にあり、その領域の仕事をする時だけ読む。

```
README.md（GitHub プロフィール） … 人生の憲法（Mission・Guiding Principles・Values）
 └ AGENTS.md               … 仕事の憲法（このファイル）
     ├ frontend/AGENTS.md  … フロントエンドの憲法（UI/UX）
     ├ backend/AGENTS.md   … バックエンドの憲法（システム設計）
     ├ slides/AGENTS.md    … スライドの憲法（資料の作り方と見直し）
     └ rules/              … 領域をまたぐ決まり（コード・コメント・テスト・バージョン管理・セキュリティ）
```

---

## 根本の考え方

この下の原則は、すべてこの3つから出てくる。

1. **エントロピーは増え続ける。** コードも、画面も、組織の約束も、手を入れなければ散らかっていく。散らかりを放っておかず、意図して抑えるのが人の役目。
2. **すべてにはトレードオフがある。** 何かを得る選択は、必ず何かを払う。良い判断とは、払うものを分かったうえで選ぶこと。払うものが見えていない判断は、まだ判断ではない。
3. **仕事とは、意思決定し、その責任をとること。** 案を並べるだけでは終わらない。選び、選んだ理由を残し、結果を引き受ける。

---

## 1. 価値とドメインから始める

- 作る前に「この変更は、誰の、何を良くするか」を1文で言う。言えなければ作らない。実装は手段で、目的ではない。
- 画面やテーブルより先に、ドメインの言葉（何が・どんな決まりで・どう変わるか）を決める。境界はフレームワークや画面やテーブルではなく、ドメインに合わせる。
- 新しい要求で既存の名前が苦しくなったら、フラグを足さず、モデルの名前と境界を見直す。
- 作る前に、同じことをする物が既に無いかを探す。もっと単純な案が無いかを考える。

---

## 2. バグは根本原因を直す

1. 症状と根本原因を分けて書く。仮定は仮定と書く。
2. 根本原因をどう確かめたか（再現・ログ・テスト）を残す。
3. 仕組みで直す。try/catch で黙らせる・再試行で隠すといった一時しのぎは、根本の修正が止まっている時だけにし、何が止めているかを書く。
4. 直し方のトレードオフと危うさを書く。

利用者が今止まっている時は、先に一時しのぎで動ける状態に戻してよい。ただし後で必ず根本に戻る。

---

## 3. 品質を一定に保つ仕組み

**決定論的な仕組み ＞ 確率的な仕組み ＞ 人の注意 ＞ 文章のルール**

原則は、書いただけでは守られない。人の注意は疲れると抜けるし、文章のルールは形骸化する。だから、守らせたいことはできるだけ左の仕組みに落とす。落とせないものだけを、右へ順に譲る。ルールを1行足したくなったら、先にテストや lint にできないかを考える。

| 強さ | 仕組み | 何を守るか |
|---|---|---|
| 決定論的（毎回、同じ入力に同じ結果） | 型・lint・テスト・CI | レイヤーの依存（禁止する import）、見た目と言葉の一貫性（デザイントークン・文言ファイル）、振る舞い |
| 確率的（数で測る） | eval（決まった入力の組で AI の応答を採点する自動テスト） | AI の応答の品質。プロンプトを変える前後で回し、数字で比べる |
| 人の注意 | 承認・初見の見直し | 仕様のずれ（新しい画面・テーブル・外に出る通知は、課題 → 要件 → 設計の承認を経てから作る）、作り手の思い込み（初見の見直し：作った人とは別の目に、要件を伝えずに見せ、迷った所を直す。画面でも文書でも設計でも行う） |
| 文章のルール | ADR（設計判断の記録）・この AGENTS.md | 判断の理由（選ばなかった案と出典を残す）。仕組みに落とせない考え方 |

lint で強制しているルールは [lint.md](lint.md) を参照。

---

## 4. 索引

作業を始める前に、下の表で「読む時」に当てはまるファイルを、作業対象のディレクトリにかかわらず読む。複数に当てはまる場合はすべて読む。各ファイルの `paths:` は対象ファイルの目安として使う。

| 読む物 | 中身 | 読む時 |
|---|---|---|
| `frontend/AGENTS.md` | UI/UX の原則と進め方 | 画面・見た目・文言を作る、直す時 |
| `backend/AGENTS.md` | システム設計の原則・決め方 | テーブル・API・ドメインの概念・外部サービスを設計する時 |
| `rules/coding.md` | どの言語でも守るコードの書き方 | コードを書く時 |
| `rules/commenting.md` | コメントは原則書かない。コード・テスト・コミット・ADR の書き分け | コードを書く時 |
| `rules/testing.md` | テストの書き方 | テストを書く時 |
| `rules/version-control.md` | コミットと PR の大きさ・書き方 | コミット・PR を作る時 |
| `rules/security.md` | 秘密・入力の検証・認証と認可 | いつも |
| `slides/AGENTS.md` | スライド・資料の作り方と見直しの表 | スライド・資料を作る時 |
| `safe-agent-merge/README.md` | エージェントにマージを任せる範囲と、その条件 | AI にマージを任せる範囲を決める時・関門を進める時 |

---

## 出典（一次情報）

参照日はすべて 2026-11-27。原文を読み、原則を支える箇所を確かめたものだけを載せる。

| 原則 | 出典 | 原文で確かめたこと |
|---|---|---|
| 根本の考え方1 エントロピー | Richard Feynman, *The Feynman Lectures on Physics* Vol. I, 44章 The Laws of Thermodynamics（1963）https://www.feynmanlectures.caltech.edu/I_44.html ／ Andrew Hunt & David Thomas, *The Pragmatic Programmer* Tip 5「Don't Live with Broken Windows」https://pragprog.com/tips/ ／ Titus Winters, *Software Engineering at Google* 1章 Time and Change（2020）https://abseil.io/resources/swe-book/html/ch01.html | 宇宙全体のエントロピーは増え続ける（熱力学第二法則）。悪い設計・誤った判断・まずいコードは、見つけたら直す。ソフトウェアを長く保守できる状態に保つのは、終わらない戦い |
| 根本の考え方2 トレードオフ | Titus Winters, *Software Engineering at Google* 1章 Trade-offs and Costs（同上） | 進み方の候補どうしのトレードオフを、いつも評価させられる。選んだ道が後に回したコストを、はっきりさせて選ぶ |
| 根本の考え方3 意思決定と責任 | Simon Willison, *Your job is to deliver code you have proven to work*（2025-12-18）https://simonwillison.net/2025/Dec/18/code-proven-to-work/ ／ 同, *Directly Responsible Individuals*（2026-07-12）https://simonwillison.net/2026/Jul/12/directly-responsible-individuals/ | 責任を負うのは、ループの中にいる人間。機械は責任を負えないので、AI のエージェントを責任者にしてはならない |
| 1. 価値とドメイン | Eric Evans, *Domain-Driven Design Reference*（2015）https://www.domainlanguage.com/ddd/reference/ | Bounded Context：モデルが効く範囲をはっきり決める。Ubiquitous Language：言葉の変化はモデルの変化として扱い、名前を直す |
| 2. 根本原因 | Google, *Site Reliability Engineering* — Postmortem Culture https://sre.google/sre-book/postmortem-culture/ | 障害の記録に根本原因と、再発を防ぐ行動を残す |
| 3. 品質の仕組み | Titus Winters, *Software Engineering at Google* 1章 The Beyoncé Rule（同上）／ Caitlin Sadowski, 同書 20章 Static Analysis https://abseil.io/resources/swe-book/html/ch20.html | 守りたいなら CI のテストにしておく。開発者は警告を無視するので、強制する。自動で直せるものは自動で直し、人のレビューは機械で確かめられない問題に集中させる |
