# OpenClaw Evaluator 评估器体系

基于 Harness Engineering 理念的自动化质量评估系统。

## 评估器类型

### 1. AgentResponseEvaluator
评估Agent响应质量
- **维度**: 完整性、准确性、格式、安全性
- **权重**: 30%/30%/20%/20%
- **阈值**: 0.8

### 2. SkillEvaluator
评估技能文档、代码、结构质量
- **维度**: 文档(40%)、代码(30%)、结构(30%)
- **检查项**: 
  - SKILL.md完整性
  - frontmatter合规性
  - 代码示例
  - 文件结构

### 3. AgentComplianceEvaluator
评估Agent配置合规性
- **检查项**:
  - JSON格式有效性
  - 必需字段完整性
  - Emoji和Capabilities
  - Can Call协作关系
  - 工作规则定义

## 使用方法

### 完整评估

```bash
# 运行完整评估（技能+Agent）
cd ~/.openclaw/workspace-laogao
python3 -c "import sys; sys.path.insert(0, '.'); from evaluators import run_full_evaluation; run_full_evaluation()"
```

### 单独评估

```bash
# 评估单个技能
python3 evaluators/skill_evaluator.py skill-name

# 评估所有技能
python3 evaluators/skill_evaluator.py

# 评估单个Agent
python3 evaluators/agent_compliance_evaluator.py agent-id

# 评估所有Agent
python3 evaluators/agent_compliance_evaluator.py
```

## 报告输出

评估完成后生成3份报告：

1. **harness-quality-report.md** - 质量汇总报告
2. **skill-evaluation-report.md** - 技能质量详细报告
3. **agent-compliance-report.md** - Agent合规详细报告

报告位置: `reviews/`

## CI/CD集成

GitHub Actions自动运行：

```yaml
- name: Run full quality evaluation
  run: python -m evaluators
```

## 质量门禁

- 技能平均分 >= 0.8
- Agent平均分 >= 0.8
- 任一不达标则CI失败

## 当前状态

| 组件 | 通过 | 总数 | 平均分 |
|------|------|------|--------|
| 技能 | 0/16 | 16 | 0.62 |
| Agent | 8/8 | 8 | 1.00 |

**待优化**: 技能质量需要提升
