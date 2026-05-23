# Vibe Coding 启动提示 — frontend-app-shell

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | F-2: frontend-app-shell |
| 模块名称 | 应用框架与顶部操作栏 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `frontend-i18n` 的翻译函数和语言状态 |
| 开发顺序 | 第 8 个 |
| 源任务文件 | `docs/tasks/frontend-app-shell.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 搭建完整的 HTML 页面骨架
2. 通过 CDN 引入 Vue 3、Element Plus、SortableJS
3. 实现全屏 flex 布局（顶部栏 + 左侧栏 + 主内容区）
4. 实现顶部操作栏（Logo、导入/导出/刷新按钮、语言切换）
5. 定义 Vue 应用实例和全局响应式数据模型
6. 定义全局 CSS 样式

### 1.2 关键能力
- 100vh 全屏布局，无滚动条溢出
- 顶部栏 60px 固定高度
- 左侧栏 220px 固定宽度
- 主内容区自适应填满剩余空间
- 中英文双语通过切换开关控制

---

## 2. 详细设计指标

### 2.1 HTML 页面骨架

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>S-Super Cat</title>
  
  <!-- CDN 引入 -->
  <link rel="stylesheet" href="https://unpkg.com/element-plus/dist/index.css">
  
  <style>
    /* ... 全局样式 ... */
  </style>
</head>
<body>
  <div id="app">
    <!-- Vue 模板 -->
  </div>
  
  <!-- CDN 引入 Vue 3 + Element Plus + SortableJS -->
  <script src="https://unpkg.com/vue@3/dist/vue.global.prod.js"></script>
  <script src="https://unpkg.com/element-plus"></script>
  <script src="https://cdn.jsdelivr.net/npm/sortablejs@1.15.0/Sortable.min.js"></script>
  
  <script>
    // Vue 应用代码
    const { createApp, ref, reactive, computed, onMounted, nextTick } = Vue
    
    const app = createApp({
      setup() {
        // ... 组件逻辑
      }
    })
    
    app.use(ElementPlus)
    app.mount('#app')
  </script>
</body>
</html>
```

### 2.2 全局 CSS 样式

```css
/* 全局重置 */
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { height: 100%; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }

/* 应用容器 - 全屏 flex 布局 */
#app { height: 100vh; display: flex; flex-direction: column; }

/* 顶部栏 */
.el-header {
  height: 60px !important;
  display: flex;
  align-items: center;
  padding: 0 20px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  flex-shrink: 0;
}

/* 主体区域 - flex 填满剩余空间 */
.app-body { flex: 1; display: flex; overflow: hidden; }

/* 左侧栏 */
.el-aside {
  width: 220px !important;
  background: #f5f7fa;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

/* 主内容区 */
.el-main {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #fff;
}

/* Logo 和标题 */
.logo-area { display: flex; align-items: center; gap: 8px; font-size: 18px; font-weight: 600; }

/* 按钮组 */
.action-area { display: flex; align-items: center; gap: 10px; margin-left: 40px; }

/* 语言切换区 */
.lang-area { margin-left: auto; display: flex; align-items: center; }
```

### 2.3 顶部操作栏模板

```html
<el-header>
  <!-- 左侧：Logo + 标题 -->
  <div class="logo-area">
    <span style="font-size: 24px;">🐱</span>
    <span>{{ t('appTitle') }}</span>
  </div>
  
  <!-- 中部：操作按钮组 -->
  <div class="action-area">
    <el-dropdown @command="handleImport">
      <el-button type="primary">{{ t('importTitle') }}</el-button>
      <template #dropdown>
        <el-dropdown-menu>
          <el-dropdown-item command="folder">{{ t('importFolder') }}</el-dropdown-item>
          <el-dropdown-item command="json">{{ t('importJson') }}</el-dropdown-item>
        </el-dropdown-menu>
      </template>
    </el-dropdown>
    <el-button @click="handleExport">{{ t('export') }}</el-button>
    <el-button @click="handleRefresh">{{ t('refresh') }}</el-button>
  </div>
  
  <!-- 右侧：语言切换 -->
  <div class="lang-area">
    <el-radio-group :model-value="language" @change="switchLanguage" size="small">
      <el-radio-button value="zh-CN">中文</el-radio-button>
      <el-radio-button value="en">EN</el-radio-button>
    </el-radio-group>
  </div>
</el-header>
```

### 2.4 Vue 响应式数据模型

```javascript
const state = reactive({
  // 技能数据
  skills: [],
  categories: [],
  currentCategory: 'cat-all',
  searchKeyword: '',
  selectedSkills: [],
  
  // 系统状态
  language: detectLanguage(),
  loading: false,
  skillsRootPath: '',
  importResult: null,
  
  // 对话框控制
  dialogEditVisible: false,
  dialogCategoryVisible: false,
  dialogEditCatVisible: false,
  dialogDeleteVisible: false,
  dialogImportVisible: false,
  dialogDeleteBatchVisible: false,
  deleteTarget: null,
  deleteBatchCount: 0,
  
  // 编辑表单
  editForm: { id: '', name: '', description: '', category: '', comment: '' },
  
  // 分类表单
  categoryForm: { id: '', name: '' }
})
```

### 2.5 主体布局模板

```html
<el-container class="app-body">
  <!-- 左侧分类栏 -->
  <el-aside>
    <!-- 分类列表内容 → frontend-category-sidebar -->
  </el-aside>
  
  <!-- 主内容区 -->
  <el-main>
    <!-- 搜索框 + 技能表格 → frontend-skill-table -->
  </el-main>
</el-container>

<!-- 对话框 → frontend-dialogs -->
```

---

## 3. 接口规范

### 3.1 对外暴露的 Vue 响应式状态

| 变量名 | 类型 | 初始值 | 说明 |
|--------|------|--------|------|
| `state.skills` | array | [] | 技能列表 |
| `state.categories` | array | [] | 分类列表 |
| `state.currentCategory` | string | 'cat-all' | 当前选中分类 ID |
| `state.searchKeyword` | string | '' | 搜索关键词 |
| `state.selectedSkills` | array | [] | 选中技能 ID 列表 |
| `state.language` | string | auto-detect | 当前语言 |
| `state.loading` | boolean | false | 全局加载状态 |
| `state.skillsRootPath` | string | '' | 技能根目录路径 |

### 3.2 对话框控制状态

| 变量名 | 类型 | 说明 |
|--------|------|------|
| `state.dialogEditVisible` | boolean | 编辑技能对话框 |
| `state.dialogCategoryVisible` | boolean | 新建分类对话框 |
| `state.dialogEditCatVisible` | boolean | 编辑分类对话框 |
| `state.dialogDeleteVisible` | boolean | 删除确认对话框 |
| `state.dialogImportVisible` | boolean | 导入结果对话框 |
| `state.dialogDeleteBatchVisible` | boolean | 批量删除确认对话框 |

---

## 4. 开发约束

### 4.1 CDN 版本
- Vue 3: `https://unpkg.com/vue@3/dist/vue.global.prod.js`
- Element Plus CSS: `https://unpkg.com/element-plus/dist/index.css`
- Element Plus JS: `https://unpkg.com/element-plus`
- SortableJS: `https://cdn.jsdelivr.net/npm/sortablejs@1.15.0/Sortable.min.js`

### 4.2 布局约束
- 顶部栏固定 60px，不随内容滚动
- 左侧栏宽度 220px，内容超出时内部滚动
- 主内容区自适应，内容超出时内部滚动

### 4.3 文件规范
- 所有代码在 `index.html` 一个文件中

---

## 5. 验收标准

- [ ] **TC-1**: HTML 页面完整，CDN 资源加载正常
- [ ] **TC-2**: 页面布局为全屏三栏结构（顶部 + 左侧 + 主内容）
- [ ] **TC-3**: 顶部栏显示 Logo 和标题、操作按钮、语言切换
- [ ] **TC-4**: 顶部栏高度固定 60px
- [ ] **TC-5**: 左侧栏宽度固定 220px
- [ ] **TC-6**: 主内容区自适应填满剩余空间
- [ ] **TC-7**: Vue 应用正常挂载，无控制台错误
- [ ] **TC-8**: 所有响应式状态按设计定义
- [ ] **TC-9**: 导入按钮下拉菜单正常（从文件夹导入 / 从 JSON 导入）
- [ ] **TC-10**: 语言切换开关正常显示中文/EN 两个选项
