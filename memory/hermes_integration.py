"""
Hermes Agent 记忆集成模块
用于记录成功重构模式、Prompt 优化历史、团队偏好
"""

import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

class HermesMemory:
    def __init__(self, memory_dir: str = "./memory/hermes_data"):
        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.patterns_file = self.memory_dir / "refactor_patterns.jsonl"
        self.prompts_file = self.memory_dir / "optimized_prompts.json"
    
    def record_successful_refactor(self, task: Dict, outcome: Dict):
        """记录成功重构模式（供下次 Planner 参考）"""
        record = {
            "timestamp": datetime.now().isoformat(),
            "task_type": task.get("type"),
            "file_pattern": task.get("file", "").split("/")[-1],
            "strategy": outcome.get("strategy", "standard_refactor"),
            "tokens_used": outcome.get("tokens", 0),
            "human_feedback": outcome.get("human_feedback", "approved")
        }
        with open(self.patterns_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"🧠 Hermes 已记录成功模式: {task.get('type')}")
    
    def get_relevant_patterns(self, task_type: str, top_k: int = 5) -> List[Dict]:
        """检索历史成功模式（模拟向量检索）"""
        if not self.patterns_file.exists():
            return []
        
        patterns = []
        with open(self.patterns_file, encoding="utf-8") as f:
            for line in f:
                try:
                    p = json.loads(line)
                    if task_type in p.get("task_type", ""):
                        patterns.append(p)
                except:
                    pass
        return patterns[-top_k:]  # 简单取最近的
    
    def optimize_prompt(self, base_prompt: str, task_type: str) -> str:
        """根据历史反馈优化 Prompt（Hermes 自改进能力）"""
        patterns = self.get_relevant_patterns(task_type)
        if not patterns:
            return base_prompt
        
        # 示例：加入历史成功策略
        optimized = base_prompt + "\n\n历史成功经验：\n"
        for p in patterns[:3]:
            optimized += f"- {p.get('strategy')}\n"
        return optimized

# 使用示例
if __name__ == "__main__":
    mem = HermesMemory()
    mem.record_successful_refactor(
        {"type": "deprecated_method", "file": "src/auth/service.py"},
        {"strategy": "extract_method + add_deprecation_warning", "tokens": 12400}
    )
