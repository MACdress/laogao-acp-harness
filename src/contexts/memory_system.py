#!/usr/bin/env python3
"""
MemorySystem - 记忆系统自动化
自动管理短期记忆、长期记忆、用户记忆和项目记忆
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from collections import defaultdict
import hashlib


@dataclass
class MemoryEntry:
    """记忆条目"""
    timestamp: str
    type: str  # short_term, long_term, user, project
    content: str
    tags: List[str]
    importance: float  # 0-1
    source: str  # 来源：user_input, agent_action, system_event
    metadata: Dict[str, Any]


class MemorySystem:
    """记忆系统 - 自动化记忆管理"""
    
    def __init__(self, workspace_dir: str = None):
        self.workspace_dir = Path(workspace_dir or os.path.expanduser("~/.openclaw/workspace-laogao"))
        self.memory_dir = self.workspace_dir / "memory"
        self.learnings_dir = self.workspace_dir / ".learnings"
        
        # 确保目录存在
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.learnings_dir.mkdir(parents=True, exist_ok=True)
        
        # 记忆索引缓存
        self._memory_index = None
        self._index_timestamp = None
    
    # ========== 短期记忆管理 ==========
    
    def create_daily_memory(self, date: str = None) -> Path:
        """
        创建每日记忆文件
        
        Args:
            date: 日期字符串 (YYYY-MM-DD)，默认为今天
            
        Returns:
            记忆文件路径
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        memory_file = self.memory_dir / f"{date}.md"
        
        if memory_file.exists():
            return memory_file
        
        # 获取星期
        date_obj = datetime.strptime(date, "%Y-%m-%d")
        weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][date_obj.weekday()]
        
        # 创建模板
        template = f"""# {date} 记忆

## 📅 日期信息
- **日期**: {date}
- **星期**: {weekday}
- **创建时间**: {datetime.now().strftime("%H:%M")}

---

## 📝 今日事件

### 上午
- [ ] 

### 下午
- [ ] 

### 晚上
- [ ] 

---

## 💡 关键决策

| 时间 | 决策内容 | 决策依据 | 预期结果 |
|------|----------|----------|----------|
| | | | |

---

## 🔧 技术记录

### 问题与解决
- **问题**: 
- **解决**: 
- **参考**: 

### 新发现
- 

---

## 🤝 协作记录

| Agent | 协作内容 | 结果 |
|-------|----------|------|
| | | |

---

## 📊 数据记录

- 

---

## 🎯 明日计划

- [ ] 

---

*自动生成于 {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""
        
        with open(memory_file, 'w', encoding='utf-8') as f:
            f.write(template)
        
        return memory_file
    
    def append_to_daily_memory(self, content: str, section: str = None, date: str = None) -> bool:
        """
        追加内容到每日记忆
        
        Args:
            content: 要追加的内容
            section: 目标章节（如"上午", "下午", "关键决策"）
            date: 日期，默认为今天
            
        Returns:
            是否成功
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        memory_file = self.memory_dir / f"{date}.md"
        
        # 如果文件不存在，先创建
        if not memory_file.exists():
            self.create_daily_memory(date)
        
        try:
            with open(memory_file, 'r', encoding='utf-8') as f:
                file_content = f.read()
            
            # 如果有指定章节，尝试插入到该章节
            if section:
                # 简单的章节匹配逻辑
                section_patterns = {
                    "上午": r"(### 上午\n)(- \[ \] \n)?",
                    "下午": r"(### 下午\n)(- \[ \] \n)?",
                    "晚上": r"(### 晚上\n)(- \[ \] \n)?",
                    "关键决策": r"(## 💡 关键决策\n\n\| 时间 \| 决策内容 \| 决策依据 \| 预期结果 \|\n\|------\|----------\|----------\|----------\|)",
                    "问题与解决": r"(### 问题与解决\n)(- \*\*问题\*\*: )",
                    "新发现": r"(### 新发现\n)(- )",
                    "协作记录": r"(## 🤝 协作记录\n\n\| Agent \| 协作内容 \| 结果 \|\n\|-------\|----------\|------\|)",
                    "数据记录": r"(## 📊 数据记录\n\n- )",
                    "明日计划": r"(## 🎯 明日计划\n\n- \[ \] )",
                }
                
                if section in section_patterns:
                    pattern = section_patterns[section]
                    match = re.search(pattern, file_content)
                    if match:
                        # 在匹配位置后插入内容
                        insert_pos = match.end()
                        if section in ["上午", "下午", "晚上", "新发现", "数据记录"]:
                            new_content = f"- {content}\n"
                        elif section == "关键决策":
                            new_content = f"\n| {datetime.now().strftime('%H:%M')} | {content} | | |"
                        elif section == "协作记录":
                            new_content = f"\n| | {content} | |"
                        elif section == "明日计划":
                            new_content = f"\n- [ ] {content}"
                        else:
                            new_content = f"\n{content}"
                        
                        file_content = file_content[:insert_pos] + new_content + file_content[insert_pos:]
            else:
                # 没有指定章节，追加到文件末尾
                file_content += f"\n\n{content}"
            
            with open(memory_file, 'w', encoding='utf-8') as f:
                f.write(file_content)
            
            return True
            
        except Exception as e:
            print(f"Error appending to memory: {e}")
            return False
    
    def get_recent_memories(self, days: int = 3) -> List[Dict[str, Any]]:
        """获取最近N天的记忆"""
        memories = []
        today = datetime.now()
        
        for i in range(days):
            date = today - timedelta(days=i)
            date_str = date.strftime("%Y-%m-%d")
            memory_file = self.memory_dir / f"{date_str}.md"
            
            if memory_file.exists():
                try:
                    with open(memory_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    memories.append({
                        "date": date_str,
                        "content": content,
                        "summary": self._extract_summary(content)
                    })
                except Exception:
                    pass
        
        return memories
    
    def _extract_summary(self, content: str, max_length: int = 500) -> str:
        """从记忆内容提取摘要"""
        # 提取关键决策和今日事件
        lines = content.split('\n')
        summary_lines = []
        
        for line in lines:
            # 提取已完成的条目
            if line.strip().startswith('- [x]') or line.strip().startswith('- [X]'):
                summary_lines.append(line.strip()[6:])  # 去掉 "- [x] "
            # 提取关键决策
            elif '|' in line and not line.startswith('| 时间 '):
                parts = line.split('|')
                if len(parts) >= 3:
                    decision = parts[2].strip()
                    if decision:
                        summary_lines.append(f"决策: {decision}")
        
        summary = ' | '.join(summary_lines[:5])  # 最多5条
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        
        return summary
    
    # ========== 长期记忆管理 ==========
    
    def update_long_term_memory(self, key: str, value: Any, category: str = "general") -> bool:
        """
        更新长期记忆
        
        将重要信息沉淀到SOUL.md, AGENTS.md等核心文件
        """
        # 根据类别选择目标文件
        file_mapping = {
            "agent_behavior": "SOUL.md",
            "agent_config": "AGENTS.md",
            "workflow": "AGENTS.md",
            "user_pref": "USER.md",
            "project": "MEMORY.md",
            "general": "MEMORY.md",
        }
        
        target_file = self.workspace_dir / file_mapping.get(category, "MEMORY.md")
        
        if not target_file.exists():
            print(f"Target file not found: {target_file}")
            return False
        
        try:
            with open(target_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 生成记忆条目
            memory_entry = f"\n- **{key}**: {value} (记录于 {datetime.now().strftime('%Y-%m-%d')})"
            
            # 查找合适的插入位置（通常是文件末尾或特定章节）
            # 这里简化处理，追加到文件末尾
            content += memory_entry
            
            with open(target_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
            
        except Exception as e:
            print(f"Error updating long-term memory: {e}")
            return False
    
    def extract_patterns_from_memory(self, days: int = 7) -> Dict[str, List[str]]:
        """
        从近期记忆中提取模式
        
        用于发现重复问题、常用工具、高频任务等
        """
        patterns = {
            "frequent_tasks": [],
            "common_errors": [],
            "frequent_collaborations": [],
            "improvement_areas": [],
        }
        
        memories = self.get_recent_memories(days)
        
        # 简单的模式提取（基于关键词）
        task_keywords = defaultdict(int)
        error_keywords = defaultdict(int)
        
        for memory in memories:
            content = memory.get("content", "")
            
            # 提取任务关键词
            task_matches = re.findall(r'- \[[xX ]\] (.+)', content)
            for task in task_matches:
                task_keywords[task] += 1
            
            # 提取错误关键词
            error_matches = re.findall(r'错误|error|失败|fail|bug', content, re.IGNORECASE)
            for _ in error_matches:
                error_keywords["error"] += 1
        
        # 找出高频任务
        patterns["frequent_tasks"] = [
            task for task, count in sorted(task_keywords.items(), key=lambda x: x[1], reverse=True)
            if count > 1
        ][:5]
        
        return patterns
    
    # ========== 学习记录管理 ==========
    
    def record_learning(self, learning_type: str, content: Dict[str, Any]) -> bool:
        """
        记录学习/经验
        
        Args:
            learning_type: 类型 - error, learning, feature_request
            content: 内容字典
        """
        # 确定目标文件
        file_mapping = {
            "error": "ERRORS.md",
            "learning": "LEARNINGS.md",
            "feature_request": "FEATURE_REQUESTS.md",
        }
        
        target_file = self.learnings_dir / file_mapping.get(learning_type, "LEARNINGS.md")
        
        # 构建记录条目
        entry = f"""
## {content.get('title', '未命名')}

- **日期**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
- **类型**: {learning_type}
"""
        
        if learning_type == "error":
            entry += f"""
- **Agent**: {content.get('agent', 'N/A')}
- **错误描述**: {content.get('description', 'N/A')}
- **用户反馈**: {content.get('user_feedback', 'N/A')}
- **修复方案**: {content.get('fix', 'N/A')}
- **状态**: {content.get('status', '已记录')}
"""
        elif learning_type == "learning":
            entry += f"""
- **内容**: {content.get('content', 'N/A')}
- **来源**: {content.get('source', '实践总结')}
- **应用**: {content.get('application', '待应用')}
"""
        elif learning_type == "feature_request":
            entry += f"""
- **需求**: {content.get('requirement', 'N/A')}
- **场景**: {content.get('scenario', 'N/A')}
- **优先级**: {content.get('priority', '待定')}
"""
        
        entry += "\n---\n"
        
        try:
            # 如果文件不存在，先写入标题
            if not target_file.exists():
                with open(target_file, 'w', encoding='utf-8') as f:
                    f.write(f"# {learning_type.upper()} 记录\n\n")
            
            # 追加记录
            with open(target_file, 'a', encoding='utf-8') as f:
                f.write(entry)
            
            return True
            
        except Exception as e:
            print(f"Error recording learning: {e}")
            return False
    
    # ========== 记忆检索 ==========
    
    def search_memories(self, query: str, days: int = 30) -> List[Dict[str, Any]]:
        """
        搜索记忆
        
        简单的关键词搜索，未来可升级为向量搜索
        """
        query_lower = query.lower()
        results = []
        
        # 搜索短期记忆
        memories = self.get_recent_memories(days)
        for memory in memories:
            content = memory.get("content", "").lower()
            if query_lower in content:
                # 计算相关度（简单实现）
                relevance = content.count(query_lower) / len(content)
                memory["relevance"] = relevance
                results.append(memory)
        
        # 搜索长期记忆文件
        long_term_files = ["SOUL.md", "AGENTS.md", "USER.md", "MEMORY.md"]
        for filename in long_term_files:
            file_path = self.workspace_dir / filename
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    if query_lower in content.lower():
                        results.append({
                            "type": "long_term",
                            "source": filename,
                            "content": content[:1000] + "..." if len(content) > 1000 else content,
                            "relevance": 1.0
                        })
                except Exception:
                    pass
        
        # 按相关度排序
        results.sort(key=lambda x: x.get("relevance", 0), reverse=True)
        return results
    
    # ========== 自动化功能 ==========
    
    def auto_create_today_memory(self) -> Path:
        """自动创建今天的记忆文件"""
        return self.create_daily_memory()
    
    def auto_record_decision(self, decision: str, reason: str = "", expected: str = "") -> bool:
        """自动记录决策"""
        content = f"{decision}"
        if expected:
            content += f" | 预期: {expected}"
        return self.append_to_daily_memory(content, section="关键决策")
    
    def auto_record_collaboration(self, agent: str, content: str, result: str = "") -> bool:
        """自动记录协作"""
        entry = f"{agent} | {content}"
        if result:
            entry += f" | {result}"
        return self.append_to_daily_memory(entry, section="协作记录")
    
    def auto_record_task_completion(self, task: str, result: str = "") -> bool:
        """自动记录任务完成"""
        entry = f"[x] {task}"
        if result:
            entry += f" - {result}"
        return self.append_to_daily_memory(entry, section="上午")  # 默认上午，实际应根据时间判断
    
    def auto_promote_to_long_term(self, days: int = 7, min_importance: float = 0.7) -> List[str]:
        """
        自动将重要记忆提升为长期记忆
        
        基于重要性评分和重复出现频率
        """
        promoted = []
        patterns = self.extract_patterns_from_memory(days)
        
        # 将高频任务提升为工作流程
        for task in patterns.get("frequent_tasks", []):
            # 这里简化处理，实际应该更智能地判断
            if len(task) > 10:  # 简单过滤
                self.update_long_term_memory(
                    key=f"常用任务: {task[:30]}",
                    value=task,
                    category="workflow"
                )
                promoted.append(task)
        
        return promoted
    
    def generate_daily_review(self, date: str = None) -> str:
        """
        生成每日复盘
        
        自动分析当天的记忆，生成复盘报告
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        memory_file = self.memory_dir / f"{date}.md"
        
        if not memory_file.exists():
            return f"未找到 {date} 的记忆记录"
        
        try:
            with open(memory_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 提取关键信息
            decisions = re.findall(r'\| (\d{2}:\d{2}) \| (.+?) \|', content)
            completed_tasks = re.findall(r'- \[[xX]\] (.+)', content)
            collaborations = re.findall(r'\| (.+?) \| (.+?) \| (.+?) \|', content)
            
            # 生成复盘
            review = f"""# {date} 每日复盘

## 📊 今日概览

- **完成事项**: {len(completed_tasks)} 项
- **关键决策**: {len(decisions)} 个
- **协作记录**: {len(collaborations)} 条

## ✅ 完成事项

"""
            for task in completed_tasks[:10]:  # 最多10条
                review += f"- {task}\n"
            
            review += f"""
## 🤔 关键决策

"""
            for time, decision in decisions[:5]:  # 最多5个
                review += f"- **{time}**: {decision}\n"
            
            review += f"""
## 💡 反思与改进

### 做得好的
- 

### 需要改进
- 

### 明日计划
- [ ] 

---

*自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
            
            return review
            
        except Exception as e:
            return f"生成复盘失败: {e}"
    
    def check_memory_health(self) -> Dict[str, Any]:
        """
        检查记忆系统健康状态
        
        返回记忆系统的统计信息
        """
        stats = {
            "short_term": {},
            "long_term": {},
            "learnings": {},
            "health_score": 1.0,
            "suggestions": []
        }
        
        # 检查短期记忆
        if self.memory_dir.exists():
            memory_files = list(self.memory_dir.glob("*.md"))
            stats["short_term"]["total_files"] = len(memory_files)
            stats["short_term"]["recent_files"] = len([f for f in memory_files 
                if (datetime.now() - datetime.fromtimestamp(f.stat().st_mtime)).days <= 7])
        
        # 检查长期记忆文件
        long_term_files = ["SOUL.md", "AGENTS.md", "USER.md", "MEMORY.md"]
        for filename in long_term_files:
            file_path = self.workspace_dir / filename
            stats["long_term"][filename] = file_path.exists()
        
        # 检查学习记录
        if self.learnings_dir.exists():
            for learning_type in ["ERRORS.md", "LEARNINGS.md", "FEATURE_REQUESTS.md"]:
                file_path = self.learnings_dir / learning_type
                stats["learnings"][learning_type] = file_path.exists()
        
        # 生成建议
        if stats["short_term"].get("recent_files", 0) == 0:
            stats["suggestions"].append("最近7天没有记忆记录，建议开始记录每日记忆")
            stats["health_score"] -= 0.3
        
        if not all(stats["long_term"].values()):
            missing = [k for k, v in stats["long_term"].items() if not v]
            stats["suggestions"].append(f"缺少长期记忆文件: {', '.join(missing)}")
            stats["health_score"] -= 0.2
        
        if not all(stats["learnings"].values()):
            missing = [k for k, v in stats["learnings"].items() if not v]
            stats["suggestions"].append(f"缺少学习记录文件: {', '.join(missing)}")
            stats["health_score"] -= 0.1
        
        # 健康状态评估
        if stats["health_score"] >= 0.9:
            stats["status"] = "健康"
        elif stats["health_score"] >= 0.7:
            stats["status"] = "良好"
        elif stats["health_score"] >= 0.5:
            stats["status"] = "需关注"
        else:
            stats["status"] = "需修复"
        
        return stats


# 便捷函数
def create_today_memory() -> Path:
    """快速创建今日记忆"""
    memory = MemorySystem()
    return memory.auto_create_today_memory()


def record_decision(decision: str, reason: str = "", expected: str = "") -> bool:
    """快速记录决策"""
    memory = MemorySystem()
    return memory.auto_record_decision(decision, reason, expected)


def record_task(task: str, result: str = "") -> bool:
    """快速记录任务完成"""
    memory = MemorySystem()
    return memory.append_to_daily_memory(f"[x] {task}")


def get_memory_summary(days: int = 3) -> str:
    """获取记忆摘要"""
    memory = MemorySystem()
    memories = memory.get_recent_memories(days)
    
    if not memories:
        return "最近没有记忆记录"
    
    summary_parts = [f"## 最近{days}天记忆摘要\n"]
    for m in memories:
        summary_parts.append(f"\n### {m['date']}")
        summary_parts.append(m.get('summary', '无摘要'))
    
    return "\n".join(summary_parts)


def check_memory_status() -> Dict[str, Any]:
    """检查记忆系统状态"""
    memory = MemorySystem()
    return memory.check_memory_health()


if __name__ == "__main__":
    # 测试
    import sys
    
    memory = MemorySystem()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create":
            path = memory.auto_create_today_memory()
            print(f"创建记忆文件: {path}")
        
        elif command == "check":
            health = memory.check_memory_health()
            print(f"记忆系统健康状态: {health['status']} (得分: {health['health_score']:.2f})")
            if health['suggestions']:
                print("\n建议:")
                for s in health['suggestions']:
                    print(f"  - {s}")
        
        elif command == "review":
            review = memory.generate_daily_review()
            print(review)
        
        else:
            print("用法: python memory_system.py [create|check|review]")
    else:
        # 默认检查状态
        health = memory.check_memory_health()
        print(f"记忆系统状态: {health['status']}")
        print(f"短期记忆文件: {health['short_term'].get('total_files', 0)} 个")
        print(f"最近7天记忆: {health['short_term'].get('recent_files', 0)} 个")
