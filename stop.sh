#!/bin/bash

# MetaGPT 停止脚本 (Linux/Mac)

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_PORT=8000
FRONTEND_PORT=3000

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  MetaGPT 停止脚本${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 停止后端服务
echo -e "${BLUE}[INFO]${NC} 停止后端服务 (端口 $BACKEND_PORT)..."

# 尝试使用 PID 文件
if [ -f "$PROJECT_DIR/logs/backend.pid" ]; then
    BACKEND_PID=$(cat "$PROJECT_DIR/logs/backend.pid")
    if ps -p $BACKEND_PID > /dev/null 2>&1; then
        kill $BACKEND_PID 2>/dev/null
        echo -e "${GREEN}[OK]${NC} 后端服务已停止 (PID: $BACKEND_PID)"
    else
        echo -e "${BLUE}[INFO]${NC} 后端进程不存在"
    fi
    rm -f "$PROJECT_DIR/logs/backend.pid"
fi

# 强制清理端口占用
lsof -ti:$BACKEND_PORT 2>/dev/null | xargs kill -9 2>/dev/null || true

echo ""

# 停止前端服务
echo -e "${BLUE}[INFO]${NC} 停止前端服务 (端口 $FRONTEND_PORT)..."

# 尝试使用 PID 文件
if [ -f "$PROJECT_DIR/logs/frontend.pid" ]; then
    FRONTEND_PID=$(cat "$PROJECT_DIR/logs/frontend.pid")
    if ps -p $FRONTEND_PID > /dev/null 2>&1; then
        kill $FRONTEND_PID 2>/dev/null
        echo -e "${GREEN}[OK]${NC} 前端服务已停止 (PID: $FRONTEND_PID)"
    else
        echo -e "${BLUE}[INFO]${NC} 前端进程不存在"
    fi
    rm -f "$PROJECT_DIR/logs/frontend.pid"
fi

# 强制清理端口占用
lsof -ti:$FRONTEND_PORT 2>/dev/null | xargs kill -9 2>/dev/null || true

echo ""
echo -e "${GREEN}[OK]${NC} 所有服务已停止"
echo ""
