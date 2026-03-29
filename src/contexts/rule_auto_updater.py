#!/usr/bin/env python3
"""
RuleAutoUpdater - 规则自动更新
当检测到重复错误时，自动更新AGENTS.md等规则文件
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
from collections import defaultdict


@dataclass
class ErrorPattern:
    """错误模式"""
    pattern: str
    count: int
    first_seen: str
    last_seen: str
    affected_agents: List[str]
    suggested_rule: str


class RuleAutoUpdater:
    """规则自动更新器"""
    
    def __init__(self, workspace_dir: str = None):
        self.workspace_dir = Path(workspace_dir or os.path.expanduser("~/.openclaw/workspace-laogao"))
        self.agents_file = self.workspace_dir / "AGENTS.md"
        self.soul_file = self.workspace_dir / "SOUL.md"
        self.learnings_dir = self.workspace_dir / ".learnings"
        self.errors_file = self.learnings_dir / "ERRORS.md"
        
        # 重复错误阈值
        self.repeat_threshold = 2
    
    def check_and_update(self) -> List[Dict[str, Any]]:
        """
        检查重复错误并更新规则
        
        Returns:
            更新的规则列表
        """
        updates = []
        
        # 1. 分析错误模式
        error_patterns = self._analyze_error_patterns()
        
        # 2. 找出重复错误
        repeated_errors = [p for p in error_patterns if p.count >= self.repeat_threshold]
        
        # 3. 为每个重复错误生成规则
        for error in repeated_errors:
            # 检查是否已存在对应规则
            if not self._rule_exists(error.suggested_rule):
                # 生成规则更新
                update = self._generate_rule_update(error)
                if update:
                    updates.append(update)
                    # 应用到AGENTS.md
                    self._apply_rule_update(update)
        
        return updates
    
    def _analyze_error_patterns(self) -> List[ErrorPattern]:
        """分析错误模式"""
        patterns = defaultdict(lambda: {
            "count": 0,
            "first_seen": None,
            "last_seen": None,
            "agents": set()
        })
        
        if not self.errors_file.exists():
            return []
        
        try:
            with open(self.errors_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析错误记录
            error_blocks = re.split(r'\n## ', content)
            
            for block in error_blocks:
                if not block.strip():
                    continue
                
                # 提取错误类型和描述
                error_type = self._extract_error_type(block)
                agent = self._extract_agent(block)
                date = self._extract_date(block)
                
                if error_type:
                    patterns[error_type]["count"] += 1
                    patterns[error_type]["agents"].add(agent)
                    
                    if date:
                        if not patterns[error_type]["first_seen"]:
                            patterns[error_type]["first_seen"] = date
                        patterns[error_type]["last_seen"] = date
        
        except Exception:
            pass
        
        # 转换为ErrorPattern列表
        result = []
        for pattern, data in patterns.items():
            result.append(ErrorPattern(
                pattern=pattern,
                count=data["count"],
                first_seen=data["first_seen"] or "",
                last_seen=data["last_seen"] or "",
                affected_agents=list(data["agents"]),
                suggested_rule=self._generate_suggested_rule(pattern)
            ))
        
        return result
    
    def _extract_error_type(self, block: str) -> str:
        """提取错误类型"""
        # 尝试匹配常见错误模式
        patterns = [
            r'错误类型:\s*\[?([^\]\n]+)',
            r'错误描述:\s*([^\n]+)',
            r'## ([^\n]+)',  # 标题
        ]
        
        for pattern in patterns:
            match = re.search(pattern, block)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _extract_agent(self, block: str) -> str:
        """提取Agent"""
        match = re.search(r'Agent:\s*(\w+)', block)
        return match.group(1) if match else "unknown"
    
    def _extract_date(self, block: str) -> str:
        """提取日期"""
        match = re.search(r'日期:\s*([\d-]+)', block)
        return match.group(1) if match else ""
    
    def _generate_suggested_rule(self, error_pattern: str) -> str:
        """根据错误模式生成建议规则"""
        # 常见错误模式到规则的映射
        rule_mapping = {
            "工具调用失败": "调用工具前检查工具名称拼写，确认技能已安装",
            "理解偏差": "遇到模糊需求时主动澄清，不假设",
            "格式错误": "输出前检查格式是否符合规范要求",
            "安全违规": "敏感操作前必须确认，生产变更走灰度",
            "未找到工具": "检查工具名称拼写，确认技能已安装",
            "配置错误": "修改配置前先备份，验证后再应用",
            "超时": "长时间任务使用后台执行，定期汇报进度",
        }
        
        # 查找匹配的规则
        for pattern, rule in rule_mapping.items():
            if pattern in error_pattern:
                return rule
        
        # 默认规则
        return f"注意避免: {error_pattern}"
    
    def _rule_exists(self, rule: str) -> bool:
        """检查规则是否已存在"""
        if not self.agents_file.exists():
            return False
        
        try:
            with open(self.agents_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 简化匹配（检查核心内容）
            rule_core = rule[:20]  # 取前20字符作为匹配
            return rule_core in content
        
        except Exception:
            return False
    
    def _generate_rule_update(self, error: ErrorPattern) -> Optional[Dict[str, Any]]:
        """生成规则更新"""
        return {
            "type": "新增规则",
            "source": error.pattern,
            "rule": error.suggested_rule,
            "affected_agents": error.affected_agents,
            "occurrence_count": error.count,
            "rationale": f"该错误在过去出现{error.count}次，影响{len(error.affected_agents)}个Agent",
            "timestamp": datetime.now().isoformat(),
        }
    
    def _apply_rule_update(self, update: Dict[str, Any]) -> bool:
        """应用规则更新到AGENTS.md"""
        if not self.agents_file.exists():
            return False
        
        try:
            with open(self.agents_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 生成规则条目
            rule_entry = f"\n- {update['rule']} (自动添加于{datetime.now().strftime('%Y-%m-%d')})"
            
            # 查找合适的插入位置（通常是规则列表末尾）
            # 查找 "## 禁止事项" 或 "## 规则" 部分
            if "## 禁止事项" in content:
                # 在禁止事项后添加
                pattern = r'(## 禁止事项[^#]+)(- )'
                match = re.search(pattern, content, re.DOTALL)
                if match:
                    insert_pos = match.end() - 2
                    content = content[:insert_pos] + rule_entry + "\n" + content[insert_pos:]
            elif "## 铁律" in content:
                # 在铁律后添加
                pattern = r'(## 铁律[^#]+)(```)'
                match = re.search(pattern, content, re.DOTALL)
                if match:
                    insert_pos = match.start(2)
                    content = content[:insert_pos] + rule_entry + "\n\n" + content[insert_pos:]
            else:
                # 在文件末尾添加
                content += f"\n## 自动规则更新\n\n{rule_entry}\n"
            
            # 写回文件
            with open(self.agents_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
            
        except Exception as e:
            print(f"Error applying rule update: {e}")
            return False
    
    def get_rule_summary(self) -> Dict[str, Any]:
        """获取规则更新摘要"""
        return {
            "total_rules": self._count_rules(),
            "auto_added_rules": self._count_auto_rules(),
            "last_update": self._get_last_update(),
            "repeat_threshold": self.repeat_threshold,
        }
    
    def _count_rules(self) -> int:
        """统计规则数量"""
        if not self.agents_file.exists():
            return 0
        
        try:
            with open(self.agents_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 统计以 "- " 开头的规则行
            rules = re.findall(r'\n- [^-]', content)
            return len(rules)
        except Exception:
            return 0
    
    def _count_auto_rules(self) -> int:
        """统计自动添加的规则数量"""
        if not self.agents_file.exists():
            return 0
        
        try:
            with open(self.agents_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 统计包含 "自动添加" 的规则
            return len(re.findall(r'自动添加于', content))
        except Exception:
            return 0
    
    def _get_last_update(self) -> str:
        """获取最后更新时间"""
        if not self.agents_file.exists():
            return ""
        
        try:
            mtime = self.agents_file.stat().st_mtime
            return datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')
        except Exception:
            return ""


# 便捷函数
def check_and_update_rules() -> List[Dict[str, Any]]:
    """检查并更新规则"""
    updater = RuleAutoUpdater()
    return updater.check_and_update()


def get_rules_summary() -> Dict[str, Any]:
    """获取规则摘要"""
    updater = RuleAutoUpdater()
    return updater.get_rule_summary()


if __name__ == "__main__":
    # 测试
    print("检查重复错误并更新规则...\n")
    
    updater = RuleAutoUpdater()
    
    # 获取当前规则摘要
    summary = updater.get_rule_summary()
    print(f"当前规则统计:")
    print(f"  - 总规则数: {summary['total_rules']}")
    print(f"  - 自动添加: {summary['auto_added_rules']}")
    print(f"  - 最后更新: {summary['last_update']}")
    print()
    
    # 检查并更新
    updates = updater.check_and_update()
    
    if updates:
        print(f"发现 {len(updates)} 个需要更新的规则:")
        for update in updates:
            print(f"\n  [{update['type']}] {update['rule']}")
            print(f"    来源: {update['source']}")
            print(f"    理由: {update['rationale']}")
    else:
        print("未发现需要更新的规则")