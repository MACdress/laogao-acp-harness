#!/usr/bin/env python3
"""
ContextBuilder - 动态上下文构建器
根据Agent ID和任务类型，动态构建最优上下文
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta


class ContextBuilder:
    """动态上下文构建器"""
    
    def __init__(self, workspace_dir: str = None):
        self.workspace_dir = Path(workspace_dir or os.path.expanduser("~/.openclaw/workspace-laogao"))
        self.agents_dir = self.workspace_dir / "agents"
        self.skills_dir = self.workspace_dir / "skills"
        self.memory_dir = self.workspace_dir / "memory"
        self.plans_dir = self.workspace_dir / "plans"
        self.docs_dir = self.workspace_dir / "docs"
        
    def build(self, agent_id: str, task: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """
        构建完整上下文
        
        Args:
            agent_id: Agent标识
            task: 当前任务描述
            conversation_history: 对话历史（可选）
            
        Returns:
            完整的上下文字典
        """
        context = {
            "agent_profile": self.load_agent_profile(agent_id),
            "relevant_skills": self.find_relevant_skills(task),
            "conversation_history": conversation_history or [],
            "project_context": self.get_project_context(),
            "user_preferences": self.get_user_prefs(),
            "recent_memory": self.get_recent_memory(),
            "active_plans": self.get_active_plans(),
            "timestamp": datetime.now().isoformat(),
        }
        
        # 根据任务类型添加特定上下文
        context.update(self.get_task_specific_context(task))
        
        return context
    
    def load_agent_profile(self, agent_id: str) -> Dict[str, Any]:
        """加载Agent配置文件"""
        config_path = self.agents_dir / f"{agent_id}.json"
        
        if not config_path.exists():
            return {
                "id": agent_id,
                "name": agent_id,
                "error": f"配置文件不存在: {config_path}"
            }
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            return {
                "id": agent_id,
                "name": agent_id,
                "error": f"JSON解析错误: {e}"
            }
    
    def find_relevant_skills(self, task: str, max_skills: int = 5) -> List[Dict[str, Any]]:
        """
        根据任务内容查找相关技能
        
        使用简单的关键词匹配，未来可以升级为语义搜索
        """
        task_lower = task.lower()
        
        # 技能关键词映射
        skill_keywords = {
            "feishu-bitable": ["多维表格", "bitable", "表格", "数据", "记录"],
            "feishu-calendar": ["日历", "日程", "会议", "时间", "预约"],
            "feishu-task": ["任务", "待办", "todo", "清单"],
            "feishu-create-doc": ["文档", "创建文档", "飞书文档"],
            "baidu-search": ["搜索", "百度", "查找", "查询"],
            "tavily-search": ["搜索", "tavily", "查找"],
            "notion": ["notion", "笔记", "知识库"],
            "gmail": ["邮件", "email", "gmail"],
            "playwright-mcp": ["浏览器", "自动化", "网页", "截图"],
            "summarize": ["总结", "摘要", "summarize"],
            "clawhub": ["skill", "技能", "安装"],
            "frontend-design-3": ["前端", "设计", "ui", "界面"],
            "ui-ux-pro-max": ["ui", "ux", "设计", "界面", "用户体验"],
        }
        
        relevant_skills = []
        
        for skill_name, keywords in skill_keywords.items():
            # 计算匹配分数
            score = sum(2 if kw in task_lower else 0 for kw in keywords)
            
            if score > 0:
                skill_info = self.load_skill_info(skill_name)
                skill_info["relevance_score"] = score
                relevant_skills.append(skill_info)
        
        # 按相关度排序，取前N个
        relevant_skills.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
        return relevant_skills[:max_skills]
    
    def load_skill_info(self, skill_name: str) -> Dict[str, Any]:
        """加载技能信息"""
        skill_path = self.skills_dir / skill_name / "SKILL.md"
        
        if not skill_path.exists():
            return {
                "name": skill_name,
                "exists": False,
                "description": "技能信息未找到"
            }
        
        try:
            with open(skill_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # 解析frontmatter
            description = ""
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    # 简单提取description
                    for line in parts[1].split('\n'):
                        if line.startswith('description:'):
                            description = line.split(':', 1)[1].strip()
                            break
            
            return {
                "name": skill_name,
                "exists": True,
                "description": description or "技能文档",
                "path": str(skill_path)
            }
        except Exception as e:
            return {
                "name": skill_name,
                "exists": True,
                "error": str(e)
            }
    
    def get_project_context(self) -> Dict[str, Any]:
        """获取项目上下文"""
        context = {
            "workspace": str(self.workspace_dir),
            "active_agents": self.list_active_agents(),
            "available_skills": self.list_available_skills(),
        }
        
        # 读取关键项目文件
        key_files = ["SOUL.md", "AGENTS.md", "MEMORY.md", "USER.md"]
        for filename in key_files:
            file_path = self.workspace_dir / filename
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        # 只读取前1000字符作为摘要
                        content = f.read(1000)
                        context[filename.replace('.md', '_summary')] = content[:500] + "..." if len(content) > 500 else content
                except Exception:
                    pass
        
        return context
    
    def list_active_agents(self) -> List[str]:
        """列出所有可用的Agent"""
        agents = []
        if self.agents_dir.exists():
            for f in self.agents_dir.glob("*.json"):
                if f.name != "AGENTS_SPEC.md":
                    agents.append(f.stem)
        return agents
    
    def list_available_skills(self) -> List[str]:
        """列出所有可用技能"""
        skills = []
        if self.skills_dir.exists():
            for d in self.skills_dir.iterdir():
                if d.is_dir() and (d / "SKILL.md").exists():
                    skills.append(d.name)
        return skills
    
    def get_user_prefs(self) -> Dict[str, Any]:
        """获取用户偏好设置"""
        prefs = {
            "timezone": "UTC+8",
            "language": "zh-CN",
        }
        
        # 从USER.md解析
        user_file = self.workspace_dir / "USER.md"
        if user_file.exists():
            try:
                with open(user_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # 简单解析关键信息
                if "UTC+8" in content or "北京时间" in content:
                    prefs["timezone"] = "UTC+8"
                if "简洁直接" in content:
                    prefs["communication_style"] = "concise"
                if "7:00-22:00" in content:
                    prefs["working_hours"] = "07:00-22:00"
                    
            except Exception:
                pass
        
        return prefs
    
    def get_recent_memory(self, days: int = 3) -> List[Dict[str, Any]]:
        """获取近期记忆"""
        memories = []
        
        if not self.memory_dir.exists():
            return memories
        
        # 获取最近N天的记忆文件
        today = datetime.now()
        for i in range(days):
            date = today - timedelta(days=i)
            filename = date.strftime("%Y-%m-%d.md")
            memory_file = self.memory_dir / filename
            
            if memory_file.exists():
                try:
                    with open(memory_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        memories.append({
                            "date": date.strftime("%Y-%m-%d"),
                            "content": content[:1000] + "..." if len(content) > 1000 else content
                        })
                except Exception:
                    pass
        
        return memories
    
    def get_active_plans(self) -> List[Dict[str, Any]]:
        """获取活跃的计划"""
        plans = []
        
        if not self.plans_dir.exists():
            return plans
        
        # 读取plans目录下的所有md文件
        for plan_file in self.plans_dir.glob("*.md"):
            try:
                with open(plan_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # 提取标题（第一个#开头的行）
                title = plan_file.stem
                for line in content.split('\n')[:10]:
                    if line.startswith('# '):
                        title = line[2:].strip()
                        break
                
                plans.append({
                    "filename": plan_file.name,
                    "title": title,
                    "summary": content[:300] + "..." if len(content) > 300 else content
                })
            except Exception:
                pass
        
        return plans
    
    def get_task_specific_context(self, task: str) -> Dict[str, Any]:
        """根据任务类型获取特定上下文"""
        task_lower = task.lower()
        context = {}
        
        # 技能开发相关
        if any(kw in task_lower for kw in ["skill", "技能", "创建技能"]):
            context["skill_development"] = {
                "template_available": (self.skills_dir / "SKILL_TEMPLATE.md").exists(),
                "validation_script": str(self.workspace_dir / "scripts" / "check_skills.py"),
                "guidelines": [
                    "所有技能必须有SKILL.md",
                    "必须包含使用示例",
                    "必须通过check_skills.py验证"
                ]
            }
        
        # 文档相关
        if any(kw in task_lower for kw in ["文档", "doc", "创建文档"]):
            context["documentation"] = {
                "templates_dir": str(self.docs_dir) if self.docs_dir.exists() else None,
                "key_files": ["SOUL.md", "AGENTS.md", "MEMORY.md", "USER.md"]
            }
        
        # Agent配置相关
        if any(kw in task_lower for kw in ["agent", "配置", "agents.json"]):
            context["agent_config"] = {
                "config_dir": str(self.agents_dir),
                "spec_file": str(self.agents_dir / "AGENTS_SPEC.md"),
                "available_agents": self.list_active_agents()
            }
        
        # 部署相关
        if any(kw in task_lower for kw in ["部署", "deploy", "上线", "发布"]):
            context["deployment"] = {
                "checklist_required": True,
                "key_steps": [
                    "功能测试（所有按钮可点击）",
                    "样式测试（桌面端+手机端）",
                    "部署测试（预览环境验证）",
                    "最终确认（Checklist全部打勾）"
                ],
                "reminder": "禁止：开发完成 → 直接部署"
            }
        
        return context


# 便捷函数
def build_context(agent_id: str, task: str, **kwargs) -> Dict[str, Any]:
    """快速构建上下文的便捷函数"""
    builder = ContextBuilder()
    return builder.build(agent_id, task, **kwargs)


if __name__ == "__main__":
    # 测试
    import sys
    
    if len(sys.argv) >= 3:
        agent_id = sys.argv[1]
        task = sys.argv[2]
    else:
        agent_id = "laogao"
        task = "修复技能配置文件中的错误"
    
    context = build_context(agent_id, task)
    print(json.dumps(context, ensure_ascii=False, indent=2))
