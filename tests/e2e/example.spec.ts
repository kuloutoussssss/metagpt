/**
 * E2E 测试示例
 * 测试关键用户流程
 */

import { test, expect } from './setup';

// ============================================
// 登录测试
// ============================================

test.describe('Authentication', () => {
  test('should login with valid credentials', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[name="email"]', 'test@example.com');
    await page.fill('input[name="password"]', 'test123456');
    await page.click('button[type="submit"]');
    
    await expect(page).toHaveURL('/');
    await expect(page.locator('[data-testid="user-menu"]')).toBeVisible();
  });
  
  test('should show error with invalid credentials', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[name="email"]', 'invalid@example.com');
    await page.fill('input[name="password"]', 'wrongpassword');
    await page.click('button[type="submit"]');
    
    await expect(page.locator('[data-testid="error-message"]')).toBeVisible();
    await expect(page.locator('[data-testid="error-message"]')).toContainText(
      'Invalid credentials'
    );
  });
});

// ============================================
// 项目管理测试
// ============================================

test.describe('Project Management', () => {
  test.beforeEach(async ({ authenticatedPage }) => {
    await authenticatedPage.goto('/projects');
  });
  
  test('should create a new project', async ({ authenticatedPage }) => {
    await authenticatedPage.click('text=Create Project');
    await authenticatedPage.fill('input[name="name"]', 'E2E Test Project');
    await authenticatedPage.fill('textarea[name="description"]', 'This is a test project');
    await authenticatedPage.click('button[type="submit"]');
    
    await expect(authenticatedPage.locator('[data-testid="project-title"]')).toContainText('E2E Test Project');
  });
  
  test('should list projects', async ({ authenticatedPage }) => {
    await expect(authenticatedPage.locator('[data-testid="project-card"]')).toHaveCount({
      min:1,
    });
  });
  
  test('should navigate to project details', async ({ authenticatedPage }) => {
    const projectCard = authenticatedPage.locator('[data-testid="project-card"]').first();
    await projectCard.click();
    
    await expect(authenticatedPage).toHaveURL(/\/projects\/.+/);
  });
});

// ============================================
// Agent 测试
// ============================================

test.describe('Agent Operations', () => {
  test.beforeEach(async ({ authenticatedPage }) => {
    await authenticatedPage.goto('/projects/test-project');
  });
  
  test('should display agent status', async ({ authenticatedPage }) => {
    await expect(authenticatedPage.locator('[data-testid="agent-status"]')).toBeVisible();
  });
  
  test('should start agent task', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="start-agent"]');
    await expect(authenticatedPage.locator('[data-testid="agent-status"]')).toContainText(
      'working'
    );
  });
  
  test('should pause agent task', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="pause-agent"]');
    await expect(authenticatedPage.locator('[data-testid="agent-status"]')).toContainText(
      'paused'
    );
  });
});

// ============================================
// Kanban 测试
// ============================================

test.describe('Kanban Board', () => {
  test.beforeEach(async ({ authenticatedPage }) => {
    await authenticatedPage.goto('/projects/test-project/kanban');
  });
  
  test('should display kanban columns', async ({ authenticatedPage }) => {
    await expect(authenticatedPage.locator('[data-testid="kanban-column"]')).toHaveCount(4);
  });
  
  test('should drag and drop tasks', async ({ authenticatedPage }) => {
    const sourceTask = authenticatedPage.locator('[data-testid="task-card"]').first();
    const targetColumn = authenticatedPage.locator('[data-testid="kanban-column"]').nth(1);
    
    await sourceTask.dragTo(targetColumn);
    
    await expect(targetColumn.locator('[data-testid="task-card"]')).toHaveCount({
      min:1,
    });
  });
  
  test('should add new task', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="add-task"]');
    await authenticatedPage.fill('input[name="title"]', 'New Task');
    await authenticatedPage.fill('textarea[name="description"]', 'Task description');
    await authenticatedPage.click('button[type="submit"]');
    
    await expect(authenticatedPage.locator('[data-testid="task-card"]')).toContainText('New Task');
  });
});

// ============================================
// 进度追踪测试
// ============================================

test.describe('Progress Tracker', () => {
  test.beforeEach(async ({ authenticatedPage }) => {
    await authenticatedPage.goto('/projects/test-project/progress');
  });
  
  test('should display progress statistics', async ({ authenticatedPage }) => {
    await expect(authenticatedPage.locator('[data-testid="progress-stats"]')).toBeVisible();
  });
  
  test('should update progress in real-time', async ({ authenticatedPage }) => {
    const progressBar = authenticatedPage.locator('[data-testid="progress-bar"]');
    const initialWidth = await progressBar.getAttribute('style');
    
    // 等待一段时间让进度更新
    await authenticatedPage.waitForTimeout(5000);
    
    const updatedWidth = await progressBar.getAttribute('style');
    expect(updatedWidth).not.toBe(initialWidth);
  });
  
  test('should pause and resume project', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="pause-project"]');
    await expect(authenticatedPage.locator('[data-testid="project-status"]')).toContainText('paused');
    
    await authenticatedPage.click('[data-testid="resume-project"]');
    await expect(authenticatedPage.locator('[data-testid="project-status"]')).toContainText('running');
  });
});

// ============================================
// 代码编辑器测试
// ============================================

test.describe('Code Editor', () => {
  test.beforeEach(async ({ authenticatedPage }) => {
    await authenticatedPage.goto('/projects/test-project/code');
  });
  
  test('should display code editor', async ({ authenticatedPage }) => {
    await expect(authenticatedPage.locator('[data-testid="code-editor"]')).toBeVisible();
  });
  
  test('should edit code', async ({ authenticatedPage }) => {
    const editor = authenticatedPage.locator('[data-testid="code-editor"]');
    await editor.fill('// New code');
    
    await expect(editor).toContainText('// New code');
  });
  
  test('should save code changes', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="save-code"]');
    
    const successMessage = authenticatedPage.locator('[data-testid="success-message"]');
    await expect(successMessage).toBeVisible();
    await expect(successMessage).toContainText('Code saved');
  });
});

// ============================================
// 调试面板测试
// ============================================

test.describe('Debug Panel', () => {
  test('should toggle debug panel', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="debug-toggle"]');
    await expect(authenticatedPage.locator('[data-testid="debug-panel"]')).toBeVisible();
    
    await authenticatedPage.click('[data-testid="debug-toggle"]');
    await expect(authenticatedPage.locator('[data-testid="debug-panel"]')).not.toBeVisible();
  });
  
  test('should display statistics', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="debug-toggle"]');
    
    await expect(authenticatedPage.locator('[data-testid="debug-stats"]')).toBeVisible();
    await expect(authenticatedPage.locator('[data-testid="debug-logs"]')).toBeVisible();
  });
  
  test('should execute debug commands', async ({ authenticatedPage }) => {
    await authenticatedPage.click('[data-testid="debug-toggle"]');
    await authenticatedPage.click('[data-testid="debug-console-tab"]');
    
    await authenticatedPage.fill('[data-testid="debug-input"]', 'help');
    await authenticatedPage.press('[data-testid="debug-input"]', 'Enter');
    
    await expect(authenticatedPage.locator('[data-testid="debug-output"]')).toBeVisible();
  });
});
