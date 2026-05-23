# 后端模块：分类管理 (Category Management)

## 模块职责
负责分类的新建、编辑、删除、排序，以及自动关键词分类功能。

## 依赖关系
- 依赖 `backend-data-persistence` 的 app_state 和 save_data()

---

## 任务清单

- [ ] **3.1 定义预设关键词映射表 `DEFAULT_CATEGORY_RULES`**
  - 开发工具：development, dev, coding, program, git, debug, 开发, 编程, 代码...
  - 办公效率：productivity, office, document, write, 办公, 效率, 文档...
  - 系统工具：system, tool, utility, shell, command, 系统, 工具...
  - 沟通协作：communication, chat, message, email, lark, 沟通, 消息, 飞书...
  - 创意设计：design, creative, slide, presentation, visual, 设计, 创意...

- [ ] **3.2 实现自动分类函数 `auto_categorize(skill, user_rules=None)`**
  - 合并默认规则和用户自定义规则
  - 提取技能 name 和 description，转为小写
  - 遍历分类规则，优先匹配 name 再匹配 description
  - 返回第一个匹配成功的分类名称
  - 未匹配时返回 "未分类"

- [ ] **3.3 实现获取分类列表 `get_categories()`**
  - 从 app_state 读取 categories
  - 按 sortOrder 排序后返回
  - "全部"（cat-all）固定为 sortOrder=0

- [ ] **3.4 实现新建分类 `add_category(name)`**
  - 生成唯一 id: 'cat-' + uuid4 简短形式
  - sortOrder = 当前最大排序号 + 1
  - builtin = False
  - 追加到 categories 列表
  - 调用 save_data()

- [ ] **3.5 实现更新分类 `update_category(cat_id, name)`**
  - 根据 cat_id 查找分类
  - 更新 name 字段
  - 调用 save_data()

- [ ] **3.6 实现删除分类 `delete_category(cat_id)`**
  - 检查分类的 builtin 属性（内置分类不可删除）
  - 不支持删除 cat-all 和 cat-other
  - 查找该分类下所有技能，将其 category 改为 "未分类"
  - 从 categories 列表中移除
  - 调用 save_data()

- [ ] **3.7 实现分类排序 `reorder_categories(category_ids)`**
  - 接收按新顺序排列的 category_ids 列表
  - 遍历更新每个分类的 sortOrder
  - cat-all 不受影响（始终 order=0）
  - 调用 save_data()

- [ ] **3.8 编写单元测试**
  - 测试自动分类（各类关键词命中情况）
  - 测试分类 CRUD
  - 测试删除分类时技能转移
  - 测试内置分类不可删除
  - 测试排序更新
