@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo   MetaGPT 单容器部署脚本
echo ========================================
echo.

:menu
echo 请选择操作:
echo   1. 启动服务 (docker-compose up)
echo   2. 停止服务 (docker-compose down)
echo   3. 重启服务
echo   4. 查看日志
echo   5. 查看服务状态
echo   6. 进入容器 shell
echo   7. 重新构建镜像
echo   8. 清理所有数据 (危险!)
echo   0. 退出
echo.
set /p choice=请输入选项 (0-8):

if "%choice%"=="1" goto start
if "%choice%"=="2" goto stop
if "%choice%"=="3" goto restart
if "%choice%"=="4" goto logs
if "%choice%"=="5" goto status
if "%choice%"=="6" goto shell
if "%choice%"=="7" goto rebuild
if "%choice%"=="8" goto clean
if "%choice%"=="0" goto end

echo 无效选项，请重新选择
goto menu

:start
echo.
echo [启动服务]
docker-compose up -d
if errorlevel 1 (
    echo 启动失败!
    goto menu
)
echo.
echo 服务启动成功!
echo   - 前端: http://localhost:8000/static/
echo   - 后端API: http://localhost:8000/api/
echo   - API文档: http://localhost:8000/docs
goto menu

:stop
echo.
echo [停止服务]
docker-compose down
echo 服务已停止
goto menu

:restart
echo.
echo [重启服务]
docker-compose restart
echo 服务已重启
goto menu

:logs
echo.
echo [查看日志]
echo 按 Ctrl+C 退出日志查看
echo.
docker-compose logs -f metagpt
goto menu

status
    echo.
    echo [服务状态]
    docker-compose ps
    echo.
    docker-compose exec metagpt python -c "import requests; r=requests.get('http://localhost:8000/health'); print(f'Health: {r.json()}')" 2>nul
    goto menu

:shell
echo.
echo [进入容器 shell]
docker-compose exec metagpt /bin/bash
goto menu

:rebuild
echo.
echo [重新构建镜像]
docker-compose down
docker-compose build --no-cache
docker-compose up -d
echo 镜像重新构建完成
goto menu

:clean
echo.
echo [清理所有数据]
echo 警告: 此操作将删除所有数据，包括项目、数据库和日志!
set /p confirm=确认清理? (yes/no):
if /i not "%confirm%"=="yes" (
    echo 已取消
    goto menu
)

docker-compose down -v
docker system prune -a -f
echo 清理完成
goto menu

:end
echo.
echo 再见!
endlocal
