"""
Supervisor Agent - 负责整体流程协调与异常处理
可部署为独立服务或 OpenClaw 子 Agent
"""

from typing import Dict, Any
from workflows.langgraph_workflow import build_refactor_graph, RefactorState
from memory.hermes_integration import HermesMemory
import os

class RefactorSupervisor:
    def __init__(self):
        self.graph = build_refactor_graph()
        self.memory = HermesMemory()
        self.max_daily_runs = int(os.getenv("MAX_DAILY_RUNS", 3))
    
    def run_daily_scan(self, repo_path: str):
        print(f"🌅 开始每日扫描: {repo_path}")
        
        initial_state: RefactorState = {
            "repo_path": repo_path,
            "scan_results": {},
            "task_plan": [],
            "current_task": None,
            "generated_code": {},
            "review_feedback": [],
            "test_results": {},
            "pr_url": None,
            "iteration_count": 0,
            "memory_context": self.memory.get_relevant_patterns("refactor")
        }
        
        try:
            final_state = self.graph.invoke(initial_state)
            
            if final_state.get("pr_url"):
                print(f"✅ 成功创建 PR: {final_state['pr_url']}")
                # 记录到 Hermes
                self.memory.record_successful_refactor(
                    final_state.get("current_task", {}),
                    {"strategy": "full_pipeline", "tokens": 45000}
                )
            else:
                print("⚠️ 本次未生成 PR（可能无高优先级任务或测试未通过）")
                
        except Exception as e:
            print(f"❌ 工作流异常: {e}")
            # 可在此触发告警（Slack / 企业微信）
    
    def run_single_task(self, task: Dict[str, Any]):
        """手动触发单个重构任务（用于调试或紧急修复）"""
        print(f"🎯 手动执行任务: {task}")
        # ... 复用 graph 逻辑
        pass

if __name__ == "__main__":
    supervisor = RefactorSupervisor()
    supervisor.run_daily_scan("./tests/sample_repo")
