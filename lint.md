# lint で守っていること

最終更新：2026-11-29

仕事の憲法「3. 品質を一定に保つ仕組み」の、いちばん強い段（決定論的な仕組み）の中身。
文章で書く代わりに、ESLint で毎回止める決まりを並べる。TypeScript と React（Next.js）のプロダクトを作る時に、ふだん入れている設定。設定ファイルそのものは各プロダクトのリポジトリに置き、ここは人が読むための一覧。

---

## 型と書き方

- `any` を使わない（`@typescript-eslint/no-explicit-any`）
- 使っていない変数・引数を残さない。わざと使わないものは `_` で始める（`@typescript-eslint/no-unused-vars`）
- 型だけの import は `import type` で書く（`@typescript-eslint/consistent-type-imports`）
- 書式は Prettier に任せ、ESLint では書式を見ない（`eslint-config-prettier`）

## レイヤーの依存

`no-restricted-imports` で、内側の層が外側を知らないようにする。

- domain は React・Next.js・infrastructure・application・画面を import しない
- application は React・Next.js・infrastructure・画面を import しない
- infrastructure は画面を import しない
- 画面のコンポーネントは infrastructure を直接 import しない。依存を組み立てる入口（API の口・page・layout）だけは例外

## 見た目と言葉の一貫性

`no-restricted-syntax` で、トークンと文言ファイルを通らない書き方を止める。

- 色を `#...` や `rgba(...)` で直に書かない。意味の名前が付いたトークンを使う
- 文字の大きさを `px` や `rem` で直に書かない。文字の大きさのトークンを使う
- 画面に日本語を直に書かない。文言ファイルを通す

## 安全

- 生の HTML を差し込まない（`react/no-danger`）
- `eslint-plugin-security` の検出を有効にする
- API の口では `console.error` に生のエラーを渡さない。本文や個人情報がログに漏れないよう、決まった関数でエラーの種類と文面だけを残す
- 画面側のコードで生の `fetch` を使わない。決まった API クライアントを通す
- SQL は型付きで検査する（`@ts-safeql/eslint-plugin`）

## 名前

- ファイル名の付け方を決め、外れたら止める（`eslint-plugin-check-file`）

## プロダクト固有の落とし穴

バグを一度出した書き方は、lint で二度と書けないようにする。

- 例：「今日」の日付を、サーバの時刻帯のまま取らない。利用者の時刻帯から決める関数を通す

---

## lint で止められないこと

lint は呼び出し名の一致しか見ないので、別名で import した場合や、関数を値として渡した場合はすり抜ける。すり抜け方は設定ファイルのコメントに書き、そこはレビューで見る。
