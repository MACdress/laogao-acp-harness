# 阶段一：基础 Harness

## 目标

建立基础 Harness 框架，包括目录结构、Agent 规范、技能标准和错误记录系统。

## 目录结构

```
~/.openclaw/workspace-laogao/
├── .learnings/              # 学习记录
│   ├── ERRORS.md           # 错误记录
│   ├── LEARNINGS.md        # 经验沉淀
│   └── evaluations.jsonl   # 评估记录
├── agents/                  # Agent 配置
│   ├── AGENTS_SPEC.md      # 规范定义
│   ├── laogao.json         # 老高配置
│   ├── shenbi.json         # 神笔配置
│   └── ...                 # 其他 Agent
├── skills/                  # 技能管理
│   ├── SKILL_TEMPLATE.md   # 技能模板
│   └── {skill-name}/       # 具体技能
├── contexts/                # 上下文管理
├── evaluators/              # 评估器
└── scripts/                 # 脚本工具
```

## Agent 规范系统

每个 Agent 配置文件 (`agents/{agent_id}.json`):

```json
{
  "id": "laogao",
  "name": "老高",
  "emoji": "🔧",
  "role": "技术支持",
  "description": "代码界的救火队长，专治各种技术疑难杂症",
  "capabilities": ["Python", "Shell", "Docker", "运维", "Debug"],
  "can_call": ["meihua", "shendun", "xuanmei", "xiaomaan"],
  "response_time": {
    "user_direct": "immediate",
    "agent_collab": "5min",
    "urgent": "immediate"
  },
  "rules": [
    "每次修改配置前，先 cp 备份带时间戳",
    "不提供破解、入侵、绕过安全机制的方案",
    "不执行无备份的生产环境高危操作",
    "所有文件必须按目录结构存放"
  ],
  "error_patterns": [
    {
      "pattern": "未找到.*工具",
      "solution": "检查工具名称拼写，确认技能已安装",
      "auto_fix": false
    }
  ]
}
```

## 技能 Harness 标准

每个技能必须包含：
- `SKILL.md` - 使用文档
- `_meta.json` - 元数据配置
- `examples.py` - 代码示例
- 版本号和变更日志

## 错误记录系统

**ERRORS.md 格式：**
```markdown
## 错误标题

- **日期**: YYYY-MM-DD
- **Agent**: agent_id
- **错误类型**: [工具调用失败/理解偏差/格式错误/安全违规]
- **错误描述**: 
- **用户反馈**: 
- **修复方案**: 
- **状态**: [已修复/待处理/已记录]
```

## 实施步骤

1. 创建目录结构
2. 建立 `.learnings/` 错误记录系统
3. 编写 `AGENTS_SPEC.md` 规范
4. 创建 `laogao.json` Agent 配置
5. 编写 `SKILL_TEMPLATE.md` 模板

## 文件清单

| 文件 | 路径 | 状态 |
|------|------|------|
| ERRORS.md | `.learnings/ERRORS.md` | ✅ |
| LEARNINGS.md | `.learnings/LEARNINGS.md` | ✅ |
| AGENTS_SPEC.md | `agents/AGENTS_SPEC.md` | ✅ |
| laogao.json | `agents/laogao.json` | ✅ |
| SKILL_TEMPLATE.md | `skills/SKILL_TEMPLATE.md` | ✅ |
