#!/usr/bin/env python3
"""
SkillEvaluator - 技能质量评估器
评估技能文档、代码、结构的质量
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass

from .base import BaseEvaluator, EvaluationResult


@dataclass
class SkillEvaluationResult:
    """技能评估结果"""
    skill_name: str
    skill_path: Path
    
    # 文档质量
    has_skill_md: bool
    has_frontmatter: bool
    has_description: bool
    has_examples: bool
    doc_score: float
    
    # 代码质量
    has_scripts: bool
    scripts_executable: bool
    code_score: float
    
    # 结构质量
    has_required_files: bool
    no_invalid_files: bool
    structure_score: float
    
    # 总分
    overall_score: float
    passed: bool
    issues: List[str]
    suggestions: List[str]


class SkillEvaluator(BaseEvaluator):
    """技能质量评估器"""
    
    def evaluate(self, agent_id: str, task: str, response: str, **kwargs) -> EvaluationResult:
        """实现基类的抽象方法（技能评估不使用此方法）"""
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
            feedback="技能评估器专用方法",
            suggestions=[],
            timestamp=datetime.now().isoformat()
        )
    """技能质量评估器"""
    
    def __init__(self, skills_dir: Path = None, threshold: float = 0.8):
        super().__init__(threshold)
        self.skills_dir = skills_dir or Path("~/.openclaw/workspace-laogao/skills").expanduser()
        
        # 允许的frontmatter字段
        self.allowed_frontmatter_keys = {
            "name", "description", "license", "metadata", 
            "allowed-tools", "version", "author"
        }
        
        # 禁止的文件模式
        self.invalid_file_patterns = [
            r"\.bak\.\d{8}_\d{6}$",  # 备份文件
            r"\.tmp$",
            r"\.swp$",
            r"~$",
        ]
    
    def evaluate_skill(self, skill_name: str) -> SkillEvaluationResult:
        """评估单个技能"""
        skill_path = self.skills_dir / skill_name
        
        if not skill_path.exists():
            return SkillEvaluationResult(
                skill_name=skill_name,
                skill_path=skill_path,
                has_skill_md=False,
                has_frontmatter=False,
                has_description=False,
                has_examples=False,
                doc_score=0,
                has_scripts=False,
                scripts_executable=False,
                code_score=0,
                has_required_files=False,
                no_invalid_files=False,
                structure_score=0,
                overall_score=0,
                passed=False,
                issues=["技能目录不存在"],
                suggestions=["创建技能目录"]
            )
        
        issues = []
        suggestions = []
        
        # 1. 评估文档质量
        doc_score, doc_issues, doc_suggestions = self._evaluate_documentation(skill_path)
        issues.extend(doc_issues)
        suggestions.extend(doc_suggestions)
        
        # 2. 评估代码质量
        code_score, code_issues, code_suggestions = self._evaluate_code(skill_path)
        issues.extend(code_issues)
        suggestions.extend(code_suggestions)
        
        # 3. 评估结构质量
        structure_score, struct_issues, struct_suggestions = self._evaluate_structure(skill_path)
        issues.extend(struct_issues)
        suggestions.extend(struct_suggestions)
        
        # 计算总分
        weights = {"doc": 0.4, "code": 0.3, "structure": 0.3}
        overall_score = (
            doc_score * weights["doc"] +
            code_score * weights["code"] +
            structure_score * weights["structure"]
        )
        
        passed = overall_score >= self.threshold
        
        # 检查关键文件
        skill_md = skill_path / "SKILL.md"
        has_skill_md = skill_md.exists()
        
        return SkillEvaluationResult(
            skill_name=skill_name,
            skill_path=skill_path,
            has_skill_md=has_skill_md,
            has_frontmatter=doc_score > 0.2,
            has_description=doc_score > 0.3,
            has_examples=doc_score > 0.5,
            doc_score=doc_score,
            has_scripts=code_score > 0,
            scripts_executable=code_score > 0.5,
            code_score=code_score,
            has_required_files=structure_score > 0.5,
            no_invalid_files=structure_score > 0.8,
            structure_score=structure_score,
            overall_score=overall_score,
            passed=passed,
            issues=issues,
            suggestions=suggestions
        )
    
    def _evaluate_documentation(self, skill_path: Path) -> Tuple[float, List[str], List[str]]:
        """评估文档质量"""
        issues = []
        suggestions = []
        score = 0.0
        
        skill_md = skill_path / "SKILL.md"
        
        # 检查SKILL.md是否存在
        if not skill_md.exists():
            issues.append("缺少 SKILL.md 文件")
            suggestions.append("创建 SKILL.md 文档")
            return 0, issues, suggestions
        
        score += 0.2  # 有文档
        
        try:
            with open(skill_md, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            issues.append(f"无法读取 SKILL.md: {e}")
            return score, issues, suggestions
        
        # 检查frontmatter
        if content.startswith('---'):
            score += 0.1
            
            # 解析frontmatter
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = parts[1]
                
                # 检查必需字段
                if 'name:' in frontmatter:
                    score += 0.05
                else:
                    issues.append("frontmatter 缺少 name 字段")
                    suggestions.append("添加 name: 技能名称")
                
                if 'description:' in frontmatter:
                    score += 0.05
                else:
                    issues.append("frontmatter 缺少 description 字段")
                    suggestions.append("添加 description: 技能描述")
                
                # 检查非法字段
                for line in frontmatter.split('\n'):
                    if ':' in line and not line.strip().startswith('#'):
                        key = line.split(':')[0].strip()
                        if key and key not in self.allowed_frontmatter_keys:
                            issues.append(f"frontmatter 包含非法字段: {key}")
                            suggestions.append(f"删除或修改字段: {key}")
                            score -= 0.05
        else:
            issues.append("SKILL.md 缺少 frontmatter")
            suggestions.append("在文档开头添加 --- 包围的 frontmatter")
        
        # 检查是否有使用说明
        if '## ' in content or '# ' in content:
            score += 0.1
        else:
            issues.append("文档缺少章节结构")
            suggestions.append("使用 ## 添加章节标题")
        
        # 检查是否有示例
        if '```' in content:
            score += 0.2
        else:
            issues.append("文档缺少代码示例")
            suggestions.append("添加 ``` 代码块示例")
        
        # 检查是否有使用场景
        if any(word in content.lower() for word in ['when', 'usage', '使用', '场景']):
            score += 0.1
        
        # 检查长度
        if len(content) < 200:
            issues.append("文档内容过短")
            suggestions.append("补充更多使用说明和示例")
        elif len(content) > 500:
            score += 0.1
        
        return max(0, score), issues, suggestions
    
    def _evaluate_code(self, skill_path: Path) -> Tuple[float, List[str], List[str]]:
        """评估代码质量"""
        issues = []
        suggestions = []
        score = 0.0
        
        scripts_dir = skill_path / "scripts"
        
        if not scripts_dir.exists():
            # 没有scripts目录，可能是纯文档技能
            return 0.5, [], ["如需代码示例，可创建 scripts/ 目录"]
        
        score += 0.2  # 有scripts目录
        
        script_files = list(scripts_dir.glob("*.py")) + list(scripts_dir.glob("*.js")) + list(scripts_dir.glob("*.sh"))
        
        if not script_files:
            issues.append("scripts/ 目录为空")
            suggestions.append("添加脚本文件或删除空目录")
            return score, issues, suggestions
        
        score += 0.1  # 有脚本文件
        
        # 检查脚本是否可执行
        executable_count = 0
        for script in script_files:
            if script.stat().st_mode & 0o111:  # 检查可执行权限
                executable_count += 1
        
        if executable_count == len(script_files):
            score += 0.2
        else:
            issues.append(f"部分脚本缺少可执行权限 ({executable_count}/{len(script_files)})")
            suggestions.append(f"运行 chmod +x {scripts_dir}/*")
        
        # 检查脚本内容
        for script in script_files[:3]:  # 最多检查3个
            try:
                with open(script, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 检查是否有shebang
                if content.startswith('#!'):
                    score += 0.05
                
                # 检查是否有注释
                if '#' in content or '"""' in content:
                    score += 0.05
                
                # 检查是否有错误处理
                if 'try' in content or 'except' in content or 'error' in content.lower():
                    score += 0.05
                    
            except Exception:
                pass
        
        return min(1.0, score), issues, suggestions
    
    def _evaluate_structure(self, skill_path: Path) -> Tuple[float, List[str], List[str]]:
        """评估结构质量"""
        issues = []
        suggestions = []
        score = 0.5  # 基础分
        
        # 检查必需文件
        required_files = ["SKILL.md"]
        missing = []
        
        for req in required_files:
            if not (skill_path / req).exists():
                missing.append(req)
        
        if missing:
            issues.append(f"缺少必需文件: {', '.join(missing)}")
            suggestions.append(f"创建缺失的文件: {', '.join(missing)}")
            score -= 0.2 * len(missing)
        
        # 检查非法文件
        invalid_files = []
        for pattern in self.invalid_file_patterns:
            for file in skill_path.rglob("*"):
                if file.is_file() and re.search(pattern, file.name):
                    invalid_files.append(file.name)
        
        if invalid_files:
            issues.append(f"发现非法文件: {', '.join(invalid_files[:5])}")
            suggestions.append("删除临时文件和备份文件")
            score -= 0.1 * min(len(invalid_files), 3)
        
        # 检查根目录文件数量
        root_files = list(skill_path.iterdir())
        if len(root_files) > 20:
            issues.append(f"根目录文件过多 ({len(root_files)}个)")
            suggestions.append("整理文件到子目录")
            score -= 0.1
        
        return max(0, score), issues, suggestions
    
    def evaluate_all_skills(self) -> List[SkillEvaluationResult]:
        """评估所有技能"""
        results = []
        
        if not self.skills_dir.exists():
            return results
        
        for item in self.skills_dir.iterdir():
            if item.is_dir() and not item.name.startswith('.') and not item.name.startswith('__'):
                # 跳过备份目录
                if '.bak.' in item.name:
                    continue
                
                result = self.evaluate_skill(item.name)
                results.append(result)
        
        return results
    
    def generate_report(self, results: List[SkillEvaluationResult]) -> str:
        """生成评估报告"""
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        failed = total - passed
        
        avg_score = sum(r.overall_score for r in results) / total if total > 0 else 0
        
        report = f"""# 技能质量评估报告

## 概览

| 指标 | 数值 |
|------|------|
| 评估技能数 | {total} |
| 通过 | {passed} |
| 失败 | {failed} |
| 通过率 | {passed/total*100:.1f}% |
| 平均分 | {avg_score:.2f} |

## 详细结果

| 技能 | 文档 | 代码 | 结构 | 总分 | 状态 |
|------|------|------|------|------|------|
"""
        
        # 按总分排序
        sorted_results = sorted(results, key=lambda r: r.overall_score, reverse=True)
        
        for r in sorted_results:
            status = "✅" if r.passed else "❌"
            report += f"| {r.skill_name} | {r.doc_score:.2f} | {r.code_score:.2f} | {r.structure_score:.2f} | {r.overall_score:.2f} | {status} |\n"
        
        # 失败详情
        failed_results = [r for r in results if not r.passed]
        if failed_results:
            report += """
## 待修复问题

"""
            for r in failed_results:
                report += f"""### {r.skill_name} ({r.overall_score:.2f})

**问题:**
"""
                for issue in r.issues[:5]:
                    report += f"- {issue}\n"
                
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
    
    evaluator = SkillEvaluator()
    
    if len(sys.argv) > 1:
        # 评估指定技能
        skill_name = sys.argv[1]
        result = evaluator.evaluate_skill(skill_name)
        
        print(f"技能: {result.skill_name}")
        print(f"文档评分: {result.doc_score:.2f}")
        print(f"代码评分: {result.code_score:.2f}")
        print(f"结构评分: {result.structure_score:.2f}")
        print(f"总分: {result.overall_score:.2f}")
        print(f"状态: {'通过' if result.passed else '失败'}")
        
        if result.issues:
            print("\n问题:")
            for issue in result.issues:
                print(f"  - {issue}")
        
        if result.suggestions:
            print("\n建议:")
            for suggestion in result.suggestions:
                print(f"  - {suggestion}")
    else:
        # 评估所有技能
        results = evaluator.evaluate_all_skills()
        report = evaluator.generate_report(results)
        
        # 保存报告
        report_path = Path("~/.openclaw/workspace-laogao/reviews/skill-evaluation-report.md").expanduser()
        report_path.parent.mkdir(exist_ok=True)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(report)
        print(f"\n报告已保存: {report_path}")


if __name__ == "__main__":
    main()

