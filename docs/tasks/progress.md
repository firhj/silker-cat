# S-Super Cat — 总体开发进度 (Overall Progress)

## 模块依赖拓扑

```
backend-data-persistence ← 基础，无依赖
    ↓
backend-skill-parser ← 依赖 data-persistence
    ↓
backend-category-mgmt ← 依赖 data-persistence
    ↓
backend-skill-mgmt ← 依赖 data-persistence + skill-parser + category-mgmt
backend-import-export ← 依赖 data-persistence
    ↓
backend-api-routes ← 依赖以上所有后端模块
backend-folder-ops ← 独立模块
    ↓
（后端完成）
```

```
frontend-i18n ← 独立模块，无依赖
    ↓
frontend-app-shell ← 依赖 i18n
    ↓
frontend-api-layer ← 依赖 app-shell
    ↓
frontend-category-sidebar ← 依赖 api-layer + app-shell
frontend-skill-table ← 依赖 api-layer + app-shell
frontend-dialogs ← 依赖 api-layer + app-shell
    ↓
（所有前端模块组合完成）
```

**推荐开发顺序**：后端全部完成 → 前端全部完成

---

## 后端模块总进度

- [ ] **模块 B-1：数据持久层** → [tasks/backend-data-persistence.md](backend-data-persistence.md)
  - 子任务：8 项 | 状态：未开始
  - 描述：data.json 读写、初始化、备份、文件锁

- [ ] **模块 B-2：文件夹扫描与 YAML 解析** → [tasks/backend-skill-parser.md](backend-skill-parser.md)
  - 子任务：5 项 | 状态：未开始
  - 描述：递归扫描 SKILL.md、解析 YAML 头

- [ ] **模块 B-3：分类管理** → [tasks/backend-category-mgmt.md](backend-category-mgmt.md)
  - 子任务：8 项 | 状态：未开始
  - 描述：分类 CRUD、拖拽排序、自动关键词分类

- [ ] **模块 B-4：技能管理** → [tasks/backend-skill-mgmt.md](backend-skill-mgmt.md)
  - 子任务：7 项 | 状态：未开始
  - 描述：技能 CRUD、批量删除、全量同步

- [ ] **模块 B-5：JSON 导入导出** → [tasks/backend-import-export.md](backend-import-export.md)
  - 子任务：4 项 | 状态：未开始
  - 描述：JSON 格式导入、导出、数据验证

- [ ] **模块 B-6：API 路由与启动脚本** → [tasks/backend-api-routes.md](backend-api-routes.md)
  - 子任务：12 项 | 状态：未开始
  - 描述：Flask 路由注册、统一响应、端口查找、启动入口

---

## 前端模块总进度

- [ ] **模块 F-1：国际化 (i18n)** → [tasks/frontend-i18n.md](frontend-i18n.md)
  - 子任务：7 项 | 状态：未开始
  - 描述：中英文翻译表、语言切换、模板渲染

- [ ] **模块 F-2：应用框架与顶部操作栏** → [tasks/frontend-app-shell.md](frontend-app-shell.md)
  - 子任务：10 项 | 状态：未开始
  - 描述：HTML 骨架、Vue 挂载、全局样式、布局、顶部栏

- [ ] **模块 F-3：API 调用层与数据初始化** → [tasks/frontend-api-layer.md](frontend-api-layer.md)
  - 子任务：12 项 | 状态：未开始
  - 描述：fetch 封装、所有 API 调用、启动初始化、错误处理

- [ ] **模块 F-4：左侧分类栏** → [tasks/frontend-category-sidebar.md](frontend-category-sidebar.md)
  - 子任务：9 项 | 状态：未开始
  - 描述：分类列表、拖拽排序、悬停操作、添加分类

- [ ] **模块 F-5：技能表格** → [tasks/frontend-skill-table.md](frontend-skill-table.md)
  - 子任务：12 项 | 状态：未开始
  - 描述：搜索框、表格展示、复选框、批量操作、空状态

- [ ] **模块 F-6：对话框组件** → [tasks/frontend-dialogs.md](frontend-dialogs.md)
  - 子任务：7 项 | 状态：未开始
  - 描述：编辑技能、新建分类、删除确认、导入结果弹窗

---

## 版本里程碑

| 里程碑 | 条件 | 状态 |
|--------|------|------|
| M1: 后端基础 | B-1 + B-2 + B-3 完成 | ⏳ 未开始 |
| M2: 后端全部 | B-1 ~ B-6 全部完成 | ⏳ 未开始 |
| M3: 前端基础 | F-1 + F-2 + F-3 完成 | ⏳ 未开始 |
| M4: 前端全部 | F-1 ~ F-6 全部完成 | ⏳ 未开始 |
| M5: 集成测试 | 后端 + 前端 全部完成，联调通过 | ⏳ 未开始 |
| M6: v1.0 发布 | 所有验收测试通过 | ⏳ 未开始 |

---

## 验收标准

- [ ] 所有 API 接口响应符合统一格式
- [ ] 文件夹扫描可正确导入 SKILL.md
- [ ] JSON 导入导出数据完整可还原
- [ ] 分类 CRUD 正常（新建、编辑、删除、排序）
- [ ] 技能 CRUD 正常（编辑、删除、批量删除）
- [ ] 搜索筛选功能正常
- [ ] 拖拽排序功能正常
- [ ] 打开文件夹功能正常
- [ ] 中英文切换覆盖所有界面文字
- [ ] 刷新同步功能正常（新增、更新、删除）
- [ ] 异常场景有适当的错误提示
- [ ] 启动脚本正常，端口冲突自动切换

---

*最后更新: 2026-05-23*

*状态图例: ⏳ 未开始 | 🔄 进行中 | ✅ 已完成 | ❌ 受阻*
