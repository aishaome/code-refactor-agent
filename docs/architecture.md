# 架构设计文档

## 整体架构
OpenClaw（执行层） + LangGraph（编排层） + Hermes（记忆层）

### 数据流
1. OpenClaw 定时触发 Scanner Skill
2. LangGraph Supervisor 启动多 Agent 流程
3. Hermes 提供历史模式 + 持续学习
4. 执行层通过 gh CLI / GitHub API 创建 PR
5. 人类审批后合并 → 触发 CI/CD

## 关键设计决策
- **为什么用 LangGraph？** 状态机 + 条件边 + 人机协作支持最好
- **为什么 Hermes 单独部署？** 记忆需要长期持久化，不宜频繁重启
- **安全边界**：所有代码修改先在 /tmp/sandbox 验证 + 人工 PR 审批

## Token 成本估算（每日）
- Scanner: 5k
- Planner: 15k
- Coder (平均 3 个任务): 120k
- Reviewer x2: 60k
- Tester: 30k
- 总计 ≈ 230k tokens / 日（可通过缓存和模型分级进一步降低）

## 扩展点
- 增加多语言支持（Java/Go）
- 可视化 Dashboard（Streamlit / Gradio）
- 与 Jira / Linear 集成（自动关联 Ticket）
