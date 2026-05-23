# Vibe Coding 启动提示 — frontend-dialogs

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | F-6: frontend-dialogs |
| 模块名称 | 对话框组件 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖 `frontend-app-shell` 的 state 对话框控制变量 |
| | 依赖 `frontend-api-layer` 的 API 调用 |
| 开发顺序 | 第 12 个（最后一个前端模块） |
| 源任务文件 | `docs/tasks/frontend-dialogs.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 编辑技能对话框：修改名称、描述、分类、备注
2. 新建分类对话框：输入分类名称
3. 编辑分类对话框：修改分类名称
4. 删除确认对话框：确认删除技能或分类
5. 批量删除确认对话框：确认批量删除技能
6. 导入结果对话框：显示扫描/导入结果统计

### 1.2 关键能力
- 表单验证（名称必填、长度限制）
- 编辑对话框预填当前数据
- 删除操作前二次确认
- 导入结果可视化（新增绿色、更新橙色、移除红色）

---

## 2. 详细设计指标

### 2.1 编辑技能对话框

```html
<el-dialog v-model="dialogEditVisible" :title="t('editSkill')" width="500px">
  <el-form :model="editForm" label-width="80px">
    <el-form-item :label="t('skillName')" required>
      <el-input v-model="editForm.name" />
    </el-form-item>
    <el-form-item :label="t('description')">
      <el-input v-model="editForm.description" type="textarea" :rows="3" />
    </el-form-item>
    <el-form-item :label="t('colCategory')">
      <el-select v-model="editForm.category" style="width: 100%">
        <el-option
          v-for="cat in categoryOptions"
          :key="cat"
          :label="cat"
          :value="cat"
        />
      </el-select>
    </el-form-item>
    <el-form-item :label="t('comment')">
      <el-input v-model="editForm.comment" type="textarea" :rows="2" />
    </el-form-item>
  </el-form>
  <template #footer>
    <el-button @click="dialogEditVisible = false">{{ t('cancel') }}</el-button>
    <el-button type="primary" @click="submitEdit">{{ t('save') }}</el-button>
  </template>
</el-dialog>
```

**打开编辑对话框**：
```javascript
function openEditDialog(skill) {
  state.editForm = {
    id: skill.id,
    name: skill.name || '',
    description: skill.description || '',
    category: skill.category || '',
    comment: skill.comment || ''
  }
  state.dialogEditVisible = true
}
```

**提交编辑**：
```javascript
async function submitEdit() {
  if (!state.editForm.name.trim()) {
    ElMessage.warning('技能名称不能为空')
    return
  }
  
  try {
    await updateSkill(state.editForm.id, {
      name: state.editForm.name,
      description: state.editForm.description,
      category: state.editForm.category,
      comment: state.editForm.comment
    })
    state.dialogEditVisible = false
    
    // 刷新技能列表
    state.skills = await fetchSkills()
    ElMessage.success(t('operationSuccess'))
  } catch (e) {
    ElMessage.error(e.message)
  }
}
```

**分类选项（排除"全部"和"未分类"）**：
```javascript
const categoryOptions = computed(() => {
  return state.categories
    .filter(c => c.id !== 'cat-all' && c.id !== 'cat-other')
    .map(c => c.name)
})
```

### 2.2 新建分类对话框

```html
<el-dialog v-model="dialogCategoryVisible" :title="t('newCategory')" width="400px">
  <el-form :model="categoryForm" label-width="80px">
    <el-form-item :label="t('categoryName')" required>
      <el-input v-model="categoryForm.name" maxlength="20" show-word-limit />
    </el-form-item>
  </el-form>
  <template #footer>
    <el-button @click="dialogCategoryVisible = false">{{ t('cancel') }}</el-button>
    <el-button type="primary" @click="submitAddCategory">{{ t('confirm') }}</el-button>
  </template>
</el-dialog>
```

```javascript
async function submitAddCategory() {
  if (!state.categoryForm.name.trim()) {
    ElMessage.warning('分类名称不能为空')
    return
  }
  
  try {
    await addCategory(state.categoryForm.name.trim())
    state.dialogCategoryVisible = false
    state.categories = await fetchCategories()
    ElMessage.success(t('operationSuccess'))
  } catch (e) {
    ElMessage.error(e.message)
  }
}
```

### 2.3 编辑分类对话框

```html
<el-dialog v-model="dialogEditCatVisible" :title="t('editCategory')" width="400px">
  <el-form :model="categoryForm" label-width="80px">
    <el-form-item :label="t('categoryName')" required>
      <el-input v-model="categoryForm.name" maxlength="20" show-word-limit />
    </el-form-item>
  </el-form>
  <template #footer>
    <el-button @click="dialogEditCatVisible = false">{{ t('cancel') }}</el-button>
    <el-button type="primary" @click="submitEditCategory">{{ t('save') }}</el-button>
  </template>
</el-dialog>
```

```javascript
async function submitEditCategory() {
  if (!state.categoryForm.name.trim()) {
    ElMessage.warning('分类名称不能为空')
    return
  }
  
  try {
    await updateCategory(state.categoryForm.id, state.categoryForm.name.trim())
    state.dialogEditCatVisible = false
    state.categories = await fetchCategories()
    // 技能列表中的分类名称也需要刷新
    state.skills = await fetchSkills()
    ElMessage.success(t('operationSuccess'))
  } catch (e) {
    ElMessage.error(e.message)
  }
}
```

### 2.4 删除确认对话框

```html
<el-dialog v-model="dialogDeleteVisible" :title="t('confirmDelete')" width="400px">
  <p>{{ deleteMessage }}</p>
  <template #footer>
    <el-button @click="dialogDeleteVisible = false">{{ t('cancel') }}</el-button>
    <el-button type="danger" @click="confirmDelete">{{ t('confirm') }}</el-button>
  </template>
</el-dialog>
```

```javascript
function openDeleteDialog(skill) {
  state.deleteTarget = { type: 'skill', id: skill.id }
  state.dialogDeleteVisible = true
}

function openDeleteCategoryDialog(cat) {
  state.deleteTarget = { type: 'category', id: cat.id, name: cat.name }
  state.dialogDeleteVisible = true
}

const deleteMessage = computed(() => {
  if (state.deleteTarget?.type === 'category') {
    return t('deleteCategoryMsg')
  }
  return t('confirmDeleteMsg')
})

async function confirmDelete() {
  try {
    if (state.deleteTarget.type === 'skill') {
      await deleteSkill(state.deleteTarget.id)
      state.skills = state.skills.filter(s => s.id !== state.deleteTarget.id)
    } else {
      await deleteCategory(state.deleteTarget.id)
      state.categories = await fetchCategories()
      state.skills = await fetchSkills()
    }
    state.dialogDeleteVisible = false
    ElMessage.success(t('operationSuccess'))
  } catch (e) {
    ElMessage.error(e.message)
  }
}
```

### 2.5 批量删除确认对话框

```html
<el-dialog v-model="dialogDeleteBatchVisible" :title="t('confirmDelete')" width="400px">
  <p>{{ t('confirmDeleteBatch', { count: deleteBatchCount }) }}</p>
  <template #footer>
    <el-button @click="dialogDeleteBatchVisible = false">{{ t('cancel') }}</el-button>
    <el-button type="danger" @click="confirmBatchDelete">{{ t('confirm') }}</el-button>
  </template>
</el-dialog>
```

```javascript
async function confirmBatchDelete() {
  try {
    await batchDeleteSkills(state.selectedSkills)
    state.dialogDeleteBatchVisible = false
    state.selectedSkills = []
    state.skills = await fetchSkills()
    ElMessage.success(t('operationSuccess'))
  } catch (e) {
    ElMessage.error(e.message)
  }
}
```

### 2.6 导入结果对话框

```html
<el-dialog v-model="dialogImportVisible" :title="t('scanResult')" width="450px">
  <div class="import-result" v-if="importResult">
    <div class="result-item">
      <span class="result-label">总计</span>
      <span class="result-value">{{ importResult.total || 0 }} 项</span>
    </div>
    <div class="result-item" v-if="importResult.added !== undefined">
      <span class="result-label">{{ t('added') }}</span>
      <span class="result-value" style="color: #67C23A;">+{{ importResult.added }} 项</span>
    </div>
    <div class="result-item" v-if="importResult.updated !== undefined">
      <span class="result-label">{{ t('updated') }}</span>
      <span class="result-value" style="color: #E6A23C;">{{ importResult.updated }} 项</span>
    </div>
    <div class="result-item" v-if="importResult.imported !== undefined">
      <span class="result-label">{{ t('imported') }}</span>
      <span class="result-value" style="color: #67C23A;">+{{ importResult.imported }} 项</span>
    </div>
    <div class="result-item" v-if="importResult.skipped !== undefined">
      <span class="result-label">{{ t('skipped') }}</span>
      <span class="result-value" style="color: #909399;">{{ importResult.skipped }} 项</span>
    </div>
    <div class="result-item" v-if="importResult.removed !== undefined">
      <span class="result-label">{{ t('removed') }}</span>
      <span class="result-value" style="color: #F56C6C;">{{ importResult.removed }} 项</span>
    </div>
  </div>
  <template #footer>
    <el-button type="primary" @click="dialogImportVisible = false">{{ t('confirm') }}</el-button>
  </template>
</el-dialog>
```

**导入结果 CSS**：
```css
.import-result { padding: 10px 0; }
.result-item {
  display: flex; justify-content: space-between;
  padding: 8px 0; font-size: 14px;
  border-bottom: 1px solid #f0f0f0;
}
.result-item:last-child { border-bottom: none; }
.result-label { color: #606266; }
.result-value { font-weight: 600; }
```

---

## 3. 接口规范

### 3.1 对话框控制变量

| 变量名 | 类型 | 对话框用途 |
|--------|------|-----------|
| `state.dialogEditVisible` | boolean | 编辑技能 |
| `state.dialogCategoryVisible` | boolean | 新建分类 |
| `state.dialogEditCatVisible` | boolean | 编辑分类 |
| `state.dialogDeleteVisible` | boolean | 删除确认 |
| `state.dialogDeleteBatchVisible` | boolean | 批量删除确认 |
| `state.dialogImportVisible` | boolean | 导入结果 |

### 3.2 表单数据

| 变量名 | 用途 |
|--------|------|
| `state.editForm` | 编辑技能的四个字段 |
| `state.categoryForm` | 分类的 id 和 name |
| `state.deleteTarget` | 删除目标对象 { type, id, name? } |
| `state.deleteBatchCount` | 批量删除数量 |

---

## 4. 开发约束

### 4.1 表单验证
- 技能名称和分类名称必填验证（前端校验，非空）
- 分类名称最大 20 个字符
- 验证失败时使用 ElMessage.warning 提示

### 4.2 交互约束
- 删除操作必须先弹确认框，确认后才执行
- 编辑对话框打开时预填当前数据
- 对话框关闭时不做操作（不保存未提交的更改）

### 4.3 分类选项约束
- 编辑技能时，分类下拉选项中不包含"全部"和"未分类"
- 只显示用户可选的分类

### 4.4 对话框宽度
- 编辑技能：500px
- 新建/编辑分类：400px
- 删除确认：400px
- 导入结果：450px

---

## 5. 验收标准

- [ ] **TC-1**: 编辑对话框打开时预填技能当前数据
- [ ] **TC-2**: 编辑对话框分类下拉选项正确（不包含"全部"和"未分类"）
- [ ] **TC-3**: 保存编辑后技能列表正确更新
- [ ] **TC-4**: 空名称提交时提示警告
- [ ] **TC-5**: 新建分类对话框提交后分类列表更新
- [ ] **TC-6**: 编辑分类对话框提交后名称更新
- [ ] **TC-7**: 删除确认对话框内容根据场景变化
- [ ] **TC-8**: 确认删除后数据正确移除
- [ ] **TC-9**: 批量删除确认后选中的技能被删除
- [ ] **TC-10**: 批量删除后复选框清空
- [ ] **TC-11**: 导入结果对话框正确显示各项统计
- [ ] **TC-12**: 所有对话框正常打开和关闭
