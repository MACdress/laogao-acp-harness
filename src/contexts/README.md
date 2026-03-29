# ContextBuilder - 动态上下文构建器

基于 Harness Engineering 理念的动态上下文构建模块。

## 核心功能

### 1. Agent 配置加载
自动加载对应 Agent 的完整配置（能力、规则、协作关系等）

### 2. 智能技能匹配
根据任务内容，自动推荐最相关的技能（关键词匹配，可升级为语义搜索）

### 3. 项目上下文
- 活跃 Agent 列表
- 可用技能列表
- 关键项目文件摘要（SOUL.md, AGENTS.md等）

### 4. 用户偏好
从 USER.md 解析用户偏好（时区、沟通风格、工作时间等）

### 5. 近期记忆
自动加载最近3天的记忆文件

### 6. 活跃计划
读取 plans/ 目录下的所有计划文件

### 7. 任务特定上下文
根据任务类型自动附加特定上下文：
- 技能开发 → 技能规范、验证脚本
- 文档编写 → 模板、关键文件
- Agent配置 → 配置规范、可用Agent
- 部署发布 → Checklist、质量红线

## 使用方法

```python
from contexts import build_context

# 基础用法
context = build_context("laogao", "修复技能配置文件")

# 带对话历史
context = build_context(
    agent_id="laogao",
    task="修复技能配置文件",
    conversation_history=[
        {"role": "user", "content": "技能验证失败"},
        {"role": "assistant", "content": "我来检查..."}
    ]
)
```

## 上下文结构

```json
{
  "agent_profile": {},      // Agent完整配置
  "relevant_skills": [],    // 相关技能列表
  "conversation_history": [], // 对话历史
  "project_context": {},    // 项目上下文
  "user_preferences": {},   // 用户偏好
  "recent_memory": [],      // 近期记忆
  "active_plans": [],       // 活跃计划
  "timestamp": "..."        // 时间戳
}
```
