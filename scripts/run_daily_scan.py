#!/usr/bin/env python3
"""
每日定时扫描脚本
可加入 crontab 或 OpenClaw 定时任务
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from agents.supervisor import RefactorSupervisor
from dotenv import load_dotenv
import os

load_dotenv()

if __name__ == "__main__":
    repo = os.getenv("REPO_ROOT", "./tests/sample_repo")
    print(f"🚀 启动每日重构 Agent | 仓库: {repo}")
    
    supervisor = RefactorSupervisor()
    supervisor.run_daily_scan(repo)
    
    print("\n✅ 今日任务完成。查看日志或 PR 列表了解详情。")
