# 前端模块：对话框组件 (Dialogs)

## 模块职责
负责所有弹窗对话框的实现，包括编辑技能、新建分类、编辑分类、删除确认、导入结果等。

## 依赖关系
- 依赖 `frontend-app-shell` 的数据模型
- 依赖 `frontend-api-layer` 的 API 调用

---

## 任务清单

- [ ] **4.1 实现编辑技能对话框**
  - 使用 el-dialog，标题为国际化 "编辑技能" / "Edit Skill"
  - 表单字段（el-form）：
    - 名称（el-input，必填）
    - 描述（el-input type="textarea"）
    - 分类（el-select，选项来自 categories 列表，排除 cat-all 和 cat-other）
    - 备注（el-input type="textarea"）
  - 表单验证：名称为必填项
  - 底部按钮：保存 / 取消
  - 保存时调用 PUT /api/skills/{id}
  - 保存成功后关闭对话框并刷新列表
  - 打开时自动填充当前技能数据到 editForm

- [ ] **4.2 实现新建分类对话框**
  - 使用 el-dialog，标题为国际化 "新建分类" / "New Category"
  - 表单字段：分类名称（el-input，必填）
  - 表单验证：名称为必填且不超过 20 个字符
  - 底部按钮：确定 / 取消
  - 确定时调用 POST /api/categories
  - 成功后关闭对话框并刷新分类列表

- [ ] **4.3 实现编辑分类对话框**
  - 使用 el-dialog，标题为国际化 "编辑分类" / "Edit Category"
  - 表单字段：分类名称（el-input，预填当前名称）
  - 表单验证：名称为必填
  - 底部按钮：保存 / 取消
  - 保存时调用 PUT /api/categories/{id}
  - 成功后关闭对话框并刷新分类列表

- [ ] **4.4 实现删除确认对话框**
  - 使用 el-dialog，标题为国际化 "确认删除" / "Confirm Delete"
  - 提示信息：根据场景显示不同内容
    - 删除技能："确定要删除该技能吗？此操作不可恢复。"
    - 删除分类："删除分类后，该分类下的技能将移至'未分类'。"
  - 底部按钮：确认删除（el-button type="danger"）/ 取消
  - 确认时调用 DELETE /api/skills/{id} 或 DELETE /api/categories/{id}

- [ ] **4.5 实现批量删除确认对话框**
  - 使用 el-dialog，标题为国际化 "确认删除" / "Confirm Delete"
  - 提示信息："确定要删除选中的 N 项技能吗？此操作不可恢复。"
  - 底部按钮：确认删除（el-button type="danger"）/ 取消
  - 确认时调用 POST /api/skills/batch-delete

- [ ] **4.6 实现导入结果对话框**
  - 使用 el-dialog，标题为国际化 "导入结果" / "Import Result"
  - 显示扫描/导入结果信息：
    - 总计 N 项
    - 新增 N 项（绿色）
    - 更新 N 项（橙色）
    - 跳过 N 项（灰色，仅 JSON 导入时）
    - 移除 N 项（红色，仅刷新同步时）
  - 底部按钮：确认

- [ ] **4.7 对话框统一样式**
  - 所有对话框宽度统一为 500px
  - 对话框顶部标题使用主色
  - 表单标签对齐方式统一
  - 按钮间距统一
  - 对话框居中显示
