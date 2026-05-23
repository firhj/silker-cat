# Vibe Coding 启动提示 — frontend-api-layer

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | F-3: frontend-api-layer |
| 模块名称 | API 调用层与数据初始化 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `frontend-app-shell` 的 state 数据模型 |
| 开发顺序 | 第 9 个 |
| 源任务文件 | `docs/tasks/frontend-api-layer.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 封装统一的 fetch API 调用工具函数
2. 封装所有后端 REST API 的调用方法
3. 应用启动时初始化数据加载
4. 实现文件夹选择、JSON 文件选择、JSON 文件下载的用户交互
5. 统一的错误处理和加载状态管理

### 1.2 关键能力
- 基础 fetch 封装：自动设置 JSON 头、解析响应、错误处理
- 16 个后端 API 的完整封装
- 应用启动时并行加载 skills、categories、config
- 文件夹选择：支持 input webkitdirectory 和手动输入路径
- JSON 导出：Blob 下载

---

## 2. 详细设计指标

### 2.1 基础 fetch 函数

```javascript
const API_BASE = ''  // 同源请求，不需要前缀

async function apiRequest(method, url, body = null) {
  const options = {
    method,
    headers: { 'Content-Type': 'application/json' }
  }
  if (body !== null) {
    options.body = JSON.stringify(body)
  }
  
  const response = await fetch(url, options)
  const result = await response.json()
  
  if (result.code !== 200) {
    throw new Error(result.message || '请求失败')
  }
  
  return result.data
}
```

### 2.2 API 调用封装

```javascript
// ===== 技能管理 API =====
async function fetchSkills(category, keyword) { /* GET /api/skills */ }
async function fetchSkill(id) { /* GET /api/skills/:id */ }
async function updateSkill(id, data) { /* PUT /api/skills/:id */ }
async function deleteSkill(id) { /* DELETE /api/skills/:id */ }
async function batchDeleteSkills(ids) { /* POST /api/skills/batch-delete */ }

// ===== 扫描同步 API =====
async function scanFolder(folderPath) { /* POST /api/scan */ }

// ===== 导入导出 API =====
async function importFromJson(jsonData) { /* POST /api/import */ }
async function exportToJson() { /* GET /api/export */ }

// ===== 分类管理 API =====
async function fetchCategories() { /* GET /api/categories */ }
async function addCategory(name) { /* POST /api/categories */ }
async function updateCategory(id, name) { /* PUT /api/categories/:id */ }
async function deleteCategory(id) { /* DELETE /api/categories/:id */ }
async function reorderCategories(categoryIds) { /* PUT /api/categories/reorder */ }

// ===== 配置 API =====
async function fetchConfig() { /* GET /api/config */ }
async function updateConfig(data) { /* PUT /api/config */ }

// ===== 文件夹操作 API =====
async function openFolder(skillId) { /* POST /api/open-folder */ }
```

### 2.3 应用启动初始化

```javascript
onMounted(async () => {
  try {
    state.loading = true
    
    // 并行加载初始数据
    const [skills, categories, config] = await Promise.all([
      fetchSkills(),
      fetchCategories(),
      fetchConfig()
    ])
    
    state.skills = skills || []
    state.categories = categories || []
    state.skillsRootPath = config?.skillsRootPath || ''
    
    // 从配置恢复语言设置
    if (config?.language) {
      switchLanguage(config.language)
    }
  } catch (e) {
    ElMessage.error('无法连接到服务器，请确认服务已启动')
  } finally {
    state.loading = false
  }
})
```

### 2.4 文件夹选择交互

```javascript
// 方式一：使用 webkitdirectory 选择文件夹
function selectFolder() {
  const input = document.createElement('input')
  input.type = 'file'
  input.webkitdirectory = true
  
  input.onchange = async (e) => {
    const path = e.target.files[0]?.path || e.target.files[0]?.webkitRelativePath
    // 提取根目录路径并提交扫描
    await handleScanFolder(path)
  }
  
  input.click()
}

// 方式二：使用输入框手动输入路径 + 调用扫描 API
async function handleScanFolder(folderPath) {
  try {
    state.loading = true
    const result = await scanFolder(folderPath)
    state.skills = result.skills
    state.importResult = result
    state.dialogImportVisible = true
    ElMessage.success(result.message)
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    state.loading = false
  }
}
```

### 2.5 JSON 导入交互

```javascript
function selectJsonFile() {
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = '.json'
  
  input.onchange = async (e) => {
    const file = e.target.files[0]
    const reader = new FileReader()
    
    reader.onload = async (event) => {
      try {
        const jsonData = JSON.parse(event.target.result)
        state.loading = true
        const result = await importFromJson(jsonData)
        // 重新加载技能列表
        state.skills = await fetchSkills()
        state.importResult = { imported: result.imported, skipped: result.skipped }
        state.dialogImportVisible = true
        ElMessage.success(`导入完成：成功 ${result.imported} 项，跳过 ${result.skipped} 项`)
      } catch (e) {
        ElMessage.error(e.message || 'JSON 格式错误')
      } finally {
        state.loading = false
      }
    }
    
    reader.readAsText(file)
  }
  
  input.click()
}
```

### 2.6 JSON 导出交互

```javascript
async function handleExport() {
  try {
    const data = await exportToJson()
    
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    
    const a = document.createElement('a')
    a.href = url
    a.download = `s-super-cat-export-${new Date().toISOString().slice(0, 10)}.json`
    a.click()
    
    URL.revokeObjectURL(url)
    ElMessage.success(t('operationSuccess'))
  } catch (e) {
    ElMessage.error(e.message)
  }
}
```

### 2.7 刷新同步

```javascript
async function handleRefresh() {
  if (!state.skillsRootPath) {
    ElMessage.warning('请先通过"从文件夹导入"选择技能目录')
    return
  }
  
  try {
    state.loading = true
    const result = await scanFolder(state.skillsRootPath)
    state.skills = result.skills
    state.importResult = result
    state.dialogImportVisible = true
    ElMessage.success(result.message)
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    state.loading = false
  }
}
```

---

## 3. 接口规范

### 3.1 对外暴露的异步函数

| 函数名 | 参数 | 返回 | 说明 |
|--------|------|------|------|
| `apiRequest(method, url, body)` | string, string, any | any | 基础 fetch 封装 |
| `fetchSkills(category?, keyword?)` | string, string | array | 获取技能列表 |
| `updateSkill(id, data)` | string, object | object | 更新技能 |
| `deleteSkill(id)` | string | - | 删除技能 |
| `batchDeleteSkills(ids)` | array | object | 批量删除 |
| `scanFolder(folderPath)` | string | object | 文件夹扫描 |
| `importFromJson(jsonData)` | object | object | JSON 导入 |
| `exportToJson()` | - | object | JSON 导出 |
| `fetchCategories()` | - | array | 获取分类 |
| `addCategory(name)` | string | object | 新建分类 |
| `updateCategory(id, name)` | string, string | object | 更新分类 |
| `deleteCategory(id)` | string | - | 删除分类 |
| `reorderCategories(ids)` | array | - | 排序分类 |
| `fetchConfig()` | - | object | 获取配置 |
| `updateConfig(data)` | object | - | 更新配置 |
| `openFolder(skillId)` | string | object | 打开文件夹 |

---

## 4. 开发约束

### 4.1 错误处理规范
- 所有 API 调用必须 try-catch
- 网络错误提示：`ElMessage.error('无法连接到服务器')`
- 业务错误提示：显示后端返回的 error.message
- loading 状态在 try 之前设为 true，finally 中设为 false

### 4.2 UI 提示规范
- 成功操作使用 `ElMessage.success()`
- 警告使用 `ElMessage.warning()`
- 错误使用 `ElMessage.error()`

### 4.3 文件下载规范
- 使用 Blob + createObjectURL + a.click() 方案
- 不要使用 form 提交或 location.href 方式
- 下载后及时 revokeObjectURL 释放内存

---

## 5. 验收标准

- [ ] **TC-1**: apiRequest 正确处理 JSON 请求/响应
- [ ] **TC-2**: apiRequest 在 code != 200 时抛出错误
- [ ] **TC-3**: 所有 16 个 API 封装函数可正常调用
- [ ] **TC-4**: 应用启动时并行加载初始化数据
- [ ] **TC-5**: 文件夹选择器可正常弹出和提交
- [ ] **TC-6**: JSON 文件选择器可正常读取和提交
- [ ] **TC-7**: JSON 导出可正常下载文件
- [ ] **TC-8**: 刷新同步功能正常
- [ ] **TC-9**: 加载状态正确管理（请求前后 loading 变化）
- [ ] **TC-10**: 错误场景正确显示 ElMessage 提示
