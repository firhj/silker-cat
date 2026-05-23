# Vibe Coding 启动提示 — backend-import-export

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | B-5: backend-import-export |
| 模块名称 | JSON 导入导出 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `backend-data-persistence` 的 app_state 和 save_data() |
| 开发顺序 | 第 5 个 |
| 源任务文件 | `docs/tasks/backend-import-export.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 将系统全部数据导出为标准 JSON 格式（用于备份和迁移）
2. 从标准 JSON 格式导入数据（恢复或合并数据）

### 1.2 关键能力
- 导出数据包含：版本信息、导出时间、系统配置、分类列表、技能列表
- 导入时对重复 id 的技能执行跳过保留策略，不覆盖已有数据
- 导入时验证 JSON 数据格式的完整性和合法性

---

## 2. 详细设计指标

### 2.1 导出 JSON 格式

```json
{
  "version": "1.0",
  "exportedAt": "2026-05-23T10:00:00Z",
  "config": {
    "language": "zh-CN",
    "autoCategoryRules": { ... }
  },
  "categories": [
    { "id": "cat-dev", "name": "开发工具", "sortOrder": 1, "builtin": true }
  ],
  "skills": [
    {
      "id": "example-skill",
      "name": "example-skill",
      "description": "技能描述",
      "version": "1.0.0",
      "category": "开发工具",
      "comment": "用户备注",
      "sourcePath": "C:/path/example-skill/SKILL.md",
      "importTime": "2026-05-23T10:00:00Z",
      "rawYaml": {}
    }
  ]
}
```

### 2.2 函数设计

```python
def export_to_json() -> dict:
    """
    功能：导出全部数据为标准 JSON 格式
    返回：完整的数据包 dict（前端负责下载为文件）
    逻辑：
    1. 从 app_state 读取 skills、categories、config
    2. 组装导出数据包
    3. 设置 exportedAt 为当前时间 ISO 格式
    返回格式见 2.1 节
    """

def import_from_json(json_data: dict) -> dict:
    """
    功能：从 JSON 数据导入技能
    参数：json_data - 从 JSON 解析后的完整数据包（格式同导出格式）
    返回：{ imported: N, skipped: N }
    逻辑：
    1. 验证 json_data 格式（必须有 version 和 skills 字段）
    2. 如果缺少 version 或 skills，抛出 ValueError
    3. 遍历 json_data['skills']：
       - skill['id'] 在 app_state.skills 中 → skipped += 1（跳过）
       - skill['id'] 不在 app_state.skills 中 → 追加，imported += 1
    4. 合并 json_data['categories']：
       - 遍历分类，如果 id 已存在则跳过
       - 如果 id 不存在则追加
    5. 合并 json_data['config']：
       - 保留用户原有的 config 设置
       - 只补充导入数据中有但用户没有的设置
    6. 调用 save_data()
    返回：{ imported: N, skipped: N }
    
    异常：
    - 缺少必要字段 → 抛出 ValueError("导入数据格式错误：缺少 skills 字段")
    - JSON 解析失败 → 由调用方（API 路由层）处理
    """

def _validate_import_data(data: dict):
    """
    功能：验证导入数据的格式
    参数：data - 待验证的数据包
    异常：格式不正确时抛出 ValueError，附带具体错误信息
    检查项：
    1. data 必须是 dict
    2. 必须有 'version' 字段
    3. 必须有 'skills' 字段且为 list
    4. skills 中的每个元素必须有 'id'、'name' 字段
    """
```

### 2.3 导入数据合并策略

| 数据类型 | 合并逻辑 |
|----------|----------|
| skills（重复 id） | 跳过保留（skipped +1） |
| skills（新 id） | 追加到列表（imported +1） |
| categories（重复 id） | 跳过 |
| categories（新 id） | 追加 |
| config | 保留用户已有配置，补充缺失项 |

---

## 3. 接口规范

### 3.1 本模块提供的函数接口

| 函数名 | 参数 | 返回值 | 说明 |
|--------|------|--------|------|
| `export_to_json()` | 无 | dict | 导出全部数据 |
| `import_from_json(json_data)` | dict | {imported, skipped} | 导入数据 |
| `_validate_import_data(data)` | dict | None | 验证导入格式 |

### 3.2 被其他模块调用

```python
# B-6 (API 路由层) 调用
from server import export_to_json, import_from_json

# GET /api/export → export_to_json()
# POST /api/import { json_data } → import_from_json(json_data)
```

---

## 4. 开发约束

### 4.1 技术栈约束
- 仅使用 Python 标准库（json, datetime）

### 4.2 数据安全
- 导入操作必须验证数据格式，不能接受非法数据
- 导入失败时不能破坏现有数据（先验证再写入）

### 4.3 导出文件名约定
- 后端只返回 JSON 数据，文件名由前端决定
- 前端默认文件名：`s-super-cat-export-{日期}.json`

### 4.4 编码要求
- 导出 JSON 必须使用 `ensure_ascii=False`，保证中文字符直接显示
- 缩进格式：`indent=2`

---

## 5. 验收标准

### 5.1 功能验收

- [ ] **TC-1**: export_to_json() 返回完整数据包（含 version, exportedAt, config, categories, skills）
- [ ] **TC-2**: export_to_json() 的 exportedAt 为正确 ISO 格式
- [ ] **TC-3**: import_from_json() 正确导入新技能
- [ ] **TC-4**: import_from_json() 遇到重复 id 时跳过（skipped +1）
- [ ] **TC-5**: import_from_json() 正确合并分类（不重复）
- [ ] **TC-6**: 导入的数据写入后可通过导出验证完整性

### 5.2 异常验收

- [ ] **TC-7**: 导入数据缺少 version 字段时抛出 ValueError
- [ ] **TC-8**: 导入数据缺少 skills 字段时抛出 ValueError
- [ ] **TC-9**: 导入数据中技能缺少 id 字段时抛出 ValueError
- [ ] **TC-10**: 导入空 skills 列表时正常处理（imported=0）

### 5.3 测试覆盖率要求

- 单元测试覆盖率：100%
- 必须覆盖：导出完整性、导入新数据、导入重复数据、导入格式错误、空数据导入、导入后导出验证循环
