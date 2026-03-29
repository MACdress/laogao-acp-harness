# 阶段三：Context Engineering

## 目标

实现动态上下文构建、记忆系统自动化和工具链编排。

## 动态上下文构建

```python
class ContextBuilder:
    def build(self, agent_id: str, task: str) -> dict:
        return {
            "agent_profile": self.load_agent_profile(agent_id),
            "relevant_skills": self.find_relevant_skills(task),
            "conversation_history": self.get_recent_history(10),
            "project_context": self.get_project_context(),
            "user_preferences": self.get_user_prefs(),
        }
```

## 记忆系统

| 类型 | 位置 | 用途 |
|------|------|------|
| 短期记忆 | `memory/YYYY-MM-DD.md` | 当日事件 |
| 长期记忆 | `SOUL.md`, `AGENTS.md` | Agent 核心设定 |
| 用户记忆 | `USER.md` | 用户偏好 |
| 项目记忆 | `plans/`, `docs/` | 项目上下文 |

## 工具链编排

```python
class ToolOrchestrator:
    def select_tools(self, task: str) -> list:
        # 不是给所有工具，而是精选子集
        relevant = self.semantic_search_tools(task)
        return self.rank_by_success_rate(relevant)[:5]
```

## 核心模块

### ContextBuilder
- Agent 配置加载
- 智能技能匹配
- 项目上下文
- 用户偏好
- 近期记忆
- 活跃计划

### ToolOrchestrator
- 语义搜索工具匹配
- 工具统计信息获取
- 综合评分算法
- 缓存机制

### MemorySystem
- 短期记忆管理
- 长期记忆管理
- 模式提取
- 学习记录管理
- 记忆搜索
- 自动化功能

## 使用示例

```python
from contexts import build_context, ToolOrchestrator, MemorySystem

# 构建上下文
context = build_context("laogao", "修复技能配置文件")

# 工具选择
to = ToolOrchestrator()
tools = to.select_tools("创建飞书多维表格", max_tools=3)

# 记忆管理
ms = MemorySystem()
ms.auto_create_today_memory()
ms.auto_record_decision("完成阶段三")
```

## 关键代码

见 `src/contexts/` 目录：
- `context_builder.py`
- `tool_orchestrator.py`
- `memory_system.py`
