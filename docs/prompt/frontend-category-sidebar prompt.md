# Vibe Coding 启动提示 — frontend-category-sidebar

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | F-4: frontend-category-sidebar |
| 模块名称 | 左侧分类栏 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `frontend-app-shell` 的 state 和布局 |
| | 依赖 `frontend-api-layer` 的 API 调用 |
| 开发顺序 | 第 10 个 |
| 源任务文件 | `docs/tasks/frontend-category-sidebar.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 展示所有分类列表（"全部"置顶 + 用户分类）
2. 显示每个分类下的技能数量
3. 点击分类切换筛选技能列表
4. 支持鼠标拖拽排序分类
5. 悬停显示编辑/删除操作
6. 底部"添加分类"按钮

### 1.2 关键能力
- "全部"项固定置顶，不可拖拽
- 选中分类高亮显示
- 拖拽排序有视觉反馈
- 内置分类不可删除

---

## 2. 详细设计指标

### 2.1 分类栏模板

```html
<el-aside>
  <!-- "全部"置顶项 -->
  <div 
    class="category-item category-all"
    :class="{ active: currentCategory === 'cat-all' }"
    @click="switchCategory('cat-all')"
  >
    <span class="cat-name">📁 {{ t('categoryAll') }}</span>
    <el-tag size="small" type="info">{{ categoryCounts['cat-all'] || 0 }}</el-tag>
  </div>
  
  <!-- 可拖拽分类列表 -->
  <div ref="categoryListRef" class="category-list">
    <div
      v-for="cat in filterSortableCategories"
      :key="cat.id"
      class="category-item"
      :class="{ active: currentCategory === cat.id }"
      @click="switchCategory(cat.id)"
    >
      <span class="cat-name">{{ cat.name }}</span>
      <span class="cat-count">{{ categoryCounts[cat.id] || 0 }}</span>
      
      <!-- 悬停操作按钮 -->
      <span class="cat-actions" v-if="!cat.builtin">
        <el-icon @click.stop="openEditCategoryDialog(cat)"><Edit /></el-icon>
        <el-icon @click.stop="openDeleteCategoryDialog(cat)"><Delete /></el-icon>
      </span>
    </div>
  </div>
  
  <!-- 添加分类按钮 -->
  <div class="add-category-btn">
    <el-button type="primary" text @click="openAddCategoryDialog">
      {{ t('addCategory') }}
    </el-button>
  </div>
</el-aside>
```

### 2.2 CSS 样式

```css
.el-aside {
  width: 220px !important;
  background: #f5f7fa;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

.category-item {
  display: flex;
  align-items: center;
  padding: 10px 16px;
  cursor: pointer;
  transition: background 0.2s;
  border-left: 3px solid transparent;
}

.category-item:hover { background: #e8edf2; }
.category-item.active {
  background: #ecf5ff;
  border-left-color: #409EFF;
  font-weight: 600;
}

.category-all { border-bottom: 1px solid #e4e7ed; }

.cat-name { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cat-count { 
  font-size: 12px; color: #909399; 
  background: #e4e7ed; border-radius: 10px; 
  padding: 0 8px; line-height: 20px;
}

.cat-actions { display: none; gap: 4px; }
.category-item:hover .cat-actions { display: flex; }
.cat-actions .el-icon { cursor: pointer; color: #909399; font-size: 14px; }
.cat-actions .el-icon:hover { color: #409EFF; }

.add-category-btn { padding: 12px 16px; margin-top: auto; }
```

### 2.3 计算属性

```javascript
// 各分类的技能计数
const categoryCounts = computed(() => {
  const counts = {}
  state.categories.forEach(c => { counts[c.id] = 0 })
  state.skills.forEach(s => {
    const cat = state.categories.find(c => c.name === s.category)
    if (cat) counts[cat.id] = (counts[cat.id] || 0) + 1
  })
  counts['cat-all'] = state.skills.length
  return counts
})

// 过滤掉 cat-all（"全部"单独展示），只返回可排序的分类
const filterSortableCategories = computed(() => {
  return state.categories.filter(c => c.id !== 'cat-all')
})
```

### 2.4 分类切换

```javascript
function switchCategory(categoryId) {
  state.currentCategory = categoryId
}
```

### 2.5 拖拽排序（SortableJS）

```javascript
onMounted(() => {
  nextTick(() => {
    const el = categoryListRef.value
    if (!el) return
    
    Sortable.create(el, {
      animation: 200,
      handle: '.category-item',  // 整个分类项都可拖拽
      onEnd: async (evt) => {
        // 获取拖拽后的新顺序
        const items = el.querySelectorAll('.category-item')
        const newOrder = Array.from(items).map(item => item.dataset.id)
        
        try {
          await reorderCategories(newOrder)
          // 不需要刷新列表，本地排序已变
        } catch (e) {
          ElMessage.error('排序保存失败')
          // 重新加载分类列表恢复原排序
          state.categories = await fetchCategories()
        }
      }
    })
  })
})
```

### 2.6 分类操作对话框触发

```javascript
function openAddCategoryDialog() {
  state.categoryForm = { id: '', name: '' }
  state.dialogCategoryVisible = true
}

function openEditCategoryDialog(cat) {
  state.categoryForm = { id: cat.id, name: cat.name }
  state.dialogEditCatVisible = true
}

function openDeleteCategoryDialog(cat) {
  state.deleteTarget = { type: 'category', id: cat.id, name: cat.name }
  state.dialogDeleteVisible = true
}
```

---

## 3. 接口规范

### 3.1 本模块调用的 API

| 函数 | 调用时机 |
|------|----------|
| `fetchCategories()` | 应用初始化、新建/编辑/删除分类后 |
| `addCategory(name)` | 用户确认新建分类 |
| `updateCategory(id, name)` | 用户确认编辑分类 |
| `deleteCategory(id)` | 用户确认删除分类 |
| `reorderCategories(ids)` | 拖拽排序完成 |

### 3.2 暴露给其他模块的接口

| 变量 | 类型 | 说明 |
|------|------|------|
| `state.currentCategory` | string | 当前选中的分类 ID |
| `categoryCounts` | computed | 各分类技能数量 |

---

## 4. 开发约束

### 4.1 交互约束
- "全部"分类不可拖拽、不可编辑、不可删除
- 内置分类（builtin=true）不显示编辑/删除按钮
- 拖拽时"全部"项不参与

### 4.2 视觉约束
- 选中态：蓝色左边框 3px + 浅蓝背景
- 悬停态：浅灰背景
- 技能计数：小号圆角标签

### 4.3 SortableJS 使用
- 拖拽动画 200ms
- 排除 cat-all 的 DOM 元素
- 拖拽结束后调用 API 保存新排序

---

## 5. 验收标准

- [ ] **TC-1**: "全部"项置顶显示，显示技能总数
- [ ] **TC-2**: 所有分类正确显示名称和技能数量
- [ ] **TC-3**: 点击分类项切换选中状态并筛选表格
- [ ] **TC-4**: "全部"项不可拖拽
- [ ] **TC-5**: 非内置分类可拖拽排序
- [ ] **TC-6**: 拖拽结束后排序正确保存
- [ ] **TC-7**: 拖拽失败时恢复原排序
- [ ] **TC-8**: 悬停非内置分类显示编辑/删除按钮
- [ ] **TC-9**: 内置分类不显示编辑/删除按钮
- [ ] **TC-10**: "添加分类"按钮弹出新建分类对话框
- [ ] **TC-11**: 分类选中态高亮正确
