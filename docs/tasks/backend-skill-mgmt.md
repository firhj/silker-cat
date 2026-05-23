# 后端模块：技能管理 (Skill Management)

## 模块职责
负责技能的新增、查询、编辑、删除、批量删除、全量同步功能。

## 依赖关系
- 依赖 `backend-data-persistence` 的 app_state 和 save_data()
- 依赖 `backend-skill-parser` 的 scan_folder() 和 parse_skill_md()
- 依赖 `backend-category-mgmt` 的 auto_categorize()

---

## 任务清单

- [ ] **4.1 实现获取技能列表 `get_skills(category=None, keyword=None)`**
  - 从 app_state.skills 读取
  - category 参数：按分类名称过滤
  - keyword 参数：按名称和描述模糊匹配（不区分大小写）
  - 支持两个参数同时使用

- [ ] **4.2 实现获取单个技能 `get_skill(skill_id)`**
  - 根据 id 查找技能
  - 返回技能对象或 None

- [ ] **4.3 实现更新技能 `update_skill(skill_id, data)`**
  - data 包含：name, description, category, comment
  - 只更新传入的非空字段
  - 调用 save_data()

- [ ] **4.4 实现删除单个技能 `delete_skill(skill_id)`**
  - 从 skills 列表中移除
  - 调用 save_data()

- [ ] **4.5 实现批量删除 `batch_delete_skills(skill_ids)`**
  - 遍历 skill_ids 列表批量移除
  - 返回实际删除数量
  - 调用 save_data()

- [ ] **4.6 实现全量同步 `sync_skills(folder_path)`**
  - 调用 scan_folder(folder_path) 获取文件系统中的技能列表
  - 读取当前 app_state.skills
  - 比对逻辑：
    - 文件系统中有、app_state 中没有 → 标记为 added（调用 parse_skill_md + auto_categorize）
    - 两者都有 → 标记为 updated（更新信息）
    - app_state 中有、文件系统中没有 → 标记为 removed
  - 更新 app_state.skills
  - 更新 app_state.skillsRootPath
  - 调用 save_data()
  - 返回 { total, added, updated, removed, skills }

- [ ] **4.7 编写单元测试**
  - 测试新增技能列表查询
  - 测试分类筛选和关键词搜索
  - 测试技能编辑
  - 测试单条和批量删除
  - 测试全量同步的新增/更新/删除比对
