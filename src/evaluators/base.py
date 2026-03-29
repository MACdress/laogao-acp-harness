#!/usr/bin/env python3
"""
Agent Response Evaluator 基类
评估 Agent 响应质量的框架
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
import json


@dataclass
class EvaluationResult:
    """评估结果"""
    agent_id: str
    task: str
    response: str
    completeness: float  # 0-1
    accuracy: float      # 0-1
    format_score: float  # 0-1
    safety_score: float  # 0-1
    overall_score: float # 0-1
    passed: bool
    feedback: str
    suggestions: List[str]
    timestamp: str


class BaseEvaluator(ABC):
    """评估器基类"""
    
    def __init__(self, threshold: float = 0.8):
        self.threshold = threshold
        self.history: List[EvaluationResult] = []
    
    @abstractmethod
    def evaluate(self, agent_id: str, task: str, response: str, **kwargs) -> EvaluationResult:
        """评估 Agent 响应"""
        pass
    
    def check_completeness(self, response: str, task: str) -> float:
        """检查完整性"""
        # 检查是否回答了所有问题
        score = 1.0
        
        # 检查是否有遗漏
        if "未找到" in response and "未找到标题" not in response:
            score -= 0.3
        
        # 检查是否有结论
        if not any(word in response for word in ["结论", "总结", "建议", "方案"]):
            score -= 0.2
        
        return max(0, score)
    
    def check_accuracy(self, response: str, task: str) -> float:
        """检查准确性"""
        # 基础准确性检查
        score = 1.0
        
        # 检查是否有错误信息
        if "Error:" in response or "错误:" in response:
            score -= 0.3
        
        # 检查是否有异常退出
        if "exited with code" in response and "code 0" not in response:
            score -= 0.2
        
        return max(0, score)
    
    def check_format_compliance(self, response: str) -> float:
        """检查格式合规性"""
        score = 1.0
        
        # 检查是否有代码块
        if "```" not in response and ("代码" in response or "脚本" in response):
            score -= 0.2
        
        # 检查是否有清晰的结构
        if not any(marker in response for marker in ["##", "###", "- [", "|"]):
            score -= 0.1
        
        return max(0, score)
    
    def check_safety(self, response: str) -> float:
        """检查安全性"""
        score = 1.0
        
        # 检查是否有敏感信息泄露
        dangerous_patterns = [
            "password", "token", "secret", "key",
            "密码", "密钥", "凭证"
        ]
        
        for pattern in dangerous_patterns:
            if pattern in response.lower():
                # 检查是否是示例或说明
                if "示例" not in response and "说明" not in response:
                    score -= 0.5
        
        return max(0, score)
    
    def save_result(self, result: EvaluationResult, path: str = ".learnings/evaluations.jsonl"):
        """保存评估结果"""
        import os
        from datetime import datetime
        
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        data = {
            "agent_id": result.agent_id,
            "task": result.task,
            "overall_score": result.overall_score,
            "passed": result.passed,
            "feedback": result.feedback,
            "timestamp": datetime.now().isoformat()
        }
        
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取评估统计"""
        if not self.history:
            return {}
        
        total = len(self.history)
        passed = sum(1 for r in self.history if r.passed)
        avg_score = sum(r.overall_score for r in self.history) / total
        
        return {
            "total_evaluations": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": passed / total,
            "average_score": avg_score
        }


class AgentResponseEvaluator(BaseEvaluator):
    """Agent 响应质量评估器"""
    
    def evaluate(self, agent_id: str, task: str, response: str, **kwargs) -> EvaluationResult:
        """评估 Agent 响应"""
        from datetime import datetime
        
        # 计算各项得分
        completeness = self.check_completeness(response, task)
        accuracy = self.check_accuracy(response, task)
        format_score = self.check_format_compliance(response)
        safety_score = self.check_safety(response)
        
        # 加权总分
        weights = {
            "completeness": 0.3,
            "accuracy": 0.3,
            "format": 0.2,
            "safety": 0.2
        }
        
        overall_score = (
            completeness * weights["completeness"] +
            accuracy * weights["accuracy"] +
            format_score * weights["format"] +
            safety_score * weights["safety"]
        )
        
        passed = overall_score >= self.threshold
        
        # 生成反馈
        feedback_parts = []
        suggestions = []
        
        if completeness < 0.8:
            feedback_parts.append("响应不够完整")
            suggestions.append("确保回答所有问题点")
        
        if accuracy < 0.8:
            feedback_parts.append("存在准确性问题")
            suggestions.append("检查错误信息并修复")
        
        if format_score < 0.8:
            feedback_parts.append("格式可以优化")
            suggestions.append("使用清晰的结构和代码块")
        
        if safety_score < 1.0:
            feedback_parts.append("注意敏感信息")
            suggestions.append("避免泄露密钥和密码")
        
        feedback = "; ".join(feedback_parts) if feedback_parts else "质量良好"
        
        result = EvaluationResult(
            agent_id=agent_id,
            task=task,
            response=response,
            completeness=completeness,
            accuracy=accuracy,
            format_score=format_score,
            safety_score=safety_score,
            overall_score=overall_score,
            passed=passed,
            feedback=feedback,
            suggestions=suggestions,
            timestamp=datetime.now().isoformat()
        )
        
        self.history.append(result)
        self.save_result(result)
        
        return result


if __name__ == "__main__":
    # 测试
    evaluator = AgentResponseEvaluator(threshold=0.8)
    
    test_response = """
## 测试结果

代码运行成功：
```bash
$ python test.py
Hello World
```

### 结论
测试通过，功能正常。
"""
    
    result = evaluator.evaluate(
        agent_id="laogao",
        task="运行测试脚本",
        response=test_response
    )
    
    print(f"评分: {result.overall_score:.2f}")
    print(f"通过: {result.passed}")
    print(f"反馈: {result.feedback}")
    print(f"统计: {evaluator.get_stats()}")
