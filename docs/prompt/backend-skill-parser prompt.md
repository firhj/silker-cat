# Vibe Coding 启动提示 — backend-skill-parser

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | B-2: backend-skill-parser |
| 模块名称 | 文件夹扫描与 YAML 解析 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `backend-data-persistence` 的数据结构定义和 app_state |
| 开发顺序 | 第 2 个 |
| 源任务文件 | `docs/tasks/backend-skill-parser.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
用户通过界面选择一个本地文件夹后，本模块负责：
1. 递归扫描该文件夹及其所有子目录
2. 查找所有名为 `SKILL.md` 的文件（不区分大小写）
3. 解析每个 SKILL.md 的 YAML 头，提取元数据字段
4. 将结果组装为标准技能数据格式

### 1.2 关键能力
- 递归扫描深层嵌套目录
- 解析 SKILL.md 开头的 `--- ... ---` YAML 头
- 提取所有 YAML 头字段并保留为 rawYaml
- 使用文件夹名称作为技能唯一 id
- 正确处理无 YAML 头、解析失败的异常情况

---

## 2. 详细设计指标

### 2.1 函数设计

```python
def scan_folder(folder_path: str) -> list[dict]:
    """
    功能：递归扫描文件夹，收集所有 SKILL.md 文件
    参数：folder_path - 要扫描的文件夹路径
    返回：list[dict] - 技能数据列表
    异常：
        FileNotFoundError - 路径不存在
        PermissionError  - 无权限访问
    逻辑：
    1. 使用 os.walk 递归遍历目录
    2. 过滤出文件名 == 'SKILL.md' 的文件（不区分大小写）
    3. 对每个文件调用 parse_skill_md(file_path)
    4. 返回解析后的技能列表
    """

def parse_skill_md(file_path: str) -> dict:
    """
    功能：解析单个 SKILL.md 文件
    参数：file_path - SKILL.md 的完整路径
    返回：dict - 标准技能数据结构
    
    输出格式：
    {
        'id': 'lark-im',                    # 文件夹名称
        'name': 'lark-im',                   # YAML.name
        'description': '飞书即时通讯...',      # YAML.description
        'version': '1.0.0',                  # YAML.version（可选）
        'category': '',                       # 由分类模块填充
        'comment': '',                        # 用户备注（空）
        'sourcePath': 'C:/path/lark-im/SKILL.md',
        'importTime': '2026-05-23T10:00:00Z', # ISO 格式
        'rawYaml': { ... }                    # 原始 YAML 全部字段
    }
    
    异常处理：
    - 文件不存在 → 抛出 FileNotFoundError
    - YAML 解析失败 → 记录日志，抛出 ValueError
    - 没有 YAML 头 → 记录日志，抛出 ValueError
    """
```

### 2.2 YAML 头解析规则

```python
"""
SKILL.md 文件示例：
---
name: lark-im
version: 1.0.0
description: "飞书即时通讯：收发消息和管理群聊..."
metadata:
  requires:
    bins: ["lark-cli"]
---

# im (v1)

正文内容...
"""

解析逻辑：
1. 读取文件全部内容
2. 查找文件开头 --- 和下一个 --- 之间的内容
3. 使用 yaml.safe_load 解析 YAML 内容
4. 提取所有字段：
   - name（必填） → 技能名称。如果缺失则使用文件夹名称
   - description（必填） → 技能描述。如果缺失则为空字符串
   - version（可选） → 版本号。缺失则为 '1.0.0'
   - 其他所有字段 → 保留到 rawYaml 字典中
5. 文件夹名称从 file_path 的父目录名获取（os.path.basename(os.path.dirname(file_path))）
6. importTime 使用当前时间的 ISO 格式
```

### 2.3 异常处理策略

| 异常场景 | 处理方式 |
|----------|----------|
| 文件夹路径不存在 | 抛出 FileNotFoundError，由上层 API 捕获并返回 400 |
| 无权限访问目录 | 抛出 PermissionError，由上层 API 捕获并返回 400 |
| SKILL.md 无 YAML 头 | 记录警告日志，跳过该文件（不中断扫描流程） |
| YAML 格式错误 | 记录警告日志，跳过该文件（不中断扫描流程） |
| SKILL.md 为空文件 | 记录警告日志，跳过 |

---

## 3. 接口规范

### 3.1 本模块提供的函数接口

| 函数名 | 参数 | 返回值 | 说明 |
|--------|------|--------|------|
| `scan_folder(folder_path)` | str | list[dict] | 扫描文件夹，返回技能数据列表 |
| `parse_skill_md(file_path)` | str | dict | 解析单个 SKILL.md，返回技能数据 |

### 3.2 被其他模块调用方式

```python
# B-4 (技能管理模块) 的 sync_skills 调用示例
from server import scan_folder, parse_skill_md

# 扫描文件夹
skills = scan_folder('/path/to/skills')
for skill_data in skills:
    # skill_data 已包含完整的解析结果
    pass
```

---

## 4. 开发约束

### 4.1 技术栈约束
- 使用 Python 标准库 `os`、`re`（或字符串方法）进行文件操作和 YAML 头提取
- YAML 解析使用 PyYAML 库：`import yaml`
- 禁止使用其他第三方库

### 4.2 代码放置
- 所有代码放在 `server.py` 文件中
- 函数定义在数据持久层函数之后、分类管理模块之前

### 4.3 性能要求
- 单次扫描文件夹时，如果文件夹层级深（>5 层）或文件数量多（>1000），不应阻塞太久
- 每个 SKILL.md 文件的解析应独立进行，一个文件失败不影响其他文件

### 4.4 日志要求
- 扫描开始和结束时输出 INFO 日志
- 每个解析失败的 SKILL.md 输出 WARNING 日志
- 日志格式：`[时间] [LEVEL] [模块名] 消息`

---

## 5. 验收标准

### 5.1 功能验收

- [ ] **TC-1**: 能正确扫描单层文件夹中的所有 SKILL.md
- [ ] **TC-2**: 能递归扫描嵌套子目录中的 SKILL.md
- [ ] **TC-3**: 能正确解析完整 YAML 头的 SKILL.md
- [ ] **TC-4**: 能正确使用文件夹名称作为技能 id
- [ ] **TC-5**: 能正确记录 sourcePath 为文件的完整路径
- [ ] **TC-6**: importTime 为正确的 ISO 8601 格式

### 5.2 异常验收

- [ ] **TC-7**: 文件夹不存在时抛出 FileNotFoundError
- [ ] **TC-8**: 无 YAML 头的 SKILL.md 被跳过（不中断扫描）
- [ ] **TC-9**: YAML 格式错误的 SKILL.md 被跳过（不中断扫描）
- [ ] **TC-10**: 空文件夹扫描返回空列表
- [ ] **TC-11**: 文件夹中没有任何 SKILL.md 时返回空列表

### 5.3 测试覆盖率要求

- 单元测试覆盖率：100%
- 必须覆盖：正常解析、无 YAML 头、YAML 格式错误、空文件夹、深层嵌套、权限不足
