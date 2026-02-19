/**
 * 类型定义入口文件
 */

export * from './api';
export * from './components';
export * from './utils';

// 通用类型
export type Nullable<T> = T | null;
export type Optional<T> = T | undefined;
export type MaybePromise<T> = T | Promise<T>;

// React 相关
export type ReactFC<P = {}> = React.FunctionComponent<P>;

// 事件处理器
export type EventHandler<T = Event> = (event: T) => void;
export type AsyncEventHandler<T = Event> = (event: T) => Promise<void>;

// 回调函数
export type Callback<T = void> = () => T;
export type CallbackWithParam<P, T = void> = (param: P) => T;
export type AsyncCallback<T = void> = () => Promise<T>;
export type AsyncCallbackWithParam<P, T = void> = (param: P) => Promise<T>;
