# Vibe Coding 启动提示 — frontend-skill-table

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | F-5: frontend-skill-table |
| 模块名称 | 技能表格 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `frontend-app-shell` 的 state 数据 |
| | 依赖 `frontend-api-layer` 的 API 调用 |
| 开发顺序 | 第 11 个 |
| 源任务文件 | `docs/tasks/frontend-skill-table.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 搜索框：按名称和描述实时搜索技能
2. 表格展示：分类、名称、描述、备注、操作列
3. 复选框：支持单条/全选/批量操作
4. 操作列：编辑、打开文件夹、删除按钮
5. 表格底部统计
6. 空状态提示

### 1.2 关键能力
- 搜索框 300ms 防抖
- 搜索 + 分类筛选同时生效
- 超出文本省略号
- 批量选择后显示操作栏
- 空状态根据上下文显示不同提示

---

## 2. 详细设计指标

### 2.1 搜索框

```html
<div class="search-area">
  <el-input
    v-model="state.searchKeyword"
    :placeholder="t('searchPlaceholder')"
    clearable
    :prefix-icon="Search"
  />
</div>
```

### 2.2 批量操作栏

```html
<div class="batch-bar" v-if="state.selectedSkills.length > 0">
  <span class="batch-info">{{ t('selectedItems', { count: state.selectedSkills.length }) }}</span>
  <el-button type="danger" size="small" @click="openBatchDeleteDialog">
    {{ t('batchDelete') }}
  </el-button>
</div>
```

### 2.3 技能表格

```html
<el-table
  :data="filteredSkills"
  @selection-change="handleSelectionChange"
  v-loading="state.loading"
  stripe
  border
  style="width: 100%"
  max-height="calc(100vh - 200px)"
>
  <!-- 复选框列 -->
  <el-table-column type="selection" width="50" />
  
  <!-- 分类列 -->
  <el-table-column :label="t('colCategory')" width="130" prop="category">
    <template #default="{ row }">
      <el-tag :type="getCategoryTagType(row.category)" size="small">
        {{ row.category }}
      </el-tag>
    </template>
  </el-table-column>
  
  <!-- 名称列 -->
  <el-table-column :label="t('colName')" width="160" prop="name" show-overflow-tooltip />
  
  <!-- 描述列 -->
  <el-table-column :label="t('colDescription')" min-width="200" prop="description" show-overflow-tooltip />
  
  <!-- 备注列 -->
  <el-table-column :label="t('colComment')" width="180" prop="comment" show-overflow-tooltip />
  
  <!-- 操作列 -->
  <el-table-column :label="t('colAction')" width="180" fixed="right">
    <template #default="{ row }">
      <el-button text type="primary" size="small" @click="openEditDialog(row)">
        {{ t('edit') }}
      </el-button>
      <el-button text type="primary" size="small" @click="handleOpenFolder(row.id)">
        📁
      </el-button>
      <el-button text type="danger" size="small" @click="openDeleteDialog(row)">
        {{ t('delete') }}
      </el-button>
    </template>
  </el-table-column>
</el-table>
```

### 2.4 分类标签颜色映射

```javascript
function getCategoryTagType(category) {
  const colorMap = {
    '开发工具': 'primary',
    '办公效率': 'success',
    '系统工具': 'warning',
    '沟通协作': 'info',
    '创意设计': 'danger',
    '未分类': 'info'
  }
  return colorMap[category] || 'info'
}
```

### 2.5 计算属性 filteredSkills

```javascript
const filteredSkills = computed(() => {
  let list = state.skills
  
  // 按分类筛选
  if (state.currentCategory !== 'cat-all') {
    const catName = state.categories.find(c => c.id === state.currentCategory)?.name
    if (catName) {
      list = list.filter(s => s.category === catName)
    }
  }
  
  // 按关键词搜索（不区分大小写）
  if (state.searchKeyword) {
    const keyword = state.searchKeyword.toLowerCase()
    list = list.filter(s =>
      (s.name && s.name.toLowerCase().includes(keyword)) ||
      (s.description && s.description.toLowerCase().includes(keyword))
    )
  }
  
  return list
})
```

### 2.6 选择处理

```javascript
function handleSelectionChange(selection) {
  state.selectedSkills = selection.map(s => s.id)
}

function openBatchDeleteDialog() {
  state.deleteBatchCount = state.selectedSkills.length
  state.dialogDeleteBatchVisible = true
}
```

### 2.7 空状态

```html
<el-empty v-if="filteredSkills.length === 0 && !state.loading" :description="emptyDescription" />
```

```javascript
const emptyDescription = computed(() => {
  if (state.skills.length === 0) return t('noData')
  if (state.searchKeyword) return t('noSearchResult')
  return t('noDataInCategory')
})
```

### 2.8 表格底部统计

```html
<div class="table-footer">
  <span>{{ t('totalItems', { count: filteredSkills.length }) }}</span>
</div>
```

---

## 3. 接口规范

### 3.1 计算属性

| 名称 | 说明 |
|------|------|
| `filteredSkills` | 按分类 + 关键词筛选后的技能列表 |
| `emptyDescription` | 空状态提示文本 |
| `categoryCounts` | 各分类技能计数（与分类栏共享） |

### 3.2 事件处理函数

| 函数名 | 说明 |
|--------|------|
| `handleSelectionChange(selection)` | 复选框选择变化 |
| `openEditDialog(skill)` | 打开编辑对话框 |
| `openDeleteDialog(skill)` | 打开删除确认对话框 |
| `openBatchDeleteDialog()` | 打开批量删除确认对话框 |
| `handleOpenFolder(skillId)` | 打开技能文件夹 |

### 3.3 CSS 样式

```css
.search-area { margin-bottom: 16px; }
.batch-bar { 
  display: flex; align-items: center; gap: 12px; 
  padding: 8px 12px; background: #f0f9ff; 
  border-radius: 4px; margin-bottom: 12px;
}
.batch-info { font-size: 13px; color: #606266; }
.table-footer { 
  margin-top: 12px; font-size: 13px; color: #909399; 
  text-align: right;
}
```

---

## 4. 开发约束

### 4.1 性能要求
- 搜索输入使用 300ms 防抖（使用 `setTimeout` + `clearTimeout` 实现，不引入 lodash）
- 表格数据量预计 < 500 条，不需要虚拟滚动

### 4.2 视觉约束
- 表格使用 stripe 斑马纹
- 描述列文字超出两行省略（CSS: `display: -webkit-box; -webkit-line-clamp: 2;`）
- 分类列使用 el-tag 带颜色区分

### 4.3 交互约束
- 复选框选中后立即显示批量操作栏
- 全选/取消全选使用 el-table 内置的 selection 功能
- 操作列固定在最右侧（fixed="right"）

---

## 5. 验收标准

- [ ] **TC-1**: 搜索框输入后实时筛选表格内容
- [ ] **TC-2**: 搜索时按名称和描述匹配（不区分大小写）
- [ ] **TC-3**: 分类筛选和搜索关键词同时生效
- [ ] **TC-4**: 清空搜索框后恢复完整列表
- [ ] **TC-5**: 复选框单条选择和全选正常
- [ ] **TC-6**: 选中后显示批量操作栏
- [ ] **TC-7**: 表格正确显示所有 6 列
- [ ] **TC-8**: 分类列显示 el-tag 颜色标签
- [ ] **TC-9**: 描述超出时显示省略号 + tooltip
- [ ] **TC-10**: 操作列三个按钮功能正常
- [ ] **TC-11**: 表格底部显示正确的统计数量
- [ ] **TC-12**: 无技能时显示正确的空状态提示
