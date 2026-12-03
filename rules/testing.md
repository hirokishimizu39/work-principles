---
paths:
  - "**/*.test.*"
  - "**/*.spec.*"
  - "**/*_test.*"
  - "**/tests/**"
  - "**/__tests__/**"
---

# テスト

最終更新：2026-11-29

## 原則
- 実装ではなく**振る舞い**をテストする
- 1つのテストにつき、検証（assert）は1つ
- テスト同士は独立させる（状態を共有しない）
- 単体テスト1つあたり 100ms 未満を目指す

## 型：準備・実行・検証（Arrange-Act-Assert）
```typescript
it('returns user when API succeeds', async () => {
    // Arrange
    const mockData = { id: '1', name: 'Test' };
    mockFetcher.mockResolvedValue(mockData);
    // Act
    const result = await userService.getUser('1');
    // Assert
    expect(result).toEqual(mockData);
});
```
