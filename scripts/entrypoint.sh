#!/bin/bash
set -e

echo "🚀 Starting Code Refactor Agent Container..."

# 创建日志目录
mkdir -p /app/logs /app/memory /app/tmp

# 设置时区（可选）
ln -snf /usr/share/zoneinfo/Asia/Shanghai /etc/localtime && echo "Asia/Shanghai" > /etc/timezone

# 配置 cron 任务（每日 02:00 执行扫描）
echo "0 2 * * * cd /app && python scripts/run_daily_scan.py >> /app/logs/daily_scan.log 2>&1" | crontab -

# 如果 .env 存在，加载环境变量（cron 需要）
if [ -f /app/.env ]; then
    export $(grep -v '^#' /app/.env | xargs)
fi

# 确保 gh CLI 已认证（如果 GITHUB_TOKEN 存在）
if [ -n "$GITHUB_TOKEN" ]; then
    echo "$GITHUB_TOKEN" | gh auth login --with-token
    echo "✅ GitHub CLI authenticated"
fi

echo "✅ Cron job scheduled: Daily scan at 02:00"
echo "📊 Logs: /app/logs/daily_scan.log"
echo "🧠 Hermes Memory: /app/memory"

# 启动 cron（前台运行，保持容器存活）
exec "$@"