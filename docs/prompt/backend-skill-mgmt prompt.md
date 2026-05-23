# Vibe Coding 启动提示 — backend-skill-mgmt

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | B-4: backend-skill-mgmt |
| 模块名称 | 技能管理 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `backend-data-persistence` 的 app_state 和 save_data() |
| | 依赖 `backend-skill-parser` 的 scan_folder() 和 parse_skill_md() |
| | 依赖 `backend-category-mgmt` 的 auto_categorize() |
| 开发顺序 | 第 4 个 |
| 源任务文件 | `docs/tasks/backend-skill-mgmt.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 技能列表的查询（支持按分类筛选和关键词搜索）
2. 单个技能查询
3. 编辑技能信息（名称、描述、分类、备注）
4. 删除单个技能
5. 批量删除技能
6. 全量同步——扫描文件夹并与现有数据比对（新增、更新、删除）

### 1.2 关键能力
- 查询接口支持 `category` 和 `keyword` 双参数联合筛选
- 更新技能时只更新传入的字段（部分更新）
- 全量同步时能准确识别新增、更新、删除三种状态
- 全量同步不丢失用户添加的自定义备注（comment 字段）

---

## 2. 详细设计指标

### 2.1 函数设计

```python
def get_skills(category: str = None, keyword: str = None) -> list[dict]:
    """
    功能：获取技能列表，支持按分类和关键词筛选
    参数：
        category: 分类名称（可选），精确匹配
        keyword: 搜索关键词（可选），模糊匹配 name 和 description
    逻辑：
    1. 从 app_state.skills 读取
    2. 如果 category 有值，按 category 精确过滤
    3. 如果 keyword 有值，转为小写后模糊匹配 name 和 description
    4. 两个参数同时使用时取交集
    返回：筛选后的技能列表
    """

def get_skill(skill_id: str) -> dict:
    """
    功能：根据 id 获取单个技能
    返回：技能 dict，未找到返回 None
    """

def update_skill(skill_id: str, data: dict) -> dict:
    """
    功能：更新技能信息（部分更新）
    参数：
        skill_id: 技能 id
        data: 包含要更新的字段 { name?, description?, category?, comment? }
    逻辑：
    1. 根据 skill_id 查找技能
    2. 只更新 data 中提供的字段（非空则更新）
    3. 调用 save_data()
    返回：更新后的技能对象
    异常：未找到 → 返回 None
    """

def delete_skill(skill_id: str):
    """
    功能：删除单个技能
    逻辑：从 app_state.skills 列表中移除
    返回：成功返回 True，技能不存在返回 False
    """

def batch_delete_skills(skill_ids: list[str]) -> int:
    """
    功能：批量删除技能
    参数：skill_ids - 要删除的技能 id 列表
    返回：实际删除的数量
    """

def sync_skills(folder_path: str) -> dict:
    """
    功能：全量同步——扫描文件夹并与现有数据比对
    参数：folder_path - 要扫描的根目录路径
    返回：
    {
        'total': 42,      # 文件系统中技能总数
        'added': 3,       # 新增技能数
        'updated': 2,     # 更新技能数
        'removed': 1,     # 移除技能数
        'skills': [...]   # 同步后的完整技能列表
    }
    逻辑：
    1. 调用 scan_folder(folder_path) 获取文件系统中的当前技能列表
    2. 读取 app_state.skills 获取内存中的现有技能
    3. 比对逻辑（关键）：

       for 文件系统中的每个 skill:
           if skill['id'] 不在 app_state 中:
               → 新增：调用 auto_categorize() 设置分类，记录 added += 1
           if skill['id'] 在 app_state 中:
               → 更新：保留原有 comment，更新其他字段，记录 updated += 1
       
       for app_state 中的每个 skill:
           if skill['id'] 不在文件系统中:
               → 移除：从列表中删除，记录 removed += 1

    4. 更新 app_state.skills（保留用户自定义的 comment 字段）
    5. 更新 app_state.skillsRootPath = folder_path
    6. 调用 save_data()
    """
```

### 2.2 全量同步的"保留备注"规则

```python
"""
全量同步时，用户的 comment（备注）字段是用户手动输入的数据，
不能被文件系统中的内容覆盖。规则如下：

新增技能：    comment = ''（空字符串）
              category = auto_categorize() 结果

更新技能（已存在）：
              comment = 保留原有 comment（不覆盖）
              category：如果文件系统扫到的分类为空，则保留原有分类
                       如果文件系统扫到的分类有值（自动分类），则更新

已删除技能：  直接从列表中移除
"""
```

---

## 3. 接口规范

### 3.1 本模块提供的函数接口

| 函数名 | 参数 | 返回值 | 说明 |
|--------|------|--------|------|
| `get_skills(category, keyword)` | str, str | list[dict] | 查询技能列表 |
| `get_skill(skill_id)` | str | dict/None | 查询单个技能 |
| `update_skill(skill_id, data)` | str, dict | dict/None | 更新技能 |
| `delete_skill(skill_id)` | str | bool | 删除技能 |
| `batch_delete_skills(skill_ids)` | list[str] | int | 批量删除 |
| `sync_skills(folder_path)` | str | dict | 全量同步 |

### 3.2 被其他模块调用

```python
# B-6 (API 路由层) 调用所有函数
# 前端 API 请求 → 路由层 → 调用技能管理函数
from server import get_skills, update_skill, delete_skill, sync_skills
```

---

## 4. 开发约束

### 4.1 数据一致性
- `sync_skills` 必须保证原子性：要么全部成功，要么回滚
- 更新技能时不能丢失 comment 字段

### 4.2 性能要求
- `get_skills` 中的搜索使用线性搜索即可（数据量预计 < 200 条）
- `sync_skills` 中的比对使用 dict 查找（O(1)），不要用列表遍历

### 4.3 代码放置
- 所有代码放在 `server.py` 文件中
- 函数定义在分类管理模块之后、JSON 导入导出模块之前

---

## 5. 验收标准

### 5.1 功能验收

- [ ] **TC-1**: get_skills() 返回所有技能列表
- [ ] **TC-2**: get_skills(category='开发工具') 正确过滤分类
- [ ] **TC-3**: get_skills(keyword='test') 正确搜索名称和描述
- [ ] **TC-4**: get_skill(id) 返回正确的单个技能
- [ ] **TC-5**: update_skill() 正确更新指定字段
- [ ] **TC-6**: update_skill() 未传入的字段保持不变
- [ ] **TC-7**: delete_skill() 正确删除技能
- [ ] **TC-8**: batch_delete_skills() 正确批量删除

### 5.2 同步功能验收

- [ ] **TC-9**: sync_skills 正确识别新增技能并设置分类
- [ ] **TC-10**: sync_skills 正确识别已删除技能并移除
- [ ] **TC-11**: sync_skills 更新已存在技能时保留 comment
- [ ] **TC-12**: sync_skills 返回的统计数据准确

### 5.3 异常验收

- [ ] **TC-13**: 更新不存在的技能返回 None
- [ ] **TC-14**: 删除不存在的技能返回 False
- [ ] **TC-15**: 批量删除部分不存在时不影响存在的删除

### 5.4 测试覆盖率要求

- 单元测试覆盖率：100%
- 必须覆盖：所有 CRUD 操作、分类+关键词联合筛选、全量同步三种状态、comment 保留
