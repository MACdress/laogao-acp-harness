"""
ContextBuilder - OpenClaw ACP Harness 动态上下文构建模块

使用示例:
    from contexts import build_context
    
    # 构建上下文
    context = build_context(
        agent_id="laogao",
        task="修复技能配置文件中的错误"
    )
    
    # 使用上下文
    print(context["agent_profile"]["name"])  # 老高
    print(context["relevant_skills"])  # 相关技能列表
"""

from .context_builder import ContextBuilder, build_context
from .tool_orchestrator import ToolOrchestrator, select_tools_for_task, recommend_tools, ToolScore
from .memory_system import MemorySystem, create_today_memory, record_decision, record_task, get_memory_summary, check_memory_status
from .daily_review import DailyReview, generate_daily_review, generate_daily_review_markdown, save_daily_review
from .rule_auto_updater import RuleAutoUpdater, check_and_update_rules, get_rules_summary
from .feedback_collector import FeedbackCollector, collect_feedback, get_feedback_report

__all__ = [
    "ContextBuilder", 
    "build_context",
    "ToolOrchestrator",
    "select_tools_for_task",
    "recommend_tools",
    "ToolScore",
    "MemorySystem",
    "create_today_memory",
    "record_decision",
    "record_task",
    "get_memory_summary",
    "check_memory_status",
    "DailyReview",
    "generate_daily_review",
    "generate_daily_review_markdown",
    "save_daily_review",
    "RuleAutoUpdater",
    "check_and_update_rules",
    "get_rules_summary",
    "FeedbackCollector",
    "collect_feedback",
    "get_feedback_report",
]
