"""
OpenClaw Skill: Repository Scanner
用法：在 OpenClaw 中注册后可通过自然语言调用
例如："扫描 backend-monorepo 并找出技术债"
"""

import subprocess
import json
from pathlib import Path
from typing import Dict, Any

def scan_repository(repo_path: str, mode: str = "full") -> Dict[str, Any]:
    """
    扫描仓库 + 运行静态分析
    """
    results = {
        "repo": repo_path,
        "files_scanned": 0,
        "tech_debts": [],
        "outdated_deps": [],
        "architecture_violations": []
    }
    
    # 1. Git 统计
    try:
        result = subprocess.run(
            ["git", "-C", repo_path, "ls-files", "--cached"],
            capture_output=True, text=True, check=True
        )
        files = result.stdout.strip().split("\n")
        results["files_scanned"] = len(files)
    except Exception as e:
        results["error"] = str(e)
    
    # 2. Ruff 静态检查
    try:
        ruff = subprocess.run(
            ["ruff", "check", repo_path, "--output-format=json"],
            capture_output=True, text=True
        )
        if ruff.stdout:
            ruff_issues = json.loads(ruff.stdout)
            for issue in ruff_issues[:20]:  # 限制数量
                results["tech_debts"].append({
                    "file": issue.get("filename"),
                    "type": issue.get("code"),
                    "message": issue.get("message"),
                    "severity": "medium"
                })
    except FileNotFoundError:
        pass  # Ruff 未安装则跳过
    
    # 3. 依赖检查 (示例)
    requirements = Path(repo_path) / "requirements.txt"
    if requirements.exists():
        with open(requirements) as f:
            for line in f:
                if "==" in line and any(old in line for old in ["2.25", "1.1"]):
                    results["outdated_deps"].append(line.strip())
    
    return results

# OpenClaw Skill 入口
def main(query: str) -> str:
    """OpenClaw 会调用此函数"""
    if "scan" in query.lower():
        repo = query.split("repo")[-1].strip() if "repo" in query else "."
        result = scan_repository(repo)
        return json.dumps(result, ensure_ascii=False, indent=2)
    return "请说：'扫描 repo /path/to/repo'"
