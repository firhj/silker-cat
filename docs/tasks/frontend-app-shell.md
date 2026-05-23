# 前端模块：应用框架与顶部操作栏 (App Shell & Top Toolbar)

## 模块职责
负责 HTML 页面骨架、Vue 应用挂载、CSS 全局样式、顶部操作栏组件的实现。

## 依赖关系
- 被所有前端组件依赖
- 依赖 `frontend-api-layer` 的 API 调用

---

## 任务清单

- [ ] **1.1 搭建 HTML 页面骨架**
  - 声明 HTML5 DOCTYPE 和 utf-8 编码
  - 通过 CDN 引入 Vue 3、Element Plus（CSS + JS）、Element Plus Icons
  - 引入 SortableJS 用于拖拽（CDN）
  - 设置 viewport meta 标签

- [ ] **1.2 实现 CSS 全局样式**
  - 全局 margin/padding 归零
  - 设置字体族（系统默认字体）
  - 定义 CSS 变量（主色 #409EFF、成功色 #67C23A、警告色 #E6A23C、危险色 #F56C6C）
  - 全局布局样式（100vh 全屏、flex 布局）

- [ ] **1.3 创建 Vue 应用实例并挂载**
  - 使用 Vue.createApp() 创建应用
  - 注册 Element Plus 插件
  - 挂载到 `#app` 元素

- [ ] **1.4 实现 Vue 数据模型（全局状态）**
  - skills: [] — 技能列表
  - categories: [] — 分类列表
  - currentCategory: 'cat-all' — 当前选中分类 ID
  - searchKeyword: '' — 搜索关键词
  - selectedSkills: [] — 选中技能 ID 列表
  - language: 'zh-CN' — 当前语言
  - loading: false — 加载状态
  - skillsRootPath: '' — 技能根目录

- [ ] **1.5 实现 el-container 整体布局**
  - el-header 顶部栏（60px 高度）
  - el-container 主体区域（flex 填满剩余高度）
  - el-aside 左侧栏（220px 宽度）
  - el-main 主内容区（自适应）

- [ ] **1.6 实现顶部操作栏左侧区域**
  - 显示系统 Logo 图标（🐱 emoji 或 SVG）
  - 显示系统名称 "S-Super Cat"
  - 样式：左对齐，字体加粗

- [ ] **1.7 实现顶部操作栏中部按钮组**
  - "导入"按钮（el-dropdown，含下拉菜单：从文件夹导入 / 从 JSON 导入）
  - "导出"按钮（直接触发导出）
  - "更新"按钮（触发刷新同步）
  - 按钮之间适当间距

- [ ] **1.8 实现顶部操作栏右侧语言切换**
  - 与其他按钮分开摆放（靠右对齐）
  - 使用 el-switch 或 el-radio-group 实现中/EN 切换
  - 切换时触发语言变更逻辑

- [ ] **1.9 实现表格底部统计栏**
  - 显示 "共 N 项" 统计信息
  - 使用国际化文本

- [ ] **1.10 实现加载状态指示**
  - API 请求期间显示 v-loading 效果
  - 使用 Element Plus 的 loading 指令或组件
