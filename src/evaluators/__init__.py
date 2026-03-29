"""
OpenClaw Evaluator 评估器体系

使用示例:
    from evaluators import run_full_evaluation
    
    # 运行完整评估
    results = run_full_evaluation()
    print(results.summary)
"""

from .base import BaseEvaluator, EvaluationResult, AgentResponseEvaluator
from .skill_evaluator import SkillEvaluator, SkillEvaluationResult
from .agent_compliance_evaluator import AgentComplianceEvaluator, AgentComplianceResult

__all__ = [
    "BaseEvaluator",
    "EvaluationResult", 
    "AgentResponseEvaluator",
    "SkillEvaluator",
    "SkillEvaluationResult",
    "AgentComplianceEvaluator",
    "AgentComplianceResult",
    "run_full_evaluation"
]


def run_full_evaluation(workspace_dir: str = None) -> dict:
    """
    运行完整评估
    
    评估内容:
    1. 所有技能质量
    2. 所有Agent合规性
    
    Returns:
        评估结果汇总
    """
    from pathlib import Path
    
    workspace = Path(workspace_dir or "~/.openclaw/workspace-laogao").expanduser()
    
    print("=" * 60)
    print("OpenClaw ACP Harness - 完整质量评估")
    print("=" * 60)
    
    # 1. 评估技能
    print("\n📦 评估技能质量...")
    skill_evaluator = SkillEvaluator(skills_dir=workspace / "skills")
    skill_results = skill_evaluator.evaluate_all_skills()
    
    skill_passed = sum(1 for r in skill_results if r.passed)
    skill_total = len(skill_results)
    skill_avg = sum(r.overall_score for r in skill_results) / skill_total if skill_total > 0 else 0
    
    print(f"  技能: {skill_passed}/{skill_total} 通过, 平均分: {skill_avg:.2f}")
    
    # 2. 评估Agent合规
    print("\n🤖 评估Agent合规...")
    agent_evaluator = AgentComplianceEvaluator(agents_dir=workspace / "agents")
    agent_results = agent_evaluator.evaluate_all_agents()
    
    agent_passed = sum(1 for r in agent_results if r.passed)
    agent_total = len(agent_results)
    agent_avg = sum(r.overall_score for r in agent_results) / agent_total if agent_total > 0 else 0
    
    print(f"  Agent: {agent_passed}/{agent_total} 通过, 平均分: {agent_avg:.2f}")
    
    # 生成汇总报告
    print("\n📊 生成报告...")
    
    summary = f"""# ACP Harness 质量评估报告

生成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 概览

| 组件 | 通过 | 总数 | 通过率 | 平均分 |
|------|------|------|--------|--------|
| 技能 | {skill_passed} | {skill_total} | {skill_passed/skill_total*100:.1f}% | {skill_avg:.2f} |
| Agent | {agent_passed} | {agent_total} | {agent_passed/agent_total*100:.1f}% | {agent_avg:.2f} |
| **总计** | **{skill_passed + agent_passed}** | **{skill_total + agent_total}** | **{(skill_passed + agent_passed)/(skill_total + agent_total)*100:.1f}%** | **{(skill_avg + agent_avg)/2:.2f}** |

## 质量门禁

"""
    
    overall_pass = skill_avg >= 0.8 and agent_avg >= 0.8
    
    if overall_pass:
        summary += "✅ **通过** - 所有组件平均分 >= 0.8\n"
    else:
        summary += "❌ **未通过** - 存在组件平均分 < 0.8\n"
        if skill_avg < 0.8:
            summary += f"- 技能平均分 {skill_avg:.2f} < 0.8\n"
        if agent_avg < 0.8:
            summary += f"- Agent平均分 {agent_avg:.2f} < 0.8\n"
    
    summary += """
## 详细报告

- [技能质量报告](./skill-evaluation-report.md)
- [Agent合规报告](./agent-compliance-report.md)

---

*由 ACP Harness Evaluator 自动生成*
"""
    
    # 保存报告
    reports_dir = workspace / "reviews"
    reports_dir.mkdir(exist_ok=True)
    
    summary_path = reports_dir / "harness-quality-report.md"
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    # 保存技能报告
    skill_report = skill_evaluator.generate_report(skill_results)
    skill_report_path = reports_dir / "skill-evaluation-report.md"
    with open(skill_report_path, 'w', encoding='utf-8') as f:
        f.write(skill_report)
    
    # 保存Agent报告
    agent_report = agent_evaluator.generate_report(agent_results)
    agent_report_path = reports_dir / "agent-compliance-report.md"
    with open(agent_report_path, 'w', encoding='utf-8') as f:
        f.write(agent_report)
    
    print(f"\n✅ 报告已保存:")
    print(f"  - {summary_path}")
    print(f"  - {skill_report_path}")
    print(f"  - {agent_report_path}")
    
    return {
        "summary": summary,
        "skill_results": skill_results,
        "agent_results": agent_results,
        "overall_pass": overall_pass,
        "reports": {
            "summary": str(summary_path),
            "skills": str(skill_report_path),
            "agents": str(agent_report_path)
        }
    }


if __name__ == "__main__":
    run_full_evaluation()
