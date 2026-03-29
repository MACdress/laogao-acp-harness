#!/usr/bin/env python3
"""
FeedbackCollector - 自动反馈收集器
自动收集用户修正、工具错误、成功率等反馈信息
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
class UserCorrection:
    """用户修正记录"""
    timestamp: str
    agent_id: str
    original_response: str
    user_correction: str
    correction_type: str  # 理解偏差/格式错误/内容错误/其他
    severity: str  # 严重/中等/轻微


@dataclass
class ToolFailure:
    """工具失败记录"""
    timestamp: str
    tool_name: str
    error_message: str
    error_type: str  # 调用失败/参数错误/超时/权限不足
    recovery_action: str


@dataclass
class SuccessMetric:
    """成功指标"""
    date: str
    total_tasks: int
    successful_tasks: int
    user_corrections: int
    tool_failures: int
    avg_response_time: float
    user_satisfaction: float  # 0-1


class FeedbackCollector:
    """自动反馈收集器"""
    
    def __init__(self, workspace_dir: str = None):
        self.workspace_dir = Path(workspace_dir or os.path.expanduser("~/.openclaw/workspace-laogao"))
        self.memory_dir = self.workspace_dir / "memory"
        self.learnings_dir = self.workspace_dir / ".learnings"
        self.evaluations_file = self.learnings_dir / "evaluations.jsonl"
        
        # 确保目录存在
        self.learnings_dir.mkdir(parents=True, exist_ok=True)
    
    def collect(self, days: int = 7) -> Dict[str, Any]:
        """
        收集反馈信息
        
        Args:
            days: 收集最近N天的数据
            
        Returns:
            反馈数据字典
        """
        return {
            "user_corrections": self.parse_user_corrections(days),
            "tool_failures": self.get_tool_errors(days),
            "success_metrics": self.calculate_success_rate(days),
            "improvement_suggestions": self.generate_suggestions(days),
            "collected_at": datetime.now().isoformat(),
            "period_days": days,
        }
    
    def parse_user_corrections(self, days: int = 7) -> List[UserCorrection]:
        """
        解析用户修正
        
        从记忆文件中提取用户说"不对"、"错了"、"应该"等修正关键词
        """
        corrections = []
        
        # 获取最近N天的记忆
        today = datetime.now()
        for i in range(days):
            date = today - timedelta(days=i)
            date_str = date.strftime("%Y-%m-%d")
            memory_file = self.memory_dir / f"{date_str}.md"
            
            if not memory_file.exists():
                continue
            
            try:
                with open(memory_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 查找修正关键词
                correction_patterns = [
                    (r'不对[，。、\s]', '理解偏差'),
                    (r'错了[，。、\s]', '内容错误'),
                    (r'应该[是\s]', '内容错误'),
                    (r'不是[，。、\s]', '理解偏差'),
                    (r'修正[：:]', '内容错误'),
            (r'纠正[：:]', '内容错误'),
                    (r'实际上[，。、\s]', '理解偏差'),
                    (r'注意[：:]', '格式错误'),
                    (r'格式[不对错]', '格式错误'),
                ]
                
                for pattern, corr_type in correction_patterns:
                    matches = re.finditer(pattern, content)
                    for match in matches:
                        # 提取上下文（前后50字符）
                        start = max(0, match.start() - 50)
                        end = min(len(content), match.end() + 50)
                        context = content[start:end]
                        
                        corrections.append(UserCorrection(
                            timestamp=f"{date_str} {datetime.now().strftime('%H:%M')}",
                            agent_id="unknown",
                            original_response="",
                            user_correction=context,
                            correction_type=corr_type,
                            severity="中等"
                        ))
            
            except Exception:
                continue
        
        return corrections
    
    def get_tool_errors(self, days: int = 7) -> List[ToolFailure]:
        """
        获取工具错误
        
        从evaluations.jsonl解析工具失败记录
        """
        failures = []
        
        if not self.evaluations_file.exists():
            return failures
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        try:
            with open(self.evaluations_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        record = json.loads(line)
                        
                        # 检查日期
                        record_date = record.get("timestamp", "")
                        if record_date:
                            try:
                                rd = datetime.fromisoformat(record_date.replace('Z', '+00:00'))
                                if rd < cutoff_date:
                                    continue
                            except:
                                pass
                        
                        # 检查是否失败
                        success = record.get("success", True)
                        passed = record.get("passed", True)
                        
                        if not success or not passed:
                            tool_name = record.get("tool_name") or record.get("skill_name", "unknown")
                            error_msg = record.get("error", "未知错误")
                            
                            # 分类错误类型
                            error_type = self._classify_error(error_msg)
                            
                            failures.append(ToolFailure(
                                timestamp=record_date or datetime.now().isoformat(),
                                tool_name=tool_name,
                                error_message=error_msg,
                                error_type=error_type,
                                recovery_action=record.get("recovery_action", "")
                            ))
                    
                    except json.JSONDecodeError:
                        continue
        
        except Exception:
            pass
        
        return failures
    
    def _classify_error(self, error_message: str) -> str:
        """分类错误类型"""
        error_lower = error_message.lower()
        
        if any(kw in error_lower for kw in ['timeout', '超时', 'timed out']):
            return "超时"
        elif any(kw in error_lower for kw in ['permission', '权限', 'unauthorized', 'forbidden']):
            return "权限不足"
        elif any(kw in error_lower for kw in ['parameter', '参数', 'argument', 'arg']):
            return "参数错误"
        elif any(kw in error_lower for kw in ['not found', '未找到', '不存在', 'enoent']):
            return "资源不存在"
        elif any(kw in error_lower for kw in ['network', '网络', 'connection', '连接']):
            return "网络错误"
        else:
            return "调用失败"
    
    def calculate_success_rate(self, days: int = 7) -> SuccessMetric:
        """
        计算成功率指标
        """
        total_tasks = 0
        successful_tasks = 0
        total_corrections = len(self.parse_user_corrections(days))
        total_failures = len(self.get_tool_errors(days))
        total_response_time = 0
        task_count = 0
        
        # 从evaluations.jsonl统计
        if self.evaluations_file.exists():
            cutoff_date = datetime.now() - timedelta(days=days)
            
            try:
                with open(self.evaluations_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        
                        try:
                            record = json.loads(line)
                            
                            # 检查日期
                            record_date = record.get("timestamp", "")
                            if record_date:
                                try:
                                    rd = datetime.fromisoformat(record_date.replace('Z', '+00:00'))
                                    if rd < cutoff_date:
                                        continue
                                except:
                                    pass
                            
                            total_tasks += 1
                            
                            # 检查成功
                            success = record.get("success", True)
                            passed = record.get("passed", True)
                            
                            if success and passed:
                                successful_tasks += 1
                            
                            # 响应时间
                            response_time = record.get("response_time", 0)
                            if response_time:
                                total_response_time += response_time
                                task_count += 1
                        
                        except json.JSONDecodeError:
                            continue
            
            except Exception:
                pass
        
        # 计算平均响应时间
        avg_response_time = total_response_time / task_count if task_count > 0 else 0
        
        # 计算用户满意度（基于修正次数）
        if total_tasks > 0:
            correction_rate = total_corrections / total_tasks
            user_satisfaction = max(0, 1 - correction_rate * 2)  # 修正越多，满意度越低
        else:
            user_satisfaction = 1.0
        
        return SuccessMetric(
            date=datetime.now().strftime("%Y-%m-%d"),
            total_tasks=total_tasks,
            successful_tasks=successful_tasks,
            user_corrections=total_corrections,
            tool_failures=total_failures,
            avg_response_time=avg_response_time,
            user_satisfaction=user_satisfaction
        )
    
    def generate_suggestions(self, days: int = 7) -> List[Dict[str, str]]:
        """
        生成改进建议
        """
        suggestions = []
        
        # 获取各项指标
        corrections = self.parse_user_corrections(days)
        failures = self.get_tool_errors(days)
        metrics = self.calculate_success_rate(days)
        
        # 基于用户修正
        if corrections:
            correction_types = defaultdict(int)
            for c in corrections:
                correction_types[c.correction_type] += 1
            
            # 找出最常见的修正类型
            most_common = max(correction_types.items(), key=lambda x: x[1])
            if most_common[1] >= 3:
                suggestions.append({
                    "category": "准确性",
                    "priority": "高",
                    "content": f"频繁出现'{most_common[0]}'类型的修正（{most_common[1]}次），建议加强相关培训",
                    "action": f"针对{most_common[0]}类型错误制定检查清单"
                })
        
        # 基于工具失败
        if failures:
            failure_types = defaultdict(int)
            for f in failures:
                failure_types[f.error_type] += 1
            
            most_common_failure = max(failure_types.items(), key=lambda x: x[1])
            if most_common_failure[1] >= 3:
                suggestions.append({
                    "category": "稳定性",
                    "priority": "高",
                    "content": f"'{most_common_failure[0]}'错误频繁发生（{most_common_failure[1]}次），需要技术优化",
                    "action": f"添加{most_common_failure[0]}的自动重试机制"
                })
        
        # 基于成功率
        if metrics.total_tasks > 0:
            success_rate = metrics.successful_tasks / metrics.total_tasks
            if success_rate < 0.8:
                suggestions.append({
                    "category": "成功率",
                    "priority": "高",
                    "content": f"成功率较低（{success_rate:.1%}），需要系统性改进",
                    "action": "建立任务执行前的检查清单，增加测试环节"
                })
            elif success_rate < 0.9:
                suggestions.append({
                    "category": "成功率",
                    "priority": "中",
                    "content": f"成功率有提升空间（{success_rate:.1%}）",
                    "action": "分析失败案例，提取改进规则"
                })
        
        # 基于用户满意度
        if metrics.user_satisfaction < 0.7:
            suggestions.append({
                "category": "用户体验",
                "priority": "高",
                "content": f"用户满意度较低（{metrics.user_satisfaction:.1%}），需要关注用户反馈",
                "action": "主动询问用户反馈，建立快速响应机制"
            })
        
        # 基于响应时间
        if metrics.avg_response_time > 10:
            suggestions.append({
                "category": "性能",
                "priority": "中",
                "content": f"平均响应时间较长（{metrics.avg_response_time:.1f}秒），影响用户体验",
                "action": "优化工具调用流程，添加进度反馈"
            })
        
        return suggestions
    
    def generate_feedback_report(self, days: int = 7) -> str:
        """
        生成反馈报告
        """
        data = self.collect(days)
        metrics = data["success_metrics"]
        
        report = f"""# 反馈收集报告

> **统计周期**: 最近{days}天  
> **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## 📊 成功率指标

| 指标 | 数值 |
|------|------|
| 总任务数 | {metrics.total_tasks} |
| 成功任务 | {metrics.successful_tasks} |
| 成功率 | {metrics.successful_tasks / metrics.total_tasks:.1% if metrics.total_tasks > 0 else 'N/A'} |
| 用户修正次数 | {metrics.user_corrections} |
| 工具失败次数 | {metrics.tool_failures} |
| 平均响应时间 | {metrics.avg_response_time:.1f}秒 |
| 用户满意度 | {metrics.user_satisfaction:.1%} |

---

## 📝 用户修正记录

"""
        
        corrections = data["user_corrections"]
        if corrections:
            for i, c in enumerate(corrections[:10], 1):  # 最多显示10条
                report += f"{i}. **{c.correction_type}** ({c.timestamp})\n"
                report += f"   {c.user_correction[:100]}...\n\n"
        else:
            report += "（最近{days}天无用户修正记录）\n"
        
        report += f"""

---

## 🔧 工具失败记录

"""
        
        failures = data["tool_failures"]
        if failures:
            for i, f in enumerate(failures[:10], 1):  # 最多显示10条
                report += f"{i}. **{f.tool_name}** - {f.error_type}\n"
                report += f"   {f.error_message[:100]}...\n\n"
        else:
            report += f"（最近{days}天无工具失败记录）\n"
        
        report += f"""

---

## 💡 改进建议

"""
        
        suggestions = data["improvement_suggestions"]
        if suggestions:
            for i, s in enumerate(suggestions, 1):
                report += f"{i}. **[{s['priority']}] {s['category']}**: {s['content']}\n"
                report += f"   - 行动: {s['action']}\n\n"
        else:
            report += "（暂无改进建议）\n"
        
        report += f"""

---

*报告自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        return report


# 便捷函数
def collect_feedback(days: int = 7) -> Dict[str, Any]:
    """快速收集反馈"""
    collector = FeedbackCollector()
    return collector.collect(days)


def get_feedback_report(days: int = 7) -> str:
    """获取反馈报告"""
    collector = FeedbackCollector()
    return collector.generate_feedback_report(days)


if __name__ == "__main__":
    # 测试
    import sys
    
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    
    print(f"收集最近{days}天的反馈数据...\n")
    
    collector = FeedbackCollector()
    
    # 生成并打印报告
    report = collector.generate_feedback_report(days)
    print(report)
    
    # 保存报告
    report_file = collector.workspace_dir / ".learnings" / f"feedback_report_{datetime.now().strftime('%Y%m%d')}.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n报告已保存到: {report_file}")