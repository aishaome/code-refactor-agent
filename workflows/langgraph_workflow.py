"""
LangGraph 多 Agent 重构工作流
Supervisor 模式：Planner → Coder → Reviewer → Tester → Executor
"""

from typing import TypedDict, Literal, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, SystemMessage
from utils.llm import get_llm
import json
import os
from dotenv import load_dotenv

load_dotenv()

# ==================== State 定义 ====================
class RefactorState(TypedDict):
    repo_path: str
    scan_results: Dict[str, Any]          # 静态分析结果
    task_plan: List[Dict[str, Any]]       # Planner 输出
    current_task: Dict[str, Any] | None
    generated_code: Dict[str, str]        # 文件路径 -> 新代码
    review_feedback: List[str]
    test_results: Dict[str, Any]
    pr_url: str | None
    iteration_count: int
    memory_context: List[str]             # Hermes 记忆注入

# ==================== LLM 初始化 ====================
# 已统一迁移到 utils/llm.py，支持 OpenAI 兼容接口（小米 MiMo）

# ==================== Agent Nodes ====================
def scanner_node(state: RefactorState) -> RefactorState:
    """OpenClaw Scanner Skill 模拟"""
    print("🔍 [Scanner] 扫描仓库并运行静态分析...")
    
    # 实际项目中这里调用 OpenClaw skill 或 subprocess
    # 这里用模拟数据
    state["scan_results"] = {
        "files_scanned": 1247,
        "tech_debts": [
            {"file": "src/auth/service.py", "type": "deprecated_method", "severity": "high"},
            {"file": "src/utils/legacy.py", "type": "outdated_dependency", "severity": "medium"},
        ],
        "outdated_deps": ["requests==2.25.1", "flask==1.1.2"],
        "architecture_violations": 3
    }
    return state

def planner_node(state: RefactorState) -> RefactorState:
    """Planner Agent - 任务分解"""
    print("📋 [Planner] 任务分解中...")
    
    llm = get_llm("claude")
    prompt = f"""
你是资深架构师。请根据以下扫描结果制定重构计划（JSON格式）：

扫描结果：
{json.dumps(state["scan_results"], ensure_ascii=False, indent=2)}

要求：
1. 按优先级排序（high → medium → low）
2. 每个任务包含：id, file, type, description, estimated_effort
3. 最多返回 5 个任务（先处理高优先级）

输出严格 JSON 数组。
"""
    response = llm.invoke([SystemMessage(content=prompt)])
    
    try:
        tasks = json.loads(response.content)
        state["task_plan"] = tasks
    except:
        state["task_plan"] = [{"id": 1, "file": "src/auth/service.py", "type": "refactor", "description": "移除废弃方法", "estimated_effort": "medium"}]
    
    state["current_task"] = state["task_plan"][0] if state["task_plan"] else None
    return state

def coder_node(state: RefactorState) -> RefactorState:
    """Coder Agent - 生成重构代码"""
    print(f"💻 [Coder] 正在重构: {state['current_task']['file']}")
    
    llm = get_llm("deepseek")  # Coder 用 DeepSeek 性价比高
    prompt = f"""
你是资深 Python 工程师。请根据任务生成完整的重构代码。

任务：{state['current_task']}
当前文件内容（模拟）：# TODO: 读取真实文件内容

要求：
- 保持原有功能不变
- 符合 PEP8 + 公司规范
- 添加类型注解
- 输出格式：{{"new_code": "...", "explanation": "..."}}

严格返回 JSON。
"""
    response = llm.invoke([SystemMessage(content=prompt)])
    
    try:
        result = json.loads(response.content)
        state["generated_code"] = {state["current_task"]["file"]: result.get("new_code", "# placeholder")}
    except:
        state["generated_code"] = {state["current_task"]["file"]: "# Refactored code placeholder"}
    
    return state

def reviewer_node(state: RefactorState) -> RefactorState:
    """Reviewer Agent - 多轮自审"""
    print("🔎 [Reviewer] 架构一致性审查...")
    
    llm = get_llm("claude")
    prompt = f"""
你是严格的 Code Reviewer。检查以下重构是否：
1. 符合最新架构规范
2. 无安全隐患
3. 向后兼容
4. 命名清晰

重构内容：
{json.dumps(state["generated_code"], ensure_ascii=False)}

请输出 JSON：{{"passed": true/false, "feedback": ["问题1", "问题2"], "suggestions": [...]}}
"""
    response = llm.invoke([SystemMessage(content=prompt)])
    
    try:
        review = json.loads(response.content)
        state["review_feedback"] = review.get("feedback", [])
        if not review.get("passed", False) and state["iteration_count"] < 3:
            state["iteration_count"] += 1
    except:
        state["review_feedback"] = []
    
    return state

def tester_node(state: RefactorState) -> RefactorState:
    """Tester Agent - 自动生成并运行测试"""
    print("🧪 [Tester] 生成并运行测试...")
    
    # 实际应调用 pytest
    state["test_results"] = {
        "tests_generated": 12,
        "passed": 11,
        "failed": 1,
        "coverage": "87%",
        "status": "mostly_passed"
    }
    return state

def executor_node(state: RefactorState) -> RefactorState:
    """真实 Git + PR 创建（生产级）"""
    print("🚀 [Executor] 执行真实 Git 操作并创建 PR...")
    
    from openclaw_skills.executor import GitExecutor
    
    executor = GitExecutor(
        repo_root=state["repo_path"],
        workspace_dir=os.getenv("WORKSPACE_DIR", "/tmp/refactor-workspace")
    )
    
    result = executor.execute_refactor(
        task=state["current_task"],
        generated_code=state["generated_code"]
    )
    
    if result["success"]:
        state["pr_url"] = result["pr_url"]
        print(f"✅ PR 创建成功: {state['pr_url']}")
    else:
        print(f"❌ PR 创建失败: {result.get('error')}")
        state["pr_url"] = None
    
    return state

def memory_node(state: RefactorState) -> RefactorState:
    """Hermes Memory - 记录成功模式"""
    print("🧠 [Memory] 写入 Hermes 长期记忆...")
    
    # 实际集成 Hermes Agent 的 memory API
    state["memory_context"].append(f"成功重构 {state['current_task']['file']} - 模式: deprecated_method_removal")
    return state

# ==================== 条件路由 ====================
def should_continue(state: RefactorState) -> Literal["coder", "reviewer", "tester", "executor", "end"]:
    if state["iteration_count"] > 3:
        return "end"
    if state.get("review_feedback"):
        return "coder"  # 有反馈则重新编码
    if state.get("test_results", {}).get("status") != "passed":
        return "coder"
    if state.get("pr_url"):
        return "end"
    return "executor"

# ==================== 构建 Graph ====================
def build_refactor_graph():
    workflow = StateGraph(RefactorState)
    
    workflow.add_node("scanner", scanner_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("coder", coder_node)
    workflow.add_node("reviewer", reviewer_node)
    workflow.add_node("tester", tester_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("memory", memory_node)
    
    workflow.set_entry_point("scanner")
    workflow.add_edge("scanner", "planner")
    workflow.add_edge("planner", "coder")
    workflow.add_edge("coder", "reviewer")
    workflow.add_edge("reviewer", "tester")
    workflow.add_conditional_edges("tester", should_continue)
    workflow.add_edge("executor", "memory")
    workflow.add_edge("memory", END)
    
    return workflow.compile()

if __name__ == "__main__":
    graph = build_refactor_graph()
    
    initial_state = RefactorState(
        repo_path="./tests/sample_repo",
        scan_results={},
        task_plan=[],
        current_task=None,
        generated_code={},
        review_feedback=[],
        test_results={},
        pr_url=None,
        iteration_count=0,
        memory_context=[]
    )
    
    print("🚀 启动重构工作流...\n")
    final_state = graph.invoke(initial_state)
    print("\n✅ 工作流完成！")
    print(f"最终状态: PR = {final_state.get('pr_url')}")
