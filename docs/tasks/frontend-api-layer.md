# 前端模块：API 调用层与数据初始化 (API Layer & Initialization)

## 模块职责
负责封装所有后端 API 的 fetch 调用、应用启动时的数据初始化、错误提示处理。

## 依赖关系
- 依赖 `backend-api-routes` 提供的所有 REST API
- 被所有前端模块依赖

---

## 任务清单

- [ ] **6.1 封装基础 fetch 函数 `apiRequest(method, url, body=null)`**
  - 自动添加 Content-Type: application/json 请求头
  - body 为对象时自动 JSON.stringify
  - 统一处理响应：状态码非 200 时抛出错误
  - 解析 JSON 响应并返回 data 字段

- [ ] **6.2 实现技能相关 API 调用**
  - `fetchSkills(category?, keyword?)` → GET /api/skills
  - `fetchSkill(id)` → GET /api/skills/{id}
  - `updateSkill(id, data)` → PUT /api/skills/{id}
  - `deleteSkill(id)` → DELETE /api/skills/{id}
  - `batchDeleteSkills(ids)` → POST /api/skills/batch-delete

- [ ] **6.3 实现分类相关 API 调用**
  - `fetchCategories()` → GET /api/categories
  - `addCategory(name)` → POST /api/categories
  - `updateCategory(id, name)` → PUT /api/categories/{id}
  - `deleteCategory(id)` → DELETE /api/categories/{id}
  - `reorderCategories(categoryIds)` → PUT /api/categories/reorder

- [ ] **6.4 实现导入导出 API 调用**
  - `scanFolder(folderPath)` → POST /api/scan
  - `importFromJson(jsonData)` → POST /api/import
  - `exportToJson()` → GET /api/export

- [ ] **6.5 实现配置相关 API 调用**
  - `fetchConfig()` → GET /api/config
  - `updateConfig(data)` → PUT /api/config

- [ ] **6.6 实现文件夹操作 API 调用**
  - `openFolder(skillId)` → POST /api/open-folder

- [ ] **6.7 实现应用启动时数据初始化**
  - 在 Vue 的 mounted 或 onMounted 生命周期中
  - 同时请求：fetchSkills(), fetchCategories(), fetchConfig()
  - 使用 Promise.all 并行请求
  - 将结果写入 Vue 响应式状态
  - 从 config 中恢复语言设置和 skillsRootPath

- [ ] **6.8 实现文件夹扫描的文件夹选择交互**
  - 方式一：使用 input type="file" webkitdirectory 选择文件夹
  - 方式二：使用 input 输入框手动输入路径
  - 两种方式都支持

- [ ] **6.9 实现 JSON 导入的文件选择交互**
  - 使用 input type="file" accept=".json" 选择文件
  - 使用 FileReader 读取文件内容为文本
  - 解析 JSON 后发送到后端

- [ ] **6.10 实现 JSON 导出的文件下载交互**
  - 接收后端返回的 JSON 数据
  - 创建 Blob 对象（application/json 类型）
  - 创建临时 <a> 标签并触发 click 下载
  - 文件名：s-super-cat-export-{日期}.json

- [ ] **6.11 实现统一的错误处理与提示**
  - API 调用失败时使用 ElMessage.error 显示错误信息
  - 网络错误提示：无法连接到服务器
  - 业务错误提示：显示后端返回的错误信息
  - 所有 try-catch 统一处理

- [ ] **6.12 实现加载状态管理**
  - API 请求开始前设置 loading = true
  - 请求结束后设置 loading = false
  - 支持同时多个请求的 loading 状态合并
