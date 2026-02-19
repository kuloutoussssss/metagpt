#!/bin/bash

# MetaGPT 启动脚本 (Linux/Mac)

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
BACKEND_PORT=8000
FRONTEND_PORT=3000

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  MetaGPT 启动脚本${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查虚拟环境
if [ ! -f "$VENV_PYTHON" ]; then
    echo -e "${RED}[ERROR] 虚拟环境不存在!${NC}"
    echo ""
    echo "请先创建虚拟环境:"
    echo "  python3 -m venv .venv"
    echo "  source .venv/bin/activate"
    echo "  pip install -r requirements.txt"
    echo ""
    exit 1
fi

# 检查端口占用
echo -e "${BLUE}[INFO]${NC} 检查端口占用..."
if lsof -Pi :$BACKEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}[WARN]${NC} 后端端口 $BACKEND_PORT 已被占用"
    read -p "是否强制停止占用进程? (y/n): " choice
    if [ "$choice" = "y" ]; then
        lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null
    else
        echo -e "${BLUE}[INFO]${NC} 请手动释放端口后重试"
        exit 1
    fi
fi

if lsof -Pi :$FRONTEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}[WARN]${NC} 前端端口 $FRONTEND_PORT 已被占用"
    read -p "是否强制停止占用进程? (y/n): " choice
    if [ "$choice" = "y" ]; then
        lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null
    else
        echo -e "${BLUE}[INFO]${NC} 请手动释放端口后重试"
        exit 1
    fi
fi

# 检查依赖
echo -e "${BLUE}[INFO]${NC} 检查依赖..."
if ! $VENV_PYTHON -c "import python_jose" 2>/dev/null; then
    echo -e "${BLUE}[INFO]${NC} 安装 Python 依赖..."
    $VENV_PYTHON -m pip install -q -r requirements.txt
    if [ $? -ne 0 ]; then
        echo -e "${RED}[ERROR]${NC} Python 依赖安装失败"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Python 依赖已安装"
else
    echo -e "${GREEN}[OK]${NC} Python 依赖已就绪"
fi

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
    echo -e "${BLUE}[INFO]${NC} 安装前端依赖..."
    cd "$FRONTEND_DIR"
    npm install --silent --no-audit --no-fund
    if [ $? -ne 0 ]; then
        echo -e "${RED}[ERROR]${NC} 前端依赖安装失败"
        cd "$PROJECT_DIR"
        exit 1
    fi
    cd "$PROJECT_DIR"
    echo -e "${GREEN}[OK]${NC} 前端依赖已安装"
else
    echo -e "${GREEN}[OK]${NC} 前端依赖已就绪"
fi

# 启动服务
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  启动服务...${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 创建日志目录
mkdir -p logs

echo -e "${BLUE}[1/2]${NC} 启动后端服务..."
cd "$BACKEND_DIR"
$VENV_PYTHON main.py > "$PROJECT_DIR/logs/backend.log" 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > "$PROJECT_DIR/logs/backend.pid"
echo -e "${GREEN}[OK]${NC} 后端服务已启动 (PID: $BACKEND_PID)"

# 等待后端启动
echo -e "${BLUE}[INFO]${NC} 等待后端服务启动..."
MAX_WAIT=30
WAIT_COUNT=0
while [ $WAIT_COUNT -lt $MAX_WAIT ]; do
    sleep 1
    if lsof -Pi :$BACKEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
        break
    fi
    WAIT_COUNT=$((WAIT_COUNT + 1))
done

if ! lsof -Pi :$BACKEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}[WARN]${NC} 后端服务启动超时"
    echo -e "${BLUE}[INFO]${NC} 查看日志: tail -f $PROJECT_DIR/logs/backend.log"
else
    echo -e "${GREEN}[OK]${NC} 后端服务已就绪"
fi

echo ""
echo -e "${BLUE}[2/2]${NC} 启动前端服务..."
cd "$FRONTEND_DIR"
npm run dev > "$PROJECT_DIR/logs/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID > "$PROJECT_DIR/logs/frontend.pid"
echo -e "${GREEN}[OK]${NC} 前端服务已启动 (PID: $FRONTEND_PID)"

# 等待前端启动
echo -e "${BLUE}[INFO]${NC} 等待前端服务启动..."
MAX_WAIT=30
WAIT_COUNT=0
while [ $WAIT_COUNT -lt $MAX_WAIT ]; do
    sleep 1
    if lsof -Pi :$FRONTEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
        break
    fi
    WAIT_COUNT=$((WAIT_COUNT + 1))
done

if ! lsof -Pi :$FRONTEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}[WARN]${NC} 前端服务启动超时"
    echo -e "${BLUE}[INFO]${NC} 查看日志: tail -f $PROJECT_DIR/logs/frontend.log"
else
    echo -e "${GREEN}[OK]${NC} 前端服务已就绪"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  启动成功!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "  后端 API:  ${BLUE}http://localhost:$BACKEND_PORT${NC}"
echo -e "  API 文档:  ${BLUE}http://localhost:$BACKEND_PORT/docs${NC}"
echo -e "  前端 UI:   ${BLUE}http://localhost:$FRONTEND_PORT${NC}"
echo ""
echo -e "  默认登录账号:"
echo -e "     用户名: ${YELLOW}admin${NC}"
echo -e "     密码:   ${YELLOW}admin123${NC}"
echo ""
echo -e "  提示: 按 Ctrl+C 停止服务，或运行 ./stop.sh"
echo ""

# 停止服务函数
stop_services() {
    if [ -f "$PROJECT_DIR/logs/backend.pid" ]; then
        BACKEND_PID=$(cat "$PROJECT_DIR/logs/backend.pid")
        if ps -p $BACKEND_PID > /dev/null 2>&1; then
            kill $BACKEND_PID 2>/dev/null
            echo -e "${GREEN}[OK]${NC} 后端服务已停止"
        fi
        rm -f "$PROJECT_DIR/logs/backend.pid"
    fi

    if [ -f "$PROJECT_DIR/logs/frontend.pid" ]; then
        FRONTEND_PID=$(cat "$PROJECT_DIR/logs/frontend.pid")
        if ps -p $FRONTEND_PID > /dev/null 2>&1; then
            kill $FRONTEND_PID 2>/dev/null
            echo -e "${GREEN}[OK]${NC} 前端服务已停止"
        fi
        rm -f "$PROJECT_DIR/logs/frontend.pid"
    fi

    lsof -ti:$BACKEND_PORT 2>/dev/null | xargs kill -9 2>/dev/null || true
    lsof -ti:$FRONTEND_PORT 2>/dev/null | xargs kill -9 2>/dev/null || true
}

# 保存退出信号处理
trap 'echo -e "\n${YELLOW}[INFO]${NC} 正在停止服务..."; stop_services; exit 0' INT TERM

# 保持运行
echo -e "${BLUE}[INFO]${NC} 服务运行中，按 Ctrl+C 停止..."
wait
