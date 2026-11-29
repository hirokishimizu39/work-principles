---
paths:
  - "**/*.ts"
  - "**/*.tsx"
  - "**/*.js"
  - "**/*.jsx"
  - "**/*.go"
  - "**/*.py"
  - "**/*.java"
  - "**/*.rs"
  - "**/*.swift"
  - "**/*.kt"
  - "**/*.rb"
  - "**/*.php"
  - "**/*.c"
  - "**/*.cpp"
  - "**/*.h"
---

# コメント記述ガイドライン

## 原則

- コードが自明でないとき「なぜ」を書く
- 「何をしているか」はコード自体に語らせる

### 書き分け

同じことを2か所に書かない。どこに何を書くかは、次のとおり。

| 置き場 | 書くこと |
|---|---|
| コード | どうやるか |
| テスト | 何が起きるべきか |
| コミット | なぜ変えたか |
| コメント | なぜ他の案を選ばなかったか（今も生きている別の案だけ。昔の経緯はコミットへ） |

---

## コメントが必要な場面

### 1. ファイル／モジュールの先頭

役割・責務・主要コンポーネントとの関係を明記する。

```typescript
// user-repository.ts
// ユーザーの永続化を担当するリポジトリ層。
// UserService から呼び出され、DB アクセスを抽象化する。
```

```go
// Package authz provides role-based access control.
// It is consumed by the HTTP middleware layer to enforce
// permissions before handlers execute.
package authz
```

### 2. 公開 API・サービス・関数

目的、入出力、前提条件／事後条件、エラーの意味を記述する。

```typescript
/**
 * 指定期間の売上を集計して返す。
 *
 * @param from - 集計開始日（UTC、当日を含む）
 * @param to   - 集計終了日（UTC、当日を含む）
 * @returns 税込合計金額（円）
 * @throws {InvalidDateRangeError} from > to の場合
 */
export function calculateRevenue(from: Date, to: Date): number {
```

```go
// Authenticate verifies the token and returns the associated User.
// Returns ErrTokenExpired if the token has passed its TTL.
// Callers must check the error before using the returned User.
func Authenticate(token string) (*User, error) {
```

### 3. 複雑なロジックやアルゴリズム

方針、制約、他案を却下した理由（WHY NOT）を説明する。

```typescript
// スコア計算: 直近 7 日の行動に指数減衰重みを適用。
// WHY NOT 単純平均: 直近の行動をより重視する要件があり、
// 指数減衰のほうがユーザー体験のフィードバックが良好だった。
function calculateEngagementScore(actions: Action[]): number {
```

### 4. 横断的な関心事がある処理

セキュリティ、パフォーマンス、並行処理／非同期の前提、キャッシュ無効化など。

```typescript
// この Map はリクエストスコープ内でのみ使用されるためスレッドセーフ。
// WHY NOT グローバルキャッシュ: マルチテナント環境でテナント間のデータ漏洩を防ぐため。
const cache = new Map<string, UserProfile>();
```

```go
// mu guards balanceMap. All reads/writes to balanceMap must hold mu.
// WHY NOT sync.Map: Write frequency is high; RWMutex with manual
// locking outperforms sync.Map in write-heavy benchmarks.
var mu sync.RWMutex
```

### 5. 回避策・一時的なコード

`TODO(DEBT-YYYY-MM-DD)` 形式で理由と将来の移行方針を書く。

```typescript
// TODO(DEBT-2026-02-10): ライブラリ v3 が日付パース不具合を抱えているため手動変換。
// v4 リリース後に dayjs.parse() へ移行する。
const parsed = manualDateParse(raw);
```

```go
// TODO(DEBT-2026-02-10): upstream SDK does not expose batch API yet.
// Replace with sdk.BatchGet() once v2.0 ships.
func batchGetWorkaround(ids []string) ([]Item, error) {
```

---

## コメントが不要な場面

- **命名で意図が明確なコード** — `getUserById(id)` に「IDでユーザーを取得する」は不要
- **標準パターンの単純な適用** — `Array.map()` や `for range` の定型使用
- **型シグネチャで自明な入出力** — `func Add(a, b int) int` に説明は不要
- **テストコード** — テスト名が仕様を表現する（`it('returns 404 when user not found')`)
- **フレームワークの規約に従っただけのコード** — Next.js の `layout.tsx` や Go の `main()` など

---

## WHY NOT コメント（必須）

**目的：** 「どう実装するか」の判断（how）を説明する。「何を作るか」の要件（what）は説明しない。

### 判断基準

**WHY NOT を書く時：**
1. **普通でない選び方**：A が普通なのに B を使う
2. **トレードオフがある**：有効な選択肢が複数あり、それぞれ長所と短所がある
3. **自明でない**：経験のある開発者が「なぜ X にしないのか」と聞きたくなる

**WHY NOT を書かない時：**
1. **仕様どおりに実装している**：要件に従っただけ
2. **やり方が1つしかない**：現実的な別案が無い
3. **自明**：使っている依存のせいで、選択が明らかに決まる

### 書式

```typescript
// WHY NOT [別案]: [技術的なトレードオフ].
```

### 例

```typescript
// ✅ 良い例：「どう実装するか」の選択を説明している
// WHY NOT backend filter: Frontend already has data, avoids extra roundtrip.
const active = allGoals.filter(g => !g.archived);

// WHY NOT Promise.all(): fetchSettings needs user.id from fetchUser.
const user = await fetchUser();
const settings = await fetchSettings(user.id);

// ❌ 悪い例：「何を作るか」の要件を説明している
// WHY NOT show others' goals: Privacy spec requirement.
const myGoals = goals.filter(g => g.userId === currentUser.id);

// ❌ 悪い例：見れば分かることを書いている
// WHY NOT Promise.all(): Second call needs first call's result.
const user = await fetchUser();
const settings = await fetchSettings(user.id);

// ❌ 悪い例：実装の経緯を書いている（コミットログに書くこと）
// WHY NOT useState: Initially used useState but re-renders occurred
// on every keystroke, so switched to useRef.
const inputRef = useRef('');

// ❌ 悪い例：バグ修正の理由を書いている（昔のやり方は単に間違いで、有効な別案ではない）
// WHY NOT 直接の子のみ追跡: 孫を持つ場合に挿入位置がずれるバグがある。
insertPosition = findSubtreeEnd(parent);

// ❌ 悪い例：過去の実装の経緯を WHY NOT のふりをして書いている
// WHY NOT {top:0, bottom:0}+elastic: previous fixed-zero constraints made
// the dragger track the finger only at 15% (elastic factor).
dragConstraints={containerRef}
// → コメントごと消す。`dragConstraints={ref}` は「親の中に収める」ための
//   framer-motion の標準的な書き方で、過去のバグはコミットメッセージに書くこと。

// ✅ 良い例：一般的な技術上のトレードオフを説明している
// WHY NOT useState: useRef avoids re-renders for values that don't affect UI.
const inputRef = useRef('');
```

### よく当てはまる場面

- フロントエンドで処理するか、バックエンドで処理するか
- 同期か非同期か、順番に実行するか並列に実行するか
- 自作か、ライブラリか。そのまま使うか、抽象化を挟むか
- キャッシュ・検証・エラー処理を省いた時

### トレードオフの書き方

複数の案を比べる時は、長所（Pros）と短所（Cons）を書く。

```typescript
// Approach 1: Library (Recommended)
// Pros: Battle-tested, maintained
// Cons: Adds dependency
import { debounce } from 'lodash';

// Approach 2: Custom
// Pros: No dependency, lightweight
// Cons: Maintenance burden, edge case bugs
```

### コミット前の自己点検

1. 経験のある人が「なぜ [X] にしないのか」と聞きそうか → WHY NOT を書く
2. 別案を却下したか → WHY NOT を書く
3. 「標準」のやり方を使っていないか → WHY NOT を書く
