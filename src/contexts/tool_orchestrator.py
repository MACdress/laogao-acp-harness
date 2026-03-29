#!/usr/bin/env python3
"""
ToolOrchestrator - 工具链编排器
智能选择和排序工具，提供最优工具子集
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import re


@dataclass
class ToolScore:
    """工具评分结果"""
    tool_name: str
    relevance_score: float  # 相关性分数 0-1
    success_rate: float     # 历史成功率 0-1
    avg_response_time: float  # 平均响应时间(秒)
    complexity_score: float   # 复杂度 0-1 (越低越好)
    final_score: float        # 最终综合分数
    reason: str               # 推荐理由


class ToolOrchestrator:
    """工具链编排器 - 为任务精选最优工具子集"""
    
    def __init__(self, workspace_dir: str = None):
        self.workspace_dir = Path(workspace_dir or os.path.expanduser("~/.openclaw/workspace-laogao"))
        self.skills_dir = self.workspace_dir / "skills"
        self.learnings_dir = self.workspace_dir / ".learnings"
        self.evaluations_file = self.learnings_dir / "evaluations.jsonl"
        
        # 工具使用统计缓存
        self._tool_stats_cache = None
        self._cache_timestamp = None
        
    def select_tools(self, task: str, max_tools: int = 5) -> List[ToolScore]:
        """
        为任务选择最优工具子集
        
        Args:
            task: 任务描述
            max_tools: 最多返回的工具数量
            
        Returns:
            按分数排序的工具评分列表
        """
        # 1. 语义搜索获取相关工具
        candidate_tools = self.semantic_search_tools(task)
        
        # 2. 获取工具统计信息
        tool_stats = self.get_tool_statistics()
        
        # 3. 计算每个工具的综合分数
        scored_tools = []
        for tool_name in candidate_tools:
            score = self.calculate_tool_score(tool_name, task, tool_stats)
            scored_tools.append(score)
        
        # 4. 按最终分数排序
        scored_tools.sort(key=lambda x: x.final_score, reverse=True)
        
        # 5. 返回Top N
        return scored_tools[:max_tools]
    
    def semantic_search_tools(self, task: str) -> List[str]:
        """
        语义搜索：根据任务内容找到相关工具
        
        当前实现：基于关键词+描述匹配
        未来升级：使用embedding向量相似度
        """
        task_lower = task.lower()
        
        # 工具语义映射（工具名 -> 相关概念集合）
        tool_semantics = {
            # 飞书生态
            "feishu-bitable": {
                "keywords": ["多维表格", "bitable", "表格", "数据", "记录", "字段", "视图", "筛选"],
                "concepts": ["database", "表格管理", "数据存储", "结构化数据"],
                "use_cases": ["创建数据表", "管理记录", "批量导入数据"]
            },
            "feishu-calendar": {
                "keywords": ["日历", "日程", "会议", "时间", "预约", "忙闲", "参会人"],
                "concepts": ["schedule", "时间管理", "会议安排"],
                "use_cases": ["创建会议", "查看日程", "预约时间"]
            },
            "feishu-task": {
                "keywords": ["任务", "待办", "todo", "清单", "子任务", "任务清单"],
                "concepts": ["task management", "待办事项", "工作跟踪"],
                "use_cases": ["创建任务", "分配任务", "跟踪进度"]
            },
            "feishu-create-doc": {
                "keywords": ["文档", "创建文档", "飞书文档", "云文档", "markdown"],
                "concepts": ["document", "文档创作", "知识管理"],
                "use_cases": ["创建文档", "更新文档", "文档协作"]
            },
            "feishu-fetch-doc": {
                "keywords": ["读取文档", "获取文档", "文档内容", "解析文档"],
                "concepts": ["document reading", "内容获取"],
                "use_cases": ["读取飞书文档", "解析文档内容"]
            },
            "feishu-sheet": {
                "keywords": ["电子表格", "sheet", "excel", "表格数据", "单元格"],
                "concepts": ["spreadsheet", "表格计算", "数据分析"],
                "use_cases": ["读写表格", "数据分析", "报表生成"]
            },
            "feishu-im-read": {
                "keywords": ["消息", "聊天记录", "历史消息", "话题", "搜索消息"],
                "concepts": ["message", "聊天记录", "沟通历史"],
                "use_cases": ["获取聊天记录", "搜索消息", "下载文件"]
            },
            "feishu-chat": {
                "keywords": ["群聊", "群组", "群成员", "chat", "群组管理"],
                "concepts": ["group chat", "群组管理", "团队协作"],
                "use_cases": ["搜索群组", "获取群信息", "管理群成员"]
            },
            "feishu-search-user": {
                "keywords": ["搜索用户", "员工", "找人", "用户信息"],
                "concepts": ["user search", "人员查找", "组织架构"],
                "use_cases": ["查找员工", "获取用户信息"]
            },
            
            # 搜索与信息获取
            "baidu-search": {
                "keywords": ["搜索", "百度", "查找", "查询", "信息获取"],
                "concepts": ["search engine", "信息检索", "网络搜索"],
                "use_cases": ["搜索资料", "查询信息", "调研"]
            },
            "tavily-search": {
                "keywords": ["搜索", "tavily", "ai搜索", "智能搜索"],
                "concepts": ["ai search", "智能检索", "深度搜索"],
                "use_cases": ["深度调研", "资料收集", "信息整合"]
            },
            "web_fetch": {
                "keywords": ["抓取网页", "fetch", "网页内容", "url"],
                "concepts": ["web scraping", "内容抓取", "页面解析"],
                "use_cases": ["获取网页内容", "文章抓取"]
            },
            
            # 文档与知识管理
            "notion": {
                "keywords": ["notion", "笔记", "知识库", "wiki", "页面"],
                "concepts": ["knowledge base", "笔记管理", "知识管理"],
                "use_cases": ["创建笔记", "管理知识库", "文档协作"]
            },
            "summarize": {
                "keywords": ["总结", "摘要", "summarize", "概括", "提炼"],
                "concepts": ["summarization", "内容提炼", "信息压缩"],
                "use_cases": ["文章总结", "会议摘要", "报告提炼"]
            },
            
            # 通信与邮件
            "gmail": {
                "keywords": ["邮件", "email", "gmail", "发邮件", "收件箱"],
                "concepts": ["email", "邮件管理", "通信"],
                "use_cases": ["发送邮件", "管理邮件", "邮件搜索"]
            },
            "message": {
                "keywords": ["发消息", "发送", "通知", "回复"],
                "concepts": ["messaging", "即时通讯", "消息推送"],
                "use_cases": ["发送消息", "回复消息", "群通知"]
            },
            
            # 浏览器自动化
            "playwright-mcp": {
                "keywords": ["浏览器", "自动化", "网页", "截图", "点击", "填写表单"],
                "concepts": ["browser automation", "web automation", "ui testing"],
                "use_cases": ["网页操作", "自动化测试", "数据抓取"]
            },
            "browser": {
                "keywords": ["浏览器", "浏览", "网页", "导航", "点击"],
                "concepts": ["browser control", "网页浏览", "页面操作"],
                "use_cases": ["打开网页", "页面交互", "截图"]
            },
            
            # 开发与部署
            "clawhub": {
                "keywords": ["skill", "技能", "安装", "clawhub", "技能包"],
                "concepts": ["skill management", "技能管理", "包管理"],
                "use_cases": ["安装技能", "更新技能", "管理技能"]
            },
            "skill-creator": {
                "keywords": ["创建技能", "skill", "author", "技能开发"],
                "concepts": ["skill development", "技能创作", "工具开发"],
                "use_cases": ["创建新技能", "改进技能", "技能审核"]
            },
            "exec": {
                "keywords": ["执行命令", "shell", "bash", "命令行", "脚本"],
                "concepts": ["command execution", "系统命令", "脚本执行"],
                "use_cases": ["运行命令", "执行脚本", "系统操作"]
            },
            
            # 设计与前端
            "frontend-design-3": {
                "keywords": ["前端", "设计", "ui", "界面", "html", "css", "网页设计"],
                "concepts": ["frontend design", "ui design", "web design"],
                "use_cases": ["界面设计", "前端开发", "视觉设计"]
            },
            "ui-ux-pro-max": {
                "keywords": ["ui", "ux", "设计", "界面", "用户体验", "交互设计"],
                "concepts": ["ui/ux design", "用户体验设计", "交互设计"],
                "use_cases": ["ux设计", "界面优化", "用户研究"]
            },
            
            # 媒体处理
            "video-frames": {
                "keywords": ["视频", "帧提取", "ffmpeg", "视频处理", "截图"],
                "concepts": ["video processing", "帧提取", "视频编辑"],
                "use_cases": ["提取视频帧", "视频剪辑", "视频分析"]
            },
            "tts": {
                "keywords": ["语音", "tts", "文字转语音", "朗读", "语音合成"],
                "concepts": ["text to speech", "语音合成", "音频生成"],
                "use_cases": ["生成语音", "语音播报", "音频内容"]
            },
            
            # 系统与运维
            "healthcheck": {
                "keywords": ["安全检查", "安全", "防火墙", "ssh", "系统加固"],
                "concepts": ["security", "系统安全", "安全审计"],
                "use_cases": ["安全审计", "系统加固", "风险评估"]
            },
            "node-connect": {
                "keywords": ["节点", "连接", "配对", "qr", "设备连接"],
                "concepts": ["node connection", "设备配对", "远程连接"],
                "use_cases": ["连接设备", "配对节点", "远程访问"]
            },
            
            # AI与LLM
            "local-llm-rag": {
                "keywords": ["rag", "本地模型", "ollama", "向量数据库", "知识库"],
                "concepts": ["rag", "检索增强", "本地llm", "向量搜索"],
                "use_cases": ["搭建rag系统", "本地知识库", "文档问答"]
            },
            "notebooklm-export": {
                "keywords": ["notebooklm", "导出", "音频", "播客", "笔记"],
                "concepts": ["notebooklm", "内容导出", "音频生成"],
                "use_cases": ["导出notebooklm内容", "处理播客", "笔记整理"]
            },
            
            # 其他工具
            "weather": {
                "keywords": ["天气", "forecast", "温度", "气象", "wttr"],
                "concepts": ["weather", "天气预报", "气象信息"],
                "use_cases": ["查询天气", "获取预报", "气象数据"]
            },
            "canvas": {
                "keywords": ["canvas", "画板", "截图", "展示", "ui预览"],
                "concepts": ["canvas", "可视化", "界面展示"],
                "use_cases": ["展示界面", "截图预览", "可视化"]
            },
            "sessions_spawn": {
                "keywords": ["子代理", "subagent", "spawn", "会话", "并行"],
                "concepts": ["subagent", "子任务", "并行处理"],
                "use_cases": ["创建子代理", "并行任务", "分布式处理"]
            },
        }
        
        # 计算每个工具的相关性分数
        tool_scores = {}
        
        for tool_name, semantics in tool_semantics.items():
            score = 0.0
            matched_concepts = []
            
            # 关键词匹配（权重：2）
            for keyword in semantics["keywords"]:
                if keyword in task_lower:
                    score += 2.0
                    matched_concepts.append(f"关键词:{keyword}")
            
            # 概念匹配（权重：1.5）- 需要更精确的匹配
            for concept in semantics["concepts"]:
                concept_parts = concept.lower().split()
                for part in concept_parts:
                    if len(part) > 2 and part in task_lower:
                        score += 1.5
                        matched_concepts.append(f"概念:{concept}")
                        break
            
            # 用例匹配（权重：3）- 最精确的匹配
            for use_case in semantics["use_cases"]:
                if use_case in task:
                    score += 3.0
                    matched_concepts.append(f"用例:{use_case}")
            
            if score > 0:
                tool_scores[tool_name] = {
                    "score": score,
                    "matched": matched_concepts
                }
        
        # 按分数排序，返回工具名列表
        sorted_tools = sorted(tool_scores.items(), key=lambda x: x[1]["score"], reverse=True)
        return [tool[0] for tool in sorted_tools]
    
    def get_tool_statistics(self) -> Dict[str, Dict[str, Any]]:
        """
        获取工具使用统计信息
        
        从evaluations.jsonl解析历史使用数据
        """
        # 检查缓存是否有效（5分钟）
        if self._tool_stats_cache and self._cache_timestamp:
            if (datetime.now() - self._cache_timestamp).seconds < 300:
                return self._tool_stats_cache
        
        stats = {}
        
        if not self.evaluations_file.exists():
            # 返回默认统计
            return self._get_default_stats()
        
        try:
            with open(self.evaluations_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                        tool_name = record.get("tool_name") or record.get("skill_name")
                        if not tool_name:
                            continue
                        
                        if tool_name not in stats:
                            stats[tool_name] = {
                                "total_calls": 0,
                                "successful_calls": 0,
                                "failed_calls": 0,
                                "total_response_time": 0,
                                "avg_score": 0,
                                "scores": []
                            }
                        
                        stats[tool_name]["total_calls"] += 1
                        
                        # 检查是否成功
                        success = record.get("success", False)
                        if success or record.get("passed", False):
                            stats[tool_name]["successful_calls"] += 1
                        else:
                            stats[tool_name]["failed_calls"] += 1
                        
                        # 响应时间
                        response_time = record.get("response_time", 0)
                        stats[tool_name]["total_response_time"] += response_time
                        
                        # 分数
                        score = record.get("score") or record.get("overall_score", 0)
                        if score:
                            stats[tool_name]["scores"].append(score)
                    
                    except json.JSONDecodeError:
                        continue
            
            # 计算平均值
            for tool_name, tool_stats in stats.items():
                if tool_stats["total_calls"] > 0:
                    tool_stats["success_rate"] = tool_stats["successful_calls"] / tool_stats["total_calls"]
                    tool_stats["avg_response_time"] = tool_stats["total_response_time"] / tool_stats["total_calls"]
                else:
                    tool_stats["success_rate"] = 0.5  # 默认50%
                    tool_stats["avg_response_time"] = 5.0  # 默认5秒
                
                if tool_stats["scores"]:
                    tool_stats["avg_score"] = sum(tool_stats["scores"]) / len(tool_stats["scores"])
                else:
                    tool_stats["avg_score"] = 0.7  # 默认0.7
        
        except Exception as e:
            print(f"Error loading tool statistics: {e}")
            return self._get_default_stats()
        
        # 更新缓存
        self._tool_stats_cache = stats
        self._cache_timestamp = datetime.now()
        
        return stats
    
    def _get_default_stats(self) -> Dict[str, Dict[str, Any]]:
        """返回默认工具统计"""
        return {
            "default": {
                "success_rate": 0.8,
                "avg_response_time": 3.0,
                "avg_score": 0.75,
                "total_calls": 1,
            }
        }
    
    def calculate_tool_score(self, tool_name: str, task: str, tool_stats: Dict) -> ToolScore:
        """
        计算工具综合评分
        
        评分维度：
        - 相关性 (40%): 与任务的匹配程度
        - 成功率 (30%): 历史成功率
        - 响应时间 (15%): 平均响应时间（越短越好）
        - 复杂度 (15%): 工具复杂度（越低越好）
        """
        stats = tool_stats.get(tool_name, tool_stats.get("default", {}))
        
        # 1. 相关性分数 (基于语义搜索的原始分数，归一化到0-1)
        relevance_score = min(1.0, stats.get("relevance_score", 0.5))
        
        # 2. 成功率 (0-1)
        success_rate = stats.get("success_rate", 0.8)
        
        # 3. 响应时间分数 (响应时间越短越好，超过10秒开始扣分)
        avg_response_time = stats.get("avg_response_time", 5.0)
        response_time_score = max(0, 1.0 - (avg_response_time / 10.0))
        
        # 4. 复杂度分数 (基于工具名称和描述估算)
        complexity_score = self._estimate_complexity(tool_name)
        
        # 计算最终分数 (加权平均)
        final_score = (
            relevance_score * 0.40 +
            success_rate * 0.30 +
            response_time_score * 0.15 +
            (1.0 - complexity_score) * 0.15  # 复杂度越低越好
        )
        
        # 生成推荐理由
        reasons = []
        if relevance_score > 0.8:
            reasons.append("高度相关")
        if success_rate > 0.9:
            reasons.append("高成功率")
        if avg_response_time < 2.0:
            reasons.append("响应快速")
        if complexity_score < 0.3:
            reasons.append("简单易用")
        
        reason = "、".join(reasons) if reasons else "综合评分优选"
        
        return ToolScore(
            tool_name=tool_name,
            relevance_score=relevance_score,
            success_rate=success_rate,
            avg_response_time=avg_response_time,
            complexity_score=complexity_score,
            final_score=final_score,
            reason=reason
        )
    
    def _estimate_complexity(self, tool_name: str) -> float:
        """估算工具复杂度 (0-1)"""
        # 基于工具名称关键词估算复杂度
        complexity_indicators = {
            "high": ["mcp", "orchestrator", "rag", "vector", "embedding"],
            "medium": ["calendar", "task", "bitable", "sheet", "doc"],
            "low": ["search", "fetch", "weather", "tts", "exec"]
        }
        
        tool_lower = tool_name.lower()
        
        for indicator in complexity_indicators["high"]:
            if indicator in tool_lower:
                return 0.8
        
        for indicator in complexity_indicators["medium"]:
            if indicator in tool_lower:
                return 0.5
        
        for indicator in complexity_indicators["low"]:
            if indicator in tool_lower:
                return 0.3
        
        return 0.5  # 默认中等复杂度
    
    def get_tool_recommendation(self, task: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        获取工具推荐（带解释）
        
        Returns:
            {
                "selected_tools": [...],
                "reasoning": "...",
                "alternatives": [...]
            }
        """
        scored_tools = self.select_tools(task, max_tools=5)
        
        if not scored_tools:
            return {
                "selected_tools": [],
                "reasoning": "未找到匹配的工具",
                "alternatives": []
            }
        
        # 选中的工具
        selected = scored_tools[:3]  # 前3个为推荐
        alternatives = scored_tools[3:]  # 其余为备选
        
        # 生成推荐理由
        reasoning_parts = [f"基于任务'{task[:50]}...'的分析："]
        for tool in selected:
            reasoning_parts.append(
                f"- {tool.tool_name}: {tool.reason} (综合得分: {tool.final_score:.2f})"
            )
        
        return {
            "selected_tools": [asdict(t) for t in selected],
            "reasoning": "\n".join(reasoning_parts),
            "alternatives": [asdict(t) for t in alternatives]
        }


# 便捷函数
def select_tools_for_task(task: str, max_tools: int = 5) -> List[ToolScore]:
    """快速选择工具的便捷函数"""
    orchestrator = ToolOrchestrator()
    return orchestrator.select_tools(task, max_tools)


def recommend_tools(task: str) -> Dict[str, Any]:
    """获取带解释的推荐"""
    orchestrator = ToolOrchestrator()
    return orchestrator.get_tool_recommendation(task)


if __name__ == "__main__":
    # 测试
    import sys
    
    if len(sys.argv) >= 2:
        task = sys.argv[1]
    else:
        task = "创建一个飞书多维表格来管理项目任务"
    
    print(f"任务: {task}\n")
    
    recommendation = recommend_tools(task)
    print("推荐工具:")
    for tool in recommendation["selected_tools"]:
        print(f"  - {tool['tool_name']}: {tool['reason']} (得分: {tool['final_score']:.2f})")
    
    print(f"\n推荐理由:\n{recommendation['reasoning']}")