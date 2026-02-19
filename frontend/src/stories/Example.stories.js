/**
 * 示例组件故事
 */

import { within, expect } from '@storybook/test';

export default {
  title: 'Examples/Button',
  component: 'button', // 替换为实际组件
  tags: ['autodocs'],
  argTypes: {
    onClick: { action: 'clicked' },
  },
};

export const Primary = {
  args: {
    children: 'Primary Button',
    variant: 'primary',
  },
};

export const Secondary = {
  args: {
    children: 'Secondary Button',
    variant: 'secondary',
  },
};

export const Large = {
  args: {
    children: 'Large Button',
    size: 'large',
  },
};

export const Small = {
  args: {
    children: 'Small Button',
    size: 'small',
  },
};
