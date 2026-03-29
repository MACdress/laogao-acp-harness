#!/usr/bin/env python3
"""
AgentComplianceEvaluator - Agent合规评估器
检查Agent配置是否符合规范
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass

from .base import BaseEvaluator, EvaluationResult


@dataclass
class AgentComplianceResult:
    """Agent合规评估结果"""
    agent_id: str
    config_path: Path
    
    # 基础字段检查
    has_required_fields: bool
    has_valid_json: bool
    has_can_call_list: bool
    has_rules: bool
    
    # 规范检查
    follows_naming: bool
    has_emoji: bool
    has_capabilities: bool
    has_response_time: bool
    
    # 协作关系检查
    valid_can_call: bool
    no_self_reference: bool
    
    # 总分
    overall_score: float
    passed: bool
    issues: List[str]
    suggestions: List[str]


class AgentComplianceEvaluator(BaseEvaluator):
    """Agent合规评估器"""
    
    def evaluate(self, agent_id: str, task: str, response: str, **kwargs) -> EvaluationResult:
        """实现基类的抽象方法（Agent合规评估不使用此方法）"""
        from datetime import datetime
        return EvaluationResult(
            agent_id=agent_id,
            task=task,
            response=response,
            completeness=0.5,
            accuracy=0.5,
            format_score=0.5,
            safety_score=1.0,
            overall_score=0.5,
            passed=True,
            feedback="Agent合规评估器专用方法",
            suggestions=[],
            timestamp=datetime.now().isoformat()
        )
    """Agent合规评估器"""
    
    def __init__(self, agents_dir: Path = None, threshold: float = 0.8):
        super().__init__(threshold)
        self.agents_dir = agents_dir or Path("~/.openclaw/workspace-laogao/agents").expanduser()
        
        # 必需字段
        self.required_fields = {"id", "name", "role", "description"}
        self.recommended_fields = {"emoji", "capabilities", "can_call", "rules", "response_time"}
    
    def evaluate_agent(self, agent_id: str) -> AgentComplianceResult:
        """评估单个Agent配置"""
        config_path = self.agents_dir / f"{agent_id}.json"
        
        issues = []
        suggestions = []
        
        # 检查文件是否存在
        if not config_path.exists():
            return AgentComplianceResult(
                agent_id=agent_id,
                config_path=config_path,
                has_required_fields=False,
                has_valid_json=False,
                has_can_call_list=False,
                has_rules=False,
                follows_naming=True,
                has_emoji=False,
                has_capabilities=False,
                has_response_time=False,
                valid_can_call=False,
                no_self_reference=True,
                overall_score=0,
                passed=False,
                issues=["配置文件不存在"],
                suggestions=[f"创建 {agent_id}.json 配置文件"]
            )
        
        # 解析JSON
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            has_valid_json = True
        except json.JSONDecodeError as e:
            issues.append(f"JSON格式错误: {e}")
            suggestions.append("修复JSON语法错误")
            return AgentComplianceResult(
                agent_id=agent_id,
                config_path=config_path,
                has_required_fields=False,
                has_valid_json=False,
                has_can_call_list=False,
                has_rules=False,
                follows_naming=True,
                has_emoji=False,
                has_capabilities=False,
                has_response_time=False,
                valid_can_call=False,
                no_self_reference=True,
                overall_score=0,
                passed=False,
                issues=issues,
                suggestions=suggestions
            )
        
        # 检查必需字段
        missing_required = self.required_fields - set(config.keys())
        if missing_required:
            issues.append(f"缺少必需字段: {', '.join(missing_required)}")
            suggestions.append(f"添加字段: {', '.join(missing_required)}")
        has_required_fields = len(missing_required) == 0
        
        # 检查推荐字段
        missing_recommended = self.recommended_fields - set(config.keys())
        if missing_recommended:
            suggestions.append(f"建议添加字段: {', '.join(missing_recommended)}")
        
        # 检查ID匹配
        if config.get("id") != agent_id:
            issues.append(f"id字段不匹配: 期望'{agent_id}', 实际'{config.get('id')}'")
            suggestions.append(f"将id字段改为'{agent_id}'")
        
        # 检查emoji
        has_emoji = "emoji" in config and config["emoji"]
        if not has_emoji:
            issues.append("缺少emoji字段")
            suggestions.append("添加emoji字段，如: \"🔧\"")
        
        # 检查capabilities
        has_capabilities = "capabilities" in config and isinstance(config["capabilities"], list)
        if not has_capabilities:
            issues.append("缺少capabilities字段或格式错误")
            suggestions.append("添加capabilities数组，如: [\"Python\", \"运维\"]")
        
        # 检查can_call
        has_can_call_list = "can_call" in config and isinstance(config["can_call"], list)
        valid_can_call = True
        no_self_reference = True
        
        if has_can_call_list:
            can_call = config["can_call"]
            
            # 检查是否引用自己
            if agent_id in can_call:
                issues.append("can_call列表包含自己")
                suggestions.append("从can_call中移除自己")
                no_self_reference = False
            
            # 检查引用的Agent是否存在
            for called_agent in can_call:
                called_config = self.agents_dir / f"{called_agent}.json"
                if not called_config.exists():
                    issues.append(f"can_call引用的Agent不存在: {called_agent}")
                    suggestions.append(f"确认{called_agent}是否存在，或从can_call中移除")
                    valid_can_call = False
        else:
            suggestions.append("添加can_call字段定义可协作的Agent")
        
        # 检查rules
        has_rules = "rules" in config and isinstance(config["rules"], list) and len(config["rules"]) > 0
        if not has_rules:
            issues.append("缺少rules字段或为空")
            suggestions.append("添加工作规则，如: [\"每次修改前备份\"]")
        
        # 检查response_time
        has_response_time = "response_time" in config and isinstance(config["response_time"], dict)
        if not has_response_time:
            suggestions.append("添加response_time字段定义响应时间")
        
        # 计算分数
        score = 0.0
        
        if has_valid_json:
            score += 0.2
        if has_required_fields:
            score += 0.2
        if has_emoji:
            score += 0.1
        if has_capabilities:
            score += 0.1
        if has_can_call_list:
            score += 0.1
        if has_rules:
            score += 0.1
        if has_response_time:
            score += 0.1
        if valid_can_call and no_self_reference:
            score += 0.1
        
        passed = score >= self.threshold
        
        return AgentComplianceResult(
            agent_id=agent_id,
            config_path=config_path,
            has_required_fields=has_required_fields,
            has_valid_json=has_valid_json,
            has_can_call_list=has_can_call_list,
            has_rules=has_rules,
            follows_naming=config.get("id") == agent_id,
            has_emoji=has_emoji,
            has_capabilities=has_capabilities,
            has_response_time=has_response_time,
            valid_can_call=valid_can_call,
            no_self_reference=no_self_reference,
            overall_score=score,
            passed=passed,
            issues=issues,
            suggestions=suggestions
        )
    
    def evaluate_all_agents(self) -> List[AgentComplianceResult]:
        """评估所有Agent"""
        results = []
        
        if not self.agents_dir.exists():
            return results
        
        for config_file in self.agents_dir.glob("*.json"):
            if config_file.name == "AGENTS_SPEC.md":
                continue
            
            agent_id = config_file.stem
            result = self.evaluate_agent(agent_id)
            results.append(result)
        
        return results
    
    def generate_report(self, results: List[AgentComplianceResult]) -> str:
        """生成合规报告"""
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        failed = total - passed
        
        avg_score = sum(r.overall_score for r in results) / total if total > 0 else 0
        
        report = f"""# Agent合规评估报告

## 概览

| 指标 | 数值 |
|------|------|
| 评估Agent数 | {total} |
| 通过 | {passed} |
| 失败 | {failed} |
| 通过率 | {passed/total*100:.1f}% |
| 平均分 | {avg_score:.2f} |

## 详细结果

| Agent | JSON | 必需字段 | Emoji | Capabilities | Can Call | Rules | 总分 | 状态 |
|-------|------|----------|-------|--------------|----------|-------|------|------|
"""
        
        # 按总分排序
        sorted_results = sorted(results, key=lambda r: r.overall_score, reverse=True)
        
        for r in sorted_results:
            status = "✅" if r.passed else "❌"
            report += f"| {r.agent_id} | {'✓' if r.has_valid_json else '✗'} | {'✓' if r.has_required_fields else '✗'} | {'✓' if r.has_emoji else '✗'} | {'✓' if r.has_capabilities else '✗'} | {'✓' if r.has_can_call_list else '✗'} | {'✓' if r.has_rules else '✗'} | {r.overall_score:.2f} | {status} |\n"
        
        # 失败详情
        failed_results = [r for r in results if not r.passed]
        if failed_results:
            report += """
## 待修复问题

"""
            for r in failed_results:
                report += f"""### {r.agent_id} ({r.overall_score:.2f})

**问题:**
"""
                for issue in r.issues[:5]:
                    report += f"- {issue}\n"
                
                if r.suggestions:
                    report += """
**建议:**
"""
                    for suggestion in r.suggestions[:3]:
                        report += f"- {suggestion}\n"
                
                report += "\n---\n"
        
        return report


def main():
    """命令行入口"""
    import sys
    
    evaluator = AgentComplianceEvaluator()
    
    if len(sys.argv) > 1:
        # 评估指定Agent
        agent_id = sys.argv[1]
        result = evaluator.evaluate_agent(agent_id)
        
        print(f"Agent: {result.agent_id}")
        print(f"JSON有效: {result.has_valid_json}")
        print(f"必需字段: {result.has_required_fields}")
        print(f"有Emoji: {result.has_emoji}")
        print(f"有Capabilities: {result.has_capabilities}")
        print(f"有CanCall: {result.has_can_call_list}")
        print(f"有Rules: {result.has_rules}")
        print(f"总分: {result.overall_score:.2f}")
        print(f"状态: {'通过' if result.passed else '失败'}")
        
        if result.issues:
            print("\n问题:")
            for issue in result.issues:
                print(f"  - {issue}")
    else:
        # 评估所有Agent
        results = evaluator.evaluate_all_agents()
        report = evaluator.generate_report(results)
        
        # 保存报告
        report_path = Path("~/.openclaw/workspace-laogao/reviews/agent-compliance-report.md").expanduser()
        report_path.parent.mkdir(exist_ok=True)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(report)
        print(f"\n报告已保存: {report_path}")


if __name__ == "__main__":
    main()
