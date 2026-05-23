# Vibe Coding 启动提示 — frontend-i18n

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | F-1: frontend-i18n |
| 模块名称 | 国际化 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 无（独立模块，被所有前端模块依赖） |
| 开发顺序 | 第 7 个（第一个前端模块） |
| 源任务文件 | `docs/tasks/frontend-i18n.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 定义完整的中英文翻译表
2. 提供语言切换功能
3. 提供翻译辅助函数 `t(key, params)` 供所有前端组件使用
4. 在 Element Plus 组件库中同步切换语言

### 1.2 关键能力
- 支持中文（zh-CN）和英文（en）两种语言
- 翻译函数支持参数替换（如 `t('totalItems', {count: 42})`）
- 语言选择持久化到 localStorage
- 首次使用自动检测浏览器语言
- 切换后界面即时更新

---

## 2. 详细设计指标

### 2.1 翻译表数据结构

```javascript
const i18n = {
  'zh-CN': {
    // 应用标题
    appTitle: 'S-Super Cat 技能管理器',
    
    // 顶部操作栏
    importTitle: '导入',
    importFolder: '从文件夹导入',
    importJson: '从 JSON 导入',
    export: '导出',
    refresh: '更新',
    
    // 搜索
    searchPlaceholder: '搜索技能名称或描述...',
    
    // 分类栏
    categoryAll: '全部',
    addCategory: '+ 添加分类',
    editCategory: '编辑分类',
    deleteCategory: '删除分类',
    newCategory: '新建分类',
    categoryName: '分类名称',
    
    // 表格列头
    colCategory: '分类',
    colName: '名称',
    colDescription: '描述',
    colComment: '备注',
    colAction: '操作',
    
    // 操作按钮
    edit: '编辑',
    delete: '删除',
    openFolder: '打开文件夹',
    save: '保存',
    cancel: '取消',
    confirm: '确认',
    
    // 对话框
    editSkill: '编辑技能',
    skillName: '技能名称',
    description: '描述',
    comment: '备注',
    confirmDelete: '确认删除',
    confirmDeleteMsg: '确定要删除该技能吗？此操作不可恢复。',
    confirmDeleteBatch: '确定要删除选中的 {count} 项技能吗？此操作不可恢复。',
    deleteCategoryMsg: '删除分类后，该分类下的技能将移至"未分类"。',
    batchDelete: '批量删除',
    
    // 导入结果
    scanResult: '扫描结果',
    scanComplete: '扫描完成',
    added: '新增',
    updated: '更新',
    removed: '移除',
    importResult: '导入结果',
    imported: '导入成功',
    skipped: '跳过（重复）',
    noSkillsFound: '未找到技能文件',
    operationSuccess: '操作成功',
    openFolderSuccess: '已打开文件夹',
    openFolderFailed: '打开文件夹失败',
    
    // 统计
    totalItems: '共 {count} 项',
    selectedItems: '已选择 {count} 项',
    
    // 文件夹选择
    selectFolder: '选择文件夹',
    folderPath: '文件夹路径',
    browse: '浏览...',
    
    // 空状态
    noData: '暂无技能',
    noDataInCategory: '当前分类下无技能',
    noSearchResult: '未找到匹配的技能',
  },
  'en': {
    appTitle: 'S-Super Cat Skill Manager',
    importTitle: 'Import',
    importFolder: 'Import from Folder',
    importJson: 'Import from JSON',
    export: 'Export',
    refresh: 'Refresh',
    searchPlaceholder: 'Search skill name or description...',
    categoryAll: 'All',
    addCategory: '+ Add Category',
    editCategory: 'Edit Category',
    deleteCategory: 'Delete Category',
    newCategory: 'New Category',
    categoryName: 'Category Name',
    colCategory: 'Category',
    colName: 'Name',
    colDescription: 'Description',
    colComment: 'Comment',
    colAction: 'Action',
    edit: 'Edit',
    delete: 'Delete',
    openFolder: 'Open Folder',
    save: 'Save',
    cancel: 'Cancel',
    confirm: 'Confirm',
    editSkill: 'Edit Skill',
    skillName: 'Skill Name',
    description: 'Description',
    comment: 'Comment',
    confirmDelete: 'Confirm Delete',
    confirmDeleteMsg: 'Are you sure you want to delete this skill? This action cannot be undone.',
    confirmDeleteBatch: 'Are you sure you want to delete {count} skills? This action cannot be undone.',
    deleteCategoryMsg: 'Skills under this category will be moved to "Uncategorized".',
    batchDelete: 'Batch Delete',
    scanResult: 'Scan Result',
    scanComplete: 'Scan Complete',
    added: 'Added',
    updated: 'Updated',
    removed: 'Removed',
    importResult: 'Import Result',
    imported: 'Imported',
    skipped: 'Skipped (duplicate)',
    noSkillsFound: 'No skill files found.',
    operationSuccess: 'Operation successful',
    openFolderSuccess: 'Folder opened',
    openFolderFailed: 'Failed to open folder',
    totalItems: 'Total {count} items',
    selectedItems: '{count} items selected',
    selectFolder: 'Select Folder',
    folderPath: 'Folder Path',
    browse: 'Browse...',
    noData: 'No skills yet',
    noDataInCategory: 'No skills in this category',
    noSearchResult: 'No matching skills found',
  }
}
```

### 2.2 翻译函数实现

```javascript
/**
 * 翻译函数
 * @param {string} key - 翻译键名
 * @param {object} params - 参数替换对象（可选）
 * @returns {string} 翻译后的文本
 */
function t(key, params = {}) {
  const text = i18n[state.language][key] || key
  // 替换参数占位符 {name}
  return text.replace(/\{(\w+)\}/g, (_, k) => params[k] !== undefined ? params[k] : `{${k}}`)
}
```

### 2.3 语言切换逻辑

```javascript
function switchLanguage(lang) {
  // 1. 更新响应式状态
  state.language = lang
  
  // 2. 保存到 localStorage
  localStorage.setItem('s-super-cat-language', lang)
  
  // 3. 更新 Element Plus 语言包
  // 使用 Element Plus 的 locale API
  // 中文：import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
  // 英文：import en from 'element-plus/dist/locale/en.mjs'
}
```

### 2.4 初始化语言检测

```javascript
function detectLanguage() {
  // 1. 检查 localStorage
  const saved = localStorage.getItem('s-super-cat-language')
  if (saved) return saved
  
  // 2. 检测浏览器语言
  const browserLang = navigator.language || navigator.userLanguage
  if (browserLang && browserLang.startsWith('zh')) return 'zh-CN'
  
  // 3. 默认英文
  return 'en'
}
```

---

## 3. 接口规范

### 3.1 对外暴露的接口

| 名称 | 类型 | 说明 |
|------|------|------|
| `i18n` | object | 翻译数据表（zh-CN / en） |
| `t(key, params)` | function | 翻译函数，返回翻译文本 |
| `switchLanguage(lang)` | function | 切换语言 |
| `detectLanguage()` | function | 检测初始语言 |
| `state.language` | string | 当前语言状态 |

---

## 4. 开发约束

### 4.1 技术栈约束
- 所有翻译数据内嵌在 index.html 的 `<script>` 中
- 不引入第三方 i18n 库

### 4.2 使用规范
- 所有前端模板中的用户可见文本必须通过 `t()` 函数渲染
- 禁止硬编码中文或英文字符串

### 4.3 Element Plus 语言切换
```javascript
// 引入语言包（使用 CDN）
// zh-cn: https://unpkg.com/element-plus/dist/locale/zh-cn.min.mjs
// en:     https://unpkg.com/element-plus/dist/locale/en.min.mjs

// 在 Vue 应用中配置 locale
app.use(ElementPlus, { locale: zhCn })  // 或 en
```

---

## 5. 验收标准

- [ ] **TC-1**: 所有翻译键值对完整（zh-CN 和 en 键数一致）
- [ ] **TC-2**: t() 函数正确返回对应语言的文本
- [ ] **TC-3**: t() 函数支持参数替换
- [ ] **TC-4**: t() 函数在 key 不存在时返回 key 本身
- [ ] **TC-5**: switchLanguage() 切换后界面文本即时更新
- [ ] **TC-6**: 切换后 localStorage 保存语言设置
- [ ] **TC-7**: 页面刷新后语言设置从 localStorage 恢复
- [ ] **TC-8**: 首次访问时正确检测浏览器语言
- [ ] **TC-9**: Element Plus 组件跟随语言切换
