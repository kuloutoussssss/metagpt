#!/bin/bash

# MetaGPT 单容器部署脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "========================================"
echo "  MetaGPT 单容器部署脚本"
echo "========================================"
echo ""

menu() {
    echo "请选择操作:"
    echo "  1. 启动服务 (docker-compose up)"
    echo "  2. 停止服务 (docker-compose down)"
    echo "  3. 重启服务"
    echo "  4. 查看日志"
    echo "  5. 查看服务状态"
    echo "  6. 进入容器 shell"
    echo "  7. 重新构建镜像"
    echo "  8. 清理所有数据 (危险!)"
    echo "  0. 退出"
    echo ""
    read -p "请输入选项 (0-8): " choice

    case $choice in
        1) start ;;
        2) stop ;;
        3) restart ;;
        4) logs ;;
        5) status ;;
        6) shell ;;
        7) rebuild ;;
        8) clean ;;
        0) exit 0 ;;
        *)
            echo -e "${RED}无效选项，请重新选择${NC}"
            menu
            ;;
    esac
}

start() {
    echo ""
    echo -e "${GREEN}[启动服务]${NC}"
    docker-compose up -d

    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}服务启动成功!${NC}"
        echo "  - 前端: http://localhost:8000/static/"
        echo "  - 后端API: http://localhost:8000/api/"
        echo "  - API文档: http://localhost:8000/docs"
    fi
    menu
}

stop() {
    echo ""
    echo -e "${YELLOW}[停止服务]${NC}"
    docker-compose down
    echo "服务已停止"
    menu
}

restart() {
    echo ""
    echo -e "${YELLOW}[重启服务]${NC}"
    docker-compose restart
    echo "服务已重启"
    menu
}

logs() {
    echo ""
    echo -e "${YELLOW}[查看日志]${NC}"
    echo "按 Ctrl+C 退出日志查看"
    echo ""
    docker-compose logs -f metagpt
    menu
}

status() {
    echo ""
    echo -e "${YELLOW}[服务状态]${NC}"
    docker-compose ps
    echo ""
    docker-compose exec metagpt python -c "import requests; r=requests.get('http://localhost:8000/health'); print(f'Health: {r.json()}')" 2>/dev/null || echo "健康检查失败"
    menu
}

shell() {
    echo ""
    echo -e "${YELLOW}[进入容器 shell]${NC}"
    docker-compose exec metagpt /bin/bash
    menu
}

rebuild() {
    echo ""
    echo -e "${YELLOW}[重新构建镜像]${NC}"
    docker-compose down
    docker-compose build --no-cache
    docker-compose up -d
    echo -e "${GREEN}镜像重新构建完成${NC}"
    menu
}

clean() {
    echo ""
    echo -e "${RED}[清理所有数据]${NC}"
    echo "警告: 此操作将删除所有数据，包括项目、数据库和日志!"
    read -p "确认清理? (yes/no): " confirm

    if [ "$confirm" = "yes" ]; then
        docker-compose down -v
        docker system prune -a -f
        echo -e "${GREEN}清理完成${NC}"
    else
        echo "已取消"
    fi
    menu
}

# 运行菜单
menu
