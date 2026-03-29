# ACP Harness - Agent 协作平台 Harness 工程

> 基于 Harness Engineering 理念，构建 OpenClaw Agent 协作基础设施

## 核心洞察

来自 Anthropic 的研究表明：**同一个模型，只换 Harness（运行环境），效果提升比换一代模型还明显**。

关键数据：
- LangChain: 同一模型，只改 Harness，Terminal Bench 从 52.8% → 66.5%
- Nate B Jones: 同一模型，Harness 不同，成功率 42% vs **78%**
- Anthropic: Solo 模式 20分钟/$9（功能坏）vs Harness 模式 6小时/$200（功能可用）

## 三代进化

| 阶段 | 时间 | 核心概念 | 关注点 |
|------|------|----------|--------|
| Prompt Engineering | 2022-2024 | 提示词工程 | 怎么写好一条指令 |
| Context Engineering | 2025 | 上下文工程 | 为模型构建完整上下文 |
| **Harness Engineering** | 2026 | Harness 工程 | **搭建整个工作环境，让 Agent 持续稳定高质量工作** |

## Harness 定义

> 每当你发现 Agent 犯了一个错误，你就花时间去工程化一个解决方案，让它再也不会犯同样的错。
> —— Mitchell Hashimoto (HashiCorp 联合创始人)

## 项目结构

```
acp-harness/
├── docs/                    # 文档
│   ├── phase1-foundation.md    # 阶段一：基础 Harness
│   ├── phase2-evaluator.md     # 阶段二：Evaluator 体系
│   ├── phase3-context.md       # 阶段三：Context Engineering
│   └── phase4-self-improve.md  # 阶段四：Self-Improvement
├── src/                     # 源代码
│   ├── contexts/            # 上下文管理
│   │   ├── context_builder.py
│   │   ├── tool_orchestrator.py
│   │   ├── memory_system.py
│   │   ├── daily_review.py
│   │   ├── rule_auto_updater.py
│   │   └── feedback_collector.py
│   └── evaluators/          # 评估器
│       └── base.py
├── tests/                   # 测试
├── examples/                # 示例
└── README.md
```

## 四个阶段

### 阶段一：基础 Harness（第 1-2 周）
- 目录结构规范
- Agent 规范系统
- 技能 Harness 标准
- 错误记录系统

### 阶段二：Evaluator 体系（第 3-4 周）
- 评估维度定义
- 评估基类实现
- CI/CD Harness

### 阶段三：Context Engineering（第 5-7 周）
- 动态上下文构建
- 记忆系统自动化
- 工具链编排

### 阶段四：Self-Improvement 循环（持续）
- 自动反馈收集
- 规则自动更新
- 每日复盘自动化

## 快速开始

```python
from contexts import build_context, DailyReview, FeedbackCollector

# 构建上下文
context = build_context("laogao", "修复技能配置文件")

# 生成每日复盘
review = DailyReview()
report = review.generate_markdown()

# 收集反馈
feedback = FeedbackCollector()
data = feedback.collect(days=7)
```

## 关键成功指标

| 指标 | 目标 | 当前状态 |
|------|------|----------|
| Agent 响应准确率 | > 90% | 监控中 |
| 用户修正次数 | < 10% | 监控中 |
| 技能复用率 | > 70% | 监控中 |
| 平均评分 | > 0.8 | 监控中 |

## 参考资料

- [Harness Engineering - Anthropic](https://www.anthropic.com/research/harness-engineering)
- [OpenAI Codex Agent](https://openai.com/index/introducing-codex/)

## 许可证

MIT
