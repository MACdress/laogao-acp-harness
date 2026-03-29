#!/usr/bin/env python3
"""
测试 Context 模块
"""

import sys
sys.path.insert(0, '../src')

from contexts import (
    build_context,
    ToolOrchestrator,
    MemorySystem,
    DailyReview,
    RuleAutoUpdater,
    FeedbackCollector
)


def test_context_builder():
    """测试 ContextBuilder"""
    print("=== 测试 ContextBuilder ===")
    
    ctx = build_context("laogao", "修复技能配置文件")
    
    assert "agent_profile" in ctx
    assert "relevant_skills" in ctx
    assert "recent_memory" in ctx
    
    print(f"✓ Agent: {ctx['agent_profile'].get('name')}")
    print(f"✓ 相关技能: {len(ctx['relevant_skills'])} 个")
    print(f"✓ 近期记忆: {len(ctx['recent_memory'])} 条")
    print()


def test_tool_orchestrator():
    """测试 ToolOrchestrator"""
    print("=== 测试 ToolOrchestrator ===")
    
    to = ToolOrchestrator()
    tools = to.select_tools("创建飞书多维表格管理任务", max_tools=3)
    
    assert len(tools) > 0
    
    for tool in tools:
        print(f"✓ {tool.tool_name}: 得分={tool.final_score:.2f}")
    print()


def test_memory_system():
    """测试 MemorySystem"""
    print("=== 测试 MemorySystem ===")
    
    ms = MemorySystem()
    
    # 检查健康状态
    health = ms.check_memory_health()
    print(f"✓ 健康状态: {health['status']} (得分: {health['health_score']:.2f})")
    print(f"✓ 记忆文件: {health['short_term'].get('total_files', 0)} 个")
    print()


def test_daily_review():
    """测试 DailyReview"""
    print("=== 测试 DailyReview ===")
    
    dr = DailyReview()
    review = dr.generate('2026-03-29')
    
    print(f"✓ 决策数: {review['summary']['total_decisions']}")
    print(f"✓ 任务数: {review['summary']['total_tasks']}")
    print(f"✓ 改进建议: {len(review['suggestions'])} 条")
    print()


def test_rule_auto_updater():
    """测试 RuleAutoUpdater"""
    print("=== 测试 RuleAutoUpdater ===")
    
    ru = RuleAutoUpdater()
    summary = ru.get_rule_summary()
    
    print(f"✓ 总规则数: {summary['total_rules']}")
    print(f"✓ 自动添加: {summary['auto_added_rules']}")
    print()


def test_feedback_collector():
    """测试 FeedbackCollector"""
    print("=== 测试 FeedbackCollector ===")
    
    fc = FeedbackCollector()
    feedback = fc.collect(days=7)
    metrics = feedback['success_metrics']
    
    print(f"✓ 总任务: {metrics.total_tasks}")
    print(f"✓ 成功任务: {metrics.successful_tasks}")
    print(f"✓ 用户满意度: {metrics.user_satisfaction:.2%}")
    print()


if __name__ == "__main__":
    print("运行 ACP Harness 测试套件\n")
    print("=" * 50)
    print()
    
    try:
        test_context_builder()
        test_tool_orchestrator()
        test_memory_system()
        test_daily_review()
        test_rule_auto_updater()
        test_feedback_collector()
        
        print("=" * 50)
        print("\n✅ 所有测试通过！")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
