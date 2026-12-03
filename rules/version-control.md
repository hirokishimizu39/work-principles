# Version Control & Code Review

最終更新：2026-12-03

リポジトリに規約（`AGENTS.md`・skills・`docs/` のブランチやコミットの決まり）があればそちらを正本にし、この文書は規約の無い所だけに使う。

## Commit Rules (NON-NEGOTIABLE)
| Rule | Guideline |
|------|-----------|
| Size | ~100 lines (max 300) |
| Scope | One logical change |
| Test | "and" in message = split it |
| Format | `type: description` |

### Commit Types (Conventional Commits)

| Type | Definition | Examples |
|------|-----------|----------|
| `feat` | ユーザーに見える新機能の追加 | add streak risk warning, add i18n keys |
| `fix` | バグ修正 | fix null check in streak calculation |
| `perf` | パフォーマンス改善（動作は同じ） | optimize query with index, reduce bundle size |
| `refactor` | 動作を変えずにコード構造を変更 | extract logic to domain layer, move component to different module |
| `style` | コードフォーマットのみ（動作・構造に影響なし） | fix indentation, apply prettier |
| `docs` | ドキュメントのみの変更 | update README, add ADR |
| `test` | テストの追加・修正 | add unit tests for streak logic |
| `chore` | メンテナンス（不要コード削除、deps更新、設定変更） | remove unused settings, update dependencies |
| `ci` | CI/CD 設定の変更 | update GitHub Actions workflow |

**判断フロー:**
1. ユーザーに見える新しい動作？ → `feat`
2. バグを直した？ → `fix`
3. 速くなった？ → `perf`
4. コード構造を変えた（動作は同じ）？ → `refactor`
5. フォーマットだけ？ → `style`
6. 不要コード削除・deps・設定？ → `chore`
7. ドキュメント？ → `docs`
8. テスト？ → `test`
9. CI/CD？ → `ci`

## Commit Sequence (Layer by Layer)
1. Domain (model, repository interface)
2. Infrastructure (implementation)
3. Migration
4. Application (usecase, DTOs)
5. Presentation (endpoints)

## Anti-Patterns
- ❌ Multiple changes: `feat: Add user feature and fix seed data`
- ❌ Vague: `feat: Update code`
- ❌ Too large (1000+ lines): `feat: Add complete authentication system`
- ❌ `refactor: remove unused X` → ✅ `chore: remove unused X` （削除 = メンテナンス）
- ❌ `refactor: remove deprecated X` → ✅ `chore: remove deprecated X` （deprecated cleanup = メンテナンス）
- ❌ `feat: replace logo` → ✅ `chore: replace logo` （アセット差し替え ≠ 新機能）

## PR & Review
- Target: ≤300 lines, self-review before requesting
- [ ] Solves stated problem
- [ ] Tests pass + adequate coverage
- [ ] No structural defects / security vulnerabilities
- [ ] No comments except the allowed kinds (see rules/commenting.md)
- [ ] No debug logs/commented code
