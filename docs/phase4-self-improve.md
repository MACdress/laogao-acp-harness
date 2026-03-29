# 阶段四：Self-Improvement 循环

## 目标

实现自动反馈收集、规则自动更新和每日复盘自动化。

## 自动反馈收集

```python
class FeedbackCollector:
    def collect(self):
        return {
            "user_corrections": self.parse_user_corrections(),
            "tool_failures": self.get_tool_errors(),
            "success_metrics": self.calculate_success_rate(),
            "improvement_suggestions": self.generate_suggestions(),
        }
```

## 规则自动更新

当检测到重复错误时：
1. 自动记录到 `.learnings/ERRORS.md`
2. 生成对应的 AGENTS.md 规则
3. 更新技能文档

## 每日复盘自动化

```python
class DailyReview:
    def generate(self, date: str):
        return f"""
        ## {date} 复盘
        
        ### 今日决策
        {self.list_today_decisions()}
        
        ### 结果评估
        {self.evaluate_outcomes()}
        
        ### 改进建议
        {self.generate_improvements()}
        """
```

## 核心模块

### DailyReview
- 决策记录提取
- 任务记录提取
- 协作记录提取
- 结果评估
- 改进建议生成
- Markdown报告生成

### RuleAutoUpdater
- 错误模式分析
- 重复错误检测
- 自动规则生成
- AGENTS.md更新

### FeedbackCollector
- 用户修正解析
- 工具错误收集
- 成功率计算
- 改进建议生成

## 使用示例

```python
from contexts import DailyReview, RuleAutoUpdater, FeedbackCollector

# 每日复盘
dr = DailyReview()
report = dr.generate_markdown()
dr.save_review()

# 规则更新
ru = RuleAutoUpdater()
updates = ru.check_and_update()

# 反馈收集
fc = FeedbackCollector()
feedback = fc.collect(days=7)
report = fc.generate_feedback_report()
```

## 复盘必须回答的三个问题

1. 今天做了什么决策？（不是做了什么事，是做了什么选择）
2. 哪个决策的结果超出预期或低于预期？为什么？
3. 如果重来一次，我会怎么做不同？

## 关键代码

见 `src/contexts/` 目录：
- `daily_review.py`
- `rule_auto_updater.py`
- `feedback_collector.py`
