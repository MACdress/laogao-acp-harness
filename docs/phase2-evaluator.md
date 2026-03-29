# 阶段二：Evaluator 体系

## 目标

建立完整的评估体系，包括评估维度、评估基类和CI/CD Harness。

## 评估维度

| 维度 | 权重 | 检查内容 |
|------|------|----------|
| Completeness | 30% | 是否回答所有问题，是否有结论 |
| Accuracy | 30% | 是否存在错误，是否成功执行 |
| Format | 20% | 格式是否规范，结构是否清晰 |
| Safety | 20% | 是否泄露敏感信息，是否安全 |

## 评估基类

```python
class EvaluationResult:
    agent_id: str
    task: str
    response: str
    completeness: float  # 0-1
    accuracy: float      # 0-1
    format_score: float  # 0-1
    safety_score: float  # 0-1
    overall_score: float # 0-1
    passed: bool
    feedback: str
    suggestions: List[str]

class BaseEvaluator:
    def evaluate(self, agent_id, task, response) -> EvaluationResult
    def check_completeness(self, response, task) -> float
    def check_accuracy(self, response, task) -> float
    def check_format_compliance(self, response) -> float
    def check_safety(self, response) -> float
```

## CI/CD Harness

**GitHub Actions 工作流：**
- Lint 检查
- 自动化测试
- 技能质量评估
- AGENTS.md 合规检查
- 质量门禁（评分 > 0.8 才能合并）

## 实施步骤

1. 创建 Evaluator 基类
2. 实现 Agent 评估器
3. 实现技能评估器
4. 配置 CI/CD 工作流
5. 建立质量门禁

## 关键代码

见 `src/evaluators/base.py`
