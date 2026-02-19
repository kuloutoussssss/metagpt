# E2E 测试文档

## 概述

使用 Playwright 进行端到端测试，验证完整用户流程。

## 安装依赖

```bash
npm install -D @playwright/test
npx playwright install
```

## 运行测试

```bash
# 运行所有测试
npm run test:e2e

# 运行特定测试文件
npx playwright tests/e2e/example.spec.ts

# 运行特定测试
npx playwright tests/e2e/example.spec.ts -g "should login"

# 有头模式运行（显示浏览器）
npx playwright tests/e2e/example.spec.ts --headed

# 调试模式
npx playwright tests/e2e/example.spec.ts --debug

# 生成视频和截图
npx playwright tests/e2e/example.spec.ts --trace on
```

## 配置

在 `playwright.config.ts` 中配置：

```typescript
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
  ],
});
```

## 编写测试

### 基本测试

```typescript
import { test, expect } from './setup';

test('should load home page', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('h1')).toContainText('Welcome');
});
```

### 使用认证

```typescript
test('should create project', async ({ authenticatedPage }) => {
  await authenticatedPage.goto('/projects');
  await authenticatedPage.click('text=Create Project');
  // ...
});
```

### 等待元素

```typescript
await expect(page.locator('[data-testid="element"]')).toBeVisible();
```

### 填写表单

```typescript
await page.fill('input[name="email"]', 'test@example.com');
await page.fill('input[name="password"]', 'password');
```

### 点击按钮

```typescript
await page.click('button[type="submit"]');
await page.click('[data-testid="submit-btn"]');
```

### 截图

```typescript
await page.screenshot({ path: 'screenshot.png' });
```

## 最佳实践

1. **使用 data-testid**: 使用 `data-testid` 属性而不是 CSS 选择器
2. **等待元素**: 使用 `expect().toBeVisible()` 而不是 `waitForTimeout()`
3. **独立测试**: 每个测试应该独立运行
4. **清理数据**: 使用 `beforeEach` 和 `afterEach` 清理
5. **描述性名称**: 测试名称应该描述测试的内容

## CI/CD 集成

在 CI 中运行测试：

```yaml
- name: Run E2E tests
  run: npm run test:e2e
  
- name: Upload test results
  if: always()
  uses: actions/upload-artifact@v2
  with:
    name: playwright-report
    path: playwright-report/
```

## 故障排查

### 测试失败

1. 使用 `--debug` 模式查看执行
2. 检查截图和视频
3. 使用 trace viewer 分析失败

```bash
npx playwright show-trace trace.zip
```

### 超时问题

增加超时时间：

```typescript
test('slow test', async ({ page }) => {
  test.setTimeout(60000); // 60秒
  // ...
});
```

### 选择器问题

使用 Page Object 模式：

```typescript
class LoginPage {
  constructor(private page: Page) {}
  
  async login(email: string, password: string) {
    await this.page.fill('input[name="email"]', email);
    await this.page.fill('input[name="password"]', password);
    await this.page.click('button[type="submit"]');
  }
}
```

## 参考资料

- [Playwright 文档](https://playwright.dev/)
- [最佳实践](https://playwright.dev/docs/best-practices)
