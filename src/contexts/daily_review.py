#!/usr/bin/env python3
"""
DailyReview - 每日复盘自动化
自动分析当日记忆，生成复盘报告
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from collections import defaultdict


@dataclass
class DecisionRecord:
    """决策记录"""
    time: str
    content: str
    reason: str
    expected_result: str
    actual_result: str = ""
    evaluation: str = ""  # 超出预期/符合预期/低于预期


@dataclass
class TaskRecord:
    """任务记录"""
    content: str
    completed: bool
    result: str
    time_spent: str = ""  # 耗时
    quality_score: float = 0.0  # 质量评分


@dataclass
class CollaborationRecord:
    """协作记录"""
    agent: str
    content: str
    result: str
    effectiveness: str = ""  # 协作效果


class DailyReview:
    """每日复盘自动化"""
    
    def __init__(self, workspace_dir: str = None):
        self.workspace_dir = Path(workspace_dir or os.path.expanduser("~/.openclaw/workspace-laogao"))
        self.memory_dir = self.workspace_dir / "memory"
        self.reviews_dir = self.workspace_dir / "reviews"
        self.learnings_dir = self.workspace_dir / ".learnings"
        
        # 确保目录存在
        self.reviews_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, date: str = None, agent_id: str = None) -> Dict[str, Any]:
        """
        生成每日复盘报告
        
        Args:
            date: 日期 (YYYY-MM-DD)，默认为今天
            agent_id: Agent标识，可选
            
        Returns:
            复盘报告字典
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # 1. 解析当日记忆
        memory_data = self._parse_memory(date)
        
        # 2. 提取决策记录
        decisions = self._extract_decisions(memory_data)
        
        # 3. 提取任务记录
        tasks = self._extract_tasks(memory_data)
        
        # 4. 提取协作记录
        collaborations = self._extract_collaborations(memory_data)
        
        # 5. 评估结果
        evaluation = self._evaluate_outcomes(decisions, tasks)
        
        # 6. 生成改进建议
        suggestions = self._generate_improvements(decisions, tasks, collaborations)
        
        # 7. 构建复盘报告
        review = {
            "date": date,
            "agent_id": agent_id,
            "summary": {
                "total_decisions": len(decisions),
                "total_tasks": len(tasks),
                "completed_tasks": len([t for t in tasks if t.completed]),
                "total_collaborations": len(collaborations),
            },
            "decisions": [asdict(d) for d in decisions],
            "tasks": [asdict(t) for t in tasks],
            "collaborations": [asdict(c) for c in collaborations],
            "evaluation": evaluation,
            "suggestions": suggestions,
            "generated_at": datetime.now().isoformat(),
        }
        
        return review
    
    def generate_markdown(self, date: str = None, agent_id: str = None) -> str:
        """生成Markdown格式的复盘报告"""
        review = self.generate(date, agent_id)
        
        date_obj = datetime.strptime(review["date"], "%Y-%m-%d")
        weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][date_obj.weekday()]
        
        md = f"""# {review['date']} ({weekday}) 每日复盘

> **Agent**: {review.get('agent_id', '全员')}  
> **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## 📊 今日概览

| 指标 | 数值 |
|------|------|
| 关键决策 | {review['summary']['total_decisions']} 个 |
| 总任务数 | {review['summary']['total_tasks']} 项 |
| 已完成 | {review['summary']['completed_tasks']} 项 |
| 协作记录 | {review['summary']['total_collaborations']} 条 |

---

## 🤔 关键决策复盘

**必须回答的三个问题：**

### 1. 今天做了什么决策？
"""
        
        for i, decision in enumerate(review['decisions'][:5], 1):
            md += f"\n{i}. **{decision['time']}** - {decision['content']}\n"
            if decision['reason']:
                md += f"   - 依据: {decision['reason']}\n"
        
        if not review['decisions']:
            md += "\n（今日无明确决策记录）\n"
        
        md += f"""

### 2. 哪个决策的结果超出预期或低于预期？

"""
        
        # 分类决策结果
        exceeded = [d for d in review['decisions'] if d.get('evaluation') == '超出预期']
        below = [d for d in review['decisions'] if d.get('evaluation') == '低于预期']
        
        if exceeded:
            md += "**超出预期的决策：**\n"
            for d in exceeded:
                md += f"- {d['content']} → {d.get('actual_result', '结果良好')}\n"
        
        if below:
            md += "\n**低于预期的决策：**\n"
            for d in below:
                md += f"- {d['content']} → {d.get('actual_result', '结果不佳')}\n"
                if d.get('reason'):
                    md += f"  - 原因分析: {d['reason']}\n"
        
        if not exceeded and not below:
            md += "（需要补充决策结果评估）\n"
        
        md += f"""

### 3. 如果重来一次，我会怎么做不同？

{review['evaluation'].get('retrospective', '（待反思补充）')}

---

## ✅ 任务完成情况

"""
        
        # 已完成任务
        completed = [t for t in review['tasks'] if t['completed']]
        pending = [t for t in review['tasks'] if not t['completed']]
        
        if completed:
            md += "**已完成：**\n"
            for task in completed:
                md += f"- [x] {task['content']}"
                if task.get('result'):
                    md += f" → {task['result']}"
                md += "\n"
        
        if pending:
            md += "\n**未完成：**\n"
            for task in pending:
                md += f"- [ ] {task['content']}\n"
        
        if not review['tasks']:
            md += "（今日无任务记录）\n"
        
        md += f"""

---

## 🤝 协作记录

"""
        
        if review['collaborations']:
            for collab in review['collaborations']:
                md += f"**@{collab['agent']}**: {collab['content']}\n"
                if collab.get('result'):
                    md += f"- 结果: {collab['result']}\n"
                if collab.get('effectiveness'):
                    md += f"- 效果: {collab['effectiveness']}\n"
                md += "\n"
        else:
            md += "（今日无协作记录）\n"
        
        md += f"""

---

## 💡 改进建议

"""
        
        for i, suggestion in enumerate(review['suggestions'], 1):
            md += f"{i}. **{suggestion['category']}**: {suggestion['content']}\n"
            if suggestion.get('action'):
                md += f"   - 行动: {suggestion['action']}\n"
        
        if not review['suggestions']:
            md += "（暂无改进建议）\n"
        
        md += f"""

---

## 🎯 明日计划

- [ ] 

---

*复盘报告自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        return md
    
    def save_review(self, date: str = None, agent_id: str = None) -> Path:
        """
        保存复盘报告到文件
        
        Returns:
            保存的文件路径
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # 生成Markdown内容
        md_content = self.generate_markdown(date, agent_id)
        
        # 保存到reviews目录
        review_file = self.reviews_dir / f"{date}.md"
        
        with open(review_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return review_file
    
    def _parse_memory(self, date: str) -> str:
        """解析记忆文件内容"""
        memory_file = self.memory_dir / f"{date}.md"
        
        if not memory_file.exists():
            return ""
        
        try:
            with open(memory_file, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception:
            return ""
    
    def _extract_decisions(self, memory_content: str) -> List[DecisionRecord]:
        """从记忆内容提取决策记录"""
        decisions = []
        
        if not memory_content:
            return decisions
        
        # 匹配决策表格行: | 时间 | 决策内容 | 决策依据 | 预期结果 |
        decision_pattern = r'\|\s*(\d{2}:\d{2})\s*\|\s*([^|]+)\|\s*([^|]*)\|\s*([^|]*)\|'
        matches = re.findall(decision_pattern, memory_content)
        
        for match in matches:
            time, content, reason, expected = match
            decisions.append(DecisionRecord(
                time=time.strip(),
                content=content.strip(),
                reason=reason.strip(),
                expected_result=expected.strip()
            ))
        
        return decisions
    
    def _extract_tasks(self, memory_content: str) -> List[TaskRecord]:
        """从记忆内容提取任务记录"""
        tasks = []
        
        if not memory_content:
            return tasks
        
        # 匹配已完成任务: - [x] 任务内容
        completed_pattern = r'- \[[xX]\]\s*(.+?)(?:\n|$)'
        for match in re.finditer(completed_pattern, memory_content):
            task_content = match.group(1).strip()
            # 提取结果（如果有 → 符号）
            result = ""
            if '→' in task_content:
                parts = task_content.split('→', 1)
                task_content = parts[0].strip()
                result = parts[1].strip()
            
            tasks.append(TaskRecord(
                content=task_content,
                completed=True,
                result=result
            ))
        
        # 匹配未完成任务: - [ ] 任务内容
        pending_pattern = r'- \[\s*\]\s*(.+?)(?:\n|$)'
        for match in re.finditer(pending_pattern, memory_content):
            tasks.append(TaskRecord(
                content=match.group(1).strip(),
                completed=False,
                result=""
            ))
        
        return tasks
    
    def _extract_collaborations(self, memory_content: str) -> List[CollaborationRecord]:
        """从记忆内容提取协作记录"""
        collaborations = []
        
        if not memory_content:
            return collaborations
        
        # 匹配协作表格行: | Agent | 协作内容 | 结果 |
        collab_pattern = r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]*)\|'
        matches = re.findall(collab_pattern, memory_content)
        
        for match in matches:
            agent, content, result = match
            agent = agent.strip()
            # 过滤表头
            if agent.lower() in ['agent', '协作内容']:
                continue
            
            collaborations.append(CollaborationRecord(
                agent=agent,
                content=content.strip(),
                result=result.strip()
            ))
        
        return collaborations
    
    def _evaluate_outcomes(self, decisions: List[DecisionRecord], tasks: List[TaskRecord]) -> Dict[str, Any]:
        """评估结果"""
        evaluation = {
            "task_completion_rate": 0.0,
            "decision_quality": "待评估",
            "overall_score": 0.0,
            "retrospective": "",
        }
        
        # 计算任务完成率
        if tasks:
            completed = len([t for t in tasks if t.completed])
            evaluation["task_completion_rate"] = completed / len(tasks)
        
        # 评估决策质量（基于是否有明确结果）
        if decisions:
            with_outcome = len([d for d in decisions if d.actual_result])
            if with_outcome == len(decisions):
                evaluation["decision_quality"] = "良好"
            elif with_outcome > 0:
                evaluation["decision_quality"] = "部分评估"
            else:
                evaluation["decision_quality"] = "待评估"
        
        # 综合评分
        scores = []
        if evaluation["task_completion_rate"] > 0:
            scores.append(evaluation["task_completion_rate"])
        if evaluation["decision_quality"] == "良好":
            scores.append(1.0)
        elif evaluation["decision_quality"] == "部分评估":
            scores.append(0.5)
        
        if scores:
            evaluation["overall_score"] = sum(scores) / len(scores)
        
        # 生成反思模板
        evaluation["retrospective"] = self._generate_retrospective(decisions, tasks)
        
        return evaluation
    
    def _generate_retrospective(self, decisions: List[DecisionRecord], tasks: List[TaskRecord]) -> str:
        """生成反思内容"""
        parts = []
        
        # 分析任务完成情况
        if tasks:
            completed = [t for t in tasks if t.completed]
            pending = [t for t in tasks if not t.completed]
            
            if len(completed) > len(pending):
                parts.append(f"今日任务完成率较高（{len(completed)}/{len(tasks)}），执行力良好。")
            else:
                parts.append(f"今日有{len(pending)}项任务未完成，需要分析原因并调整计划。")
        
        # 分析决策
        if decisions:
            parts.append(f"今日做出{len(decisions)}个关键决策，建议定期回顾决策结果。")
        
        return "\n".join(parts) if parts else "（请补充今日反思）"
    
    def _generate_improvements(self, decisions: List[DecisionRecord], 
                               tasks: List[TaskRecord], 
                               collaborations: List[CollaborationRecord]) -> List[Dict[str, str]]:
        """生成改进建议"""
        suggestions = []
        
        # 基于任务完成情况
        if tasks:
            completion_rate = len([t for t in tasks if t.completed]) / len(tasks)
            if completion_rate < 0.5:
                suggestions.append({
                    "category": "任务管理",
                    "content": "任务完成率较低，建议减少并行任务数量，专注高优先级事项",
                    "action": "每日最多设置3个核心任务"
                })
            elif completion_rate < 0.8:
                suggestions.append({
                    "category": "任务管理",
                    "content": "任务完成率有提升空间，建议优化任务分解和时间估算",
                    "action": "为每个任务设置明确的完成标准和时间预期"
                })
        
        # 基于决策记录
        if not decisions:
            suggestions.append({
                "category": "决策记录",
                "content": "今日未记录关键决策，建议养成记录决策的习惯",
                "action": "在关键决策时主动记录决策内容和依据"
            })
        else:
            unevaluated = [d for d in decisions if not d.actual_result]
            if len(unevaluated) > len(decisions) * 0.5:
                suggestions.append({
                    "category": "决策评估",
                    "content": f"有{len(unevaluated)}个决策未评估结果，建议定期回顾",
                    "action": "每周回顾一次本周决策的结果"
                })
        
        # 基于协作记录
        if not collaborations:
            suggestions.append({
                "category": "团队协作",
                "content": "今日无协作记录，建议主动寻求协作或分享进展",
                "action": "每天至少与1个Agent进行协作"
            })
        
        return suggestions


# 便捷函数
def generate_daily_review(date: str = None, agent_id: str = None) -> Dict[str, Any]:
    """快速生成每日复盘"""
    review = DailyReview()
    return review.generate(date, agent_id)


def generate_daily_review_markdown(date: str = None, agent_id: str = None) -> str:
    """快速生成Markdown复盘报告"""
    review = DailyReview()
    return review.generate_markdown(date, agent_id)


def save_daily_review(date: str = None, agent_id: str = None) -> Path:
    """保存每日复盘到文件"""
    review = DailyReview()
    return review.save_review(date, agent_id)


if __name__ == "__main__":
    # 测试
    import sys
    
    if len(sys.argv) > 1:
        date = sys.argv[1]
    else:
        date = datetime.now().strftime("%Y-%m-%d")
    
    print(f"生成 {date} 的复盘报告...\n")
    
    review = DailyReview()
    
    # 生成并打印
    md = review.generate_markdown(date)
    print(md)
    
    # 保存到文件
    saved_path = review.save_review(date)
    print(f"\n复盘报告已保存到: {saved_path}")