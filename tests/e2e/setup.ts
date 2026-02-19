/**
 * E2E 测试设置
 * Playwright 配置和工具
 */

import { test as base, expect } from '@playwright/test';

// ============================================
// 自定义 test fixture
// ============================================

export const test = base.extend<{
  authenticatedPage: Page;
  apiUrl: string;
}>({
  authenticatedPage: async ({ page }, use) => {
    // 设置认证
    await page.goto('/login');
    await page.fill('input[name="email"]', 'test@example.com');
    await page.fill('input[name="password"]', 'test123456');
    await page.click('button[type="submit"]');
    await page.waitForURL('/');
    
    await use(page);
  },
  
  apiUrl: async ({}, use) => {
    // API URL
    const url = process.env.API_URL || 'http://localhost:8000';
    await use(url);
  },
});

export { expect };

// ============================================
// 通用测试工具
// ============================================

/**
 * 等待元素出现
 */
export async function waitForElement(
  page: Page,
  selector: string,
  timeout: number = 5000
) {
  await expect(page.locator(selector)).toBeVisible({ timeout });
}

/**
 * 等待文本出现
 */
export async function waitForText(
  page: Page,
  selector: string,
  text: string,
  timeout: number = 5000
) {
  await expect(page.locator(selector)).toContainText(text, { timeout });
}

/**
 * 截图
 */
export async function takeScreenshot(
  page: Page,
  name: string
) {
  await page.screenshot({ 
    path: `tests/e2e/screenshots/${name}.png`,
    fullPage: true 
  });
}

/**
 * 登录
 */
export async function login(
  page: Page,
  email: string = 'test@example.com',
  password: string = 'test123456'
) {
  await page.goto('/login');
  await page.fill('input[name="email"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL('/');
}

/**
 * 登出
 */
export async function logout(page: Page) {
  await page.click('[data-testid="user-menu"]');
  await page.click('text=Logout');
  await page.waitForURL('/login');
}

/**
 * 创建项目
 */
export async function createProject(
  page: Page,
  name: string,
  description: string
) {
  await page.click('text=Create Project');
  await page.fill('input[name="name"]', name);
  await page.fill('textarea[name="description"]', description);
  await page.click('button[type="submit"]');
  await waitForText(page, '[data-testid="project-title"]', name);
}

/**
 * 导航到项目
 */
export async function navigateToProject(
  page: Page,
  projectId: string
) {
  await page.goto(`/projects/${projectId}`);
  await page.waitForLoadState('networkidle');
}

/**
 * 等待API响应
 */
export async function waitForApiResponse(
  page: Page,
  url: string | RegExp,
  timeout: number = 30000
) {
  const response = page.waitForResponse(url, { timeout });
  return await response;
}

/**
 * 检查错误消息
 */
export async function checkErrorMessage(
  page: Page,
  message: string
) {
  const errorElement = page.locator('[data-testid="error-message"]');
  await expect(errorElement).toBeVisible();
  await expect(errorElement).toContainText(message);
}

/**
 * 检查成功消息
 */
export async function checkSuccessMessage(
  page: Page,
  message: string
) {
  const successElement = page.locator('[data-testid="success-message"]');
  await expect(successElement).toBeVisible();
  await expect(successElement).toContainText(message);
}
