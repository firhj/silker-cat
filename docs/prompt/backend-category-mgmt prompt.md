# Vibe Coding 启动提示 — backend-category-mgmt

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | B-3: backend-category-mgmt |
| 模块名称 | 分类管理（含自动分类） |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `backend-data-persistence` 的 app_state 和 save_data() |
| 开发顺序 | 第 3 个 |
| 源任务文件 | `docs/tasks/backend-category-mgmt.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 分类的全生命周期管理：新建、编辑、删除
2. 分类的拖拽排序
3. 导入技能时的自动分类（按名称和描述关键词匹配）

### 1.2 关键能力
- 预设 5 个内置分类（开发工具、办公效率、系统工具、沟通协作、创意设计）+ 1 个兜底分类（未分类）
- 内置分类不可删除
- 新建分类时自动生成 id 和排序号
- 删除分类时，该分类下的技能自动转移到"未分类"
- 自动分类基于关键词匹配，支持默认规则和用户自定义规则合并

---

## 2. 详细设计指标

### 2.1 预设关键词映射表

```python
DEFAULT_CATEGORY_RULES = {
    '开发工具': ['development', 'dev', 'coding', 'program', 'programming',
                 'git', 'compiler', 'debug', 'deploy', '代码', '开发',
                 '编程', '编译', '调试', '部署'],
    '办公效率': ['productivity', 'office', 'document', 'documentation',
                 'write', 'writing', 'template', 'report', '办公', '效率',
                 '文档', '写作', '模板', '报表', '协作'],
    '系统工具': ['system', 'tool', 'utility', 'shell', 'command',
                 'terminal', 'script', 'config', '系统', '工具', '命令行',
                 '终端', '脚本', '配置'],
    '沟通协作': ['communication', 'chat', 'message', 'messaging', 'email',
                 'calendar', 'meeting', 'notification', 'lark', '飞书',
                 '沟通', '聊天', '消息', '邮件', '日历', '会议', '通知'],
    '创意设计': ['design', 'creative', 'slide', 'presentation', 'visual',
                 'ui', 'ux', 'animation', 'image', '设计', '创意', '幻灯片',
                 '视觉', '动画', '图片', '演示']
}
```

### 2.2 函数设计

```python
def auto_categorize(skill: dict, user_rules: dict = None) -> str:
    """
    功能：根据技能的名称和描述自动匹配分类
    参数：
        skill: 技能数据（必须包含 name 和 description）
        user_rules: 用户自定义规则（可选），格式同 DEFAULT_CATEGORY_RULES
    返回：匹配到的分类名称，未匹配返回 "未分类"
    逻辑：
    1. 合并规则：user_rules 优先覆盖 DEFAULT_CATEGORY_RULES
    2. 提取 name 和 description，转为小写
    3. 遍历分类规则，检查关键词是否命中
    4. 优先匹配 name，再匹配 description
    5. 返回第一个匹配成功的分类名称
    6. 未匹配 → 返回 "未分类"
    """

def get_categories() -> list[dict]:
    """
    返回：当前所有分类列表（按 sortOrder 排序）
    注意：返回数据直接从 app_state.categories 读取
    """

def add_category(name: str) -> dict:
    """
    功能：新建分类
    逻辑：
    1. 分类名称不能为空，不能超过 20 个字符
    2. 生成唯一的分类 id：'cat-' + uuid4 简短形式（前 8 位）
    3. sortOrder = 当前最大排序号 + 1
    4. builtin = False
    5. 追加到 app_state.categories
    6. 调用 save_data()
    返回：新创建的分类对象 { id, name, sortOrder, builtin }
    """

def update_category(cat_id: str, name: str) -> dict:
    """
    功能：更新分类名称
    逻辑：根据 cat_id 查找并更新 name
    返回：更新后的分类对象
    异常：cat_id 不存在时返回 None
    """

def delete_category(cat_id: str):
    """
    功能：删除分类
    逻辑：
    1. 检查分类的 builtin 属性，内置分类不可删除
    2. 不允许删除 cat-all 和 cat-other
    3. 找到要删除的分类的名称
    4. 遍历所有技能，将 category === 该名称的技能改为 "未分类"
    5. 从 categories 列表中移除该分类
    6. 调用 save_data()
    异常：builtin=True 时抛出 ValueError("内置分类不可删除")
    """

def reorder_categories(category_ids: list[str]):
    """
    功能：更新分类排序
    参数：category_ids - 按新顺序排列的分类 ID 列表
    逻辑：
    1. cat-all（全部）始终保持 sortOrder=0，不受影响
    2. 遍历 category_ids，按顺序更新每个分类的 sortOrder（从 1 递增）
    3. 调用 save_data()
    """
```

### 2.3 预设分类表

| id | 名称 (zh-CN) | 名称 (en) | sortOrder | builtin | 可否删除 |
|----|-------------|-----------|-----------|---------|---------|
| cat-all | 全部 | All | 0 | true | 否（前端专属） |
| cat-dev | 开发工具 | Development | 1 | true | 否 |
| cat-office | 办公效率 | Productivity | 2 | true | 否 |
| cat-system | 系统工具 | System Tools | 3 | true | 否 |
| cat-comm | 沟通协作 | Communication | 4 | true | 否 |
| cat-design | 创意设计 | Creative Design | 5 | true | 否 |
| cat-other | 未分类 | Uncategorized | 99 | true | 否（兜底分类） |

---

## 3. 接口规范

### 3.1 本模块提供的函数接口

| 函数名 | 参数 | 返回值 | 说明 |
|--------|------|--------|------|
| `auto_categorize(skill, user_rules)` | dict, dict | str | 自动分类 |
| `get_categories()` | 无 | list[dict] | 获取分类列表 |
| `add_category(name)` | str | dict | 新建分类 |
| `update_category(cat_id, name)` | str, str | dict | 更新分类名称 |
| `delete_category(cat_id)` | str | None | 删除分类 |
| `reorder_categories(category_ids)` | list[str] | None | 更新排序 |

### 3.2 被其他模块调用

```python
# B-4 (技能管理) 调用自动分类
from server import auto_categorize
category = auto_categorize(skill, app_state['config']['autoCategoryRules'])

# 前端 API 路由调用分类管理
from server import get_categories, add_category, update_category, delete_category
```

---

## 4. 开发约束

### 4.1 技术栈约束
- 仅使用 Python 标准库 + PyYAML（已有）
- 分类 id 生成使用 `uuid` 标准库

### 4.2 业务规则约束
- `cat-all` 不在分类 CRUD 范围内（前端"全部"项由前端固定处理）
- `cat-other` 不可手动删除
- 自动分类时，名称匹配优先级高于描述匹配
- 关键词匹配不区分大小写

### 4.3 数据一致性
- 删除分类后必须确保没有技能属于已删除的分类
- 排序更新后所有分类的 sortOrder 必须连续（1,2,3... 无跳跃）

---

## 5. 验收标准

### 5.1 功能验收

- [ ] **TC-1**: 自动分类能正确匹配各类关键词
- [ ] **TC-2**: 自动分类优先匹配名称再匹配描述
- [ ] **TC-3**: 未匹配任何关键词时归入"未分类"
- [ ] **TC-4**: 新建分类正确设置 id、sortOrder、builtin
- [ ] **TC-5**: 编辑分类名称后生效
- [ ] **TC-6**: 删除分类时技能正确转移到"未分类"
- [ ] **TC-7**: 拖拽排序后 sortOrder 正确更新

### 5.2 异常验收

- [ ] **TC-8**: 删除内置分类时抛出异常
- [ ] **TC-9**: 删除 cat-other 时抛出异常
- [ ] **TC-10**: 新建空名称分类时处理（返回错误）
- [ ] **TC-11**: 用户规则合并时正确覆盖默认规则

### 5.3 测试覆盖率要求

- 单元测试覆盖率：100%
- 必须覆盖：每个关键词分类的命中情况、分类 CRUD、内置分类保护、技能转移、排序、用户规则合并
