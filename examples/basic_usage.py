#!/usr/bin/env python3
"""
ACP Harness 基础使用示例
"""

import sys
sys.path.insert(0, '../src')

from contexts import (
    build_context,
    select_tools_for_task,
    recommend_tools,
    create_today_memory,
    record_decision,
    record_task,
    generate_daily_review_markdown,
    save_daily_review,
    check_and_update_rules,
    get_rules_summary,
    collect_feedback,
    get_feedback_report,
)


def example_context_builder():
    """示例：上下文构建"""
    print("=" * 50)
    print("示例 1: 上下文构建")
    print("=" * 50)
    
    # 为特定Agent和任务构建上下文
    context = build_context(
        agent_id="laogao",
        task="修复技能配置文件中的错误"
    )
    
    print(f"Agent: {context['agent_profile'].get('name')}")
    print(f"相关技能: {[s['name'] for s in context['relevant_skills']]}")
    print(f"近期记忆数: {len(context['recent_memory'])}")
    print(f"活跃计划数: {len(context['active_plans'])}")
    print()


def example_tool_selection():
    """示例：工具选择"""
    print("=" * 50)
    print("示例 2: 工具选择")
    print("=" * 50)
    
    task = "创建一个飞书多维表格来管理项目任务"
    
    # 获取推荐工具
    recommendation = recommend_tools(task)
    
    print(f"任务: {task}")
    print("\n推荐工具:")
    for tool in recommendation["selected_tools"]:
        print(f"  - {tool['tool_name']}: {tool['reason']} (得分: {tool['final_score']:.2f})")
    
    print(f"\n推荐理由:\n{recommendation['reasoning']}")
    print()


def example_memory_management():
    """示例：记忆管理"""
    print("=" * 50)
    print("示例 3: 记忆管理")
    print("=" * 50)
    
    # 创建今日记忆
    memory_file = create_today_memory()
    print(f"创建记忆文件: {memory_file}")
    
    # 记录决策
    record_decision(
        decision="选择使用ContextBuilder构建动态上下文",
        reason="提高Agent响应质量",
        expected="上下文更精准"
    )
    print("✓ 决策已记录")
    
    # 记录任务
    record_task("完成ACP Harness阶段三实现")
    print("✓ 任务已记录")
    print()


def example_daily_review():
    """示例：每日复盘"""
    print("=" * 50)
    print("示例 4: 每日复盘")
    print("=" * 50)
    
    # 生成Markdown复盘报告
    report = generate_daily_review_markdown()
    
    # 保存到文件
    saved_path = save_daily_review()
    print(f"复盘报告已保存: {saved_path}")
    
    # 打印摘要
    print("\n报告摘要:")
    print(report[:500] + "...")
    print()


def example_rule_management():
    """示例：规则管理"""
    print("=" * 50)
    print("示例 5: 规则管理")
    print("=" * 50)
    
    # 获取规则摘要
    summary = get_rules_summary()
    print(f"总规则数: {summary['total_rules']}")
    print(f"自动添加: {summary['auto_added_rules']}")
    print(f"最后更新: {summary['last_update']}")
    
    # 检查并更新规则
    updates = check_and_update_rules()
    if updates:
        print(f"\n发现 {len(updates)} 个需要更新的规则")
        for update in updates:
            print(f"  - {update['rule']}")
    else:
        print("\n暂无需要更新的规则")
    print()


def example_feedback_collection():
    """示例：反馈收集"""
    print("=" * 50)
    print("示例 6: 反馈收集")
    print("=" * 50)
    
    # 收集反馈
    feedback = collect_feedback(days=7)
    metrics = feedback['success_metrics']
    
    print(f"统计周期: 最近{feedback['period_days']}天")
    print(f"总任务: {metrics.total_tasks}")
    print(f"成功任务: {metrics.successful_tasks}")
    print(f"成功率: {metrics.successful_tasks / metrics.total_tasks:.1%}" if metrics.total_tasks > 0 else "N/A")
    print(f"用户满意度: {metrics.user_satisfaction:.1%}")
    
    # 生成反馈报告
    report = get_feedback_report(days=7)
    print(f"\n反馈报告长度: {len(report)} 字符")
    print()


if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 48 + "╗")
    print("║" + " " * 10 + "ACP Harness 使用示例" + " " * 17 + "║")
    print("╚" + "=" * 48 + "╝")
    print("\n")
    
    example_context_builder()
    example_tool_selection()
    example_memory_management()
    example_daily_review()
    example_rule_management()
    example_feedback_collection()
    
    print("=" * 50)
    print("所有示例执行完成！")
    print("=" * 50)
