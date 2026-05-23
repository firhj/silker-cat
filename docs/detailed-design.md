# S-Super Cat 技能管理系统 — 详细设计文档

**版本**: v1.0
**日期**: 2026-05-23
**系统名称**: S-Super Cat

---

## 1. 引言

### 1.1 编写目的
本文档为 S-Super Cat 技能管理系统的详细设计说明，在概要设计的基础上进一步细化每个模块的实现细节，为后续的编码实现提供直接依据。

### 1.2 适用范围
适用于 S-Super Cat 系统的后端（server.py）和前端（index.html）的编码实现。

---

## 2. 前端详细设计 (index.html)

### 2.1 技术选型明细

| 技术 | 使用方式 | 版本 |
|------|----------|------|
| Vue 3 | CDN: `https://unpkg.com/vue@3/dist/vue.global.prod.js` | 3.x |
| Element Plus | CDN: `https://unpkg.com/element-plus` | 2.x |
| SortableJS | CDN: `https://cdn.jsdelivr.net/npm/sortablejs@1.15.0/Sortable.min.js` | 1.15 |
| Element Plus CSS | CDN: `https://unpkg.com/element-plus/dist/index.css` | 2.x |
| Element Plus Icons | CDN: `https://unpkg.com/@element-plus/icons-vue` | 2.x |
| 中文语言包 | `element-plus/dist/locale/zh-cn.min.mjs` | 2.x |

### 2.2 Vue 组件结构树

```
<div id="app">
  └── <el-container>
        ├── <el-header>                          ← 顶部操作栏
        │     ├── <div class="logo-area">         ← Logo + 标题
        │     ├── <div class="action-area">       ← 导入/导出/刷新按钮组
        │     └── <div class="lang-area">         ← 语言切换
        │
        ├── <el-container>
        │     ├── <el-aside>                      ← 左侧分类栏
        │     │     ├── <div class="category-all"> ← "全部"置顶项
        │     │     ├── <draggable-list>           ← 可拖拽分类列表
        │     │     │     └── <category-item> * N  ← 每个分类项
        │     │     └── <el-button>                ← "+ 添加分类"按钮
        │     │
        │     └── <el-main>                        ← 主内容区
        │           ├── <el-input>                 ← 搜索框
        │           ├── <el-table>                 ← 技能表格
        │           │     ├── <el-table-column>    ← 复选框列
        │           │     ├── <el-table-column>    ← 分类列
        │           │     ├── <el-table-column>    ← 名称列
        │           │     ├── <el-table-column>    ← 描述列
        │           │     ├── <el-table-column>    ← 备注列
        │           │     └── <el-table-column>    ← 操作列
        │           └── <div class="table-footer"> ← 表格底部统计
        │
        └── <!-- 对话框（隐藏层） -->
              ├── <el-dialog> 编辑技能对话框
              ├── <el-dialog> 新建分类对话框
              ├── <el-dialog> 编辑分类对话框
              ├── <el-dialog> 删除确认对话框
              └── <el-dialog> 导入结果对话框
</el-container>
```

### 2.3 Vue 数据模型 (data / reactive)

```javascript
// 系统状态
const state = Vue.reactive({
  skills: [],                    // 所有技能列表
  filteredSkills: [],            // 筛选后的技能列表（搜索+分类过滤）
  categories: [],                // 分类列表（含"全部"）
  currentCategory: 'cat-all',    // 当前选中的分类 ID
  searchKeyword: '',             // 搜索关键词
  selectedSkills: [],            // 复选框选中的技能 ID 列表
  language: 'zh-CN',             // 当前语言
  loading: false,                // 加载状态
  skillsRootPath: '',            // 技能根目录路径
  importResult: null,            // 导入结果（用于弹窗显示）
  
  // 对话框控制
  dialogEditVisible: false,      // 编辑对话框显示
  dialogCategoryVisible: false,  // 新建分类对话框显示
  dialogEditCatVisible: false,   // 编辑分类对话框显示
  dialogDeleteVisible: false,    // 删除确认对话框显示
  dialogImportVisible: false,    // 导入结果对话框显示
  dialogDeleteBatchVisible: false, // 批量删除确认对话框
  dialogAction: '',              // 批量操作类型
  
  // 编辑表单数据
  editForm: {
    id: '',
    name: '',
    description: '',
    category: '',
    comment: ''
  },
  
  // 分类表单数据
  categoryForm: {
    id: '',
    name: ''
  }
})
```

### 2.4 计算属性 (computed)

```javascript
computed: {
  // 根据 currentCategory 和 searchKeyword 过滤技能列表
  filteredSkills() {
    let list = this.skills
    // 按分类筛选
    if (this.currentCategory !== 'cat-all') {
      const catName = this.categories.find(c => c.id === this.currentCategory)?.name
      list = list.filter(s => s.category === catName)
    }
    // 按关键词搜索
    if (this.searchKeyword) {
      const keyword = this.searchKeyword.toLowerCase()
      list = list.filter(s =>
        s.name.toLowerCase().includes(keyword) ||
        s.description.toLowerCase().includes(keyword)
      )
    }
    return list
  },
  
  // 各分类的技能计数
  categoryCounts() {
    const counts = {}
    this.categories.forEach(c => { counts[c.id] = 0 })
    this.skills.forEach(s => {
      const cat = this.categories.find(c => c.name === s.category)
      if (cat) counts[cat.id] = (counts[cat.id] || 0) + 1
    })
    counts['cat-all'] = this.skills.length
    return counts
  }
}
```

### 2.5 核心方法与 API 调用

```javascript
methods: {
  // ======== API 调用 ========
  
  // 初始化加载数据
  async loadData() {
    // GET /api/skills, GET /api/categories, GET /api/config
    // 同时请求三个接口，初始化页面数据
  },
  
  // 文件夹扫描导入
  async scanFolder() {
    // 1. 前端不能直接选文件夹，改为输入框输入路径 + 浏览按钮
    //    或使用 <input type="file" webkitdirectory> 获取路径后发送
    // 2. POST /api/scan { folderPath }
    // 3. 显示导入结果对话框
  },
  
  // JSON 导入
  async importJson() {
    // 1. <input type="file" accept=".json"> 选择文件
    // 2. 读取文件内容为文本
    // 3. POST /api/import { jsonContent }
    // 4. 显示导入结果对话框
  },
  
  // 导出 JSON
  async exportJson() {
    // 1. GET /api/export
    // 2. 将响应数据转为 Blob
    // 3. 创建 <a> 标签触发下载
  },
  
  // 刷新同步
  async refreshSkills() {
    // 1. POST /api/scan { folderPath: skillsRootPath }
    // 2. 更新 skills 列表
    // 3. 显示导入结果对话框
  },
  
  // ======== 技能操作 ========
  
  // 打开编辑对话框
  openEditDialog(skill) { /* 填充 editForm，显示对话框 */ },
  
  // 提交编辑
  async submitEdit() {
    // PUT /api/skills/{id} { name, description, category, comment }
    // 成功后关闭对话框，刷新列表
  },
  
  // 删除单个技能
  async deleteSkill(id) { /* DELETE /api/skills/{id} */ },
  
  // 批量删除
  async batchDelete() { /* POST /api/skills/batch-delete { ids } */ },
  
  // 打开文件夹
  async openFolder(skillId) { /* POST /api/open-folder { skillId } */ },
  
  // ======== 分类操作 ========
  
  // 切换分类（点击分类项）
  switchCategory(categoryId) { /* 更新 currentCategory */ },
  
  // 新建分类
  async addCategory() { /* POST /api/categories { name } */ },
  
  // 编辑分类
  async editCategory() { /* PUT /api/categories/{id} { name } */ },
  
  // 删除分类
  async deleteCategory(id) { /* DELETE /api/categories/{id} */ },
  
  // 拖拽排序完成
  async onCategoryDragEnd(evt) {
    // 1. 获取拖拽后的新排序
    // 2. PUT /api/categories/reorder { categoryIds }
  },
  
  // ======== 语言切换 ========
  
  switchLanguage(lang) {
    // 1. 更新 state.language
    // 2. localStorage 保存
    // 3. Vue 响应式自动更新界面
  },
  
  // ======== i18n 辅助方法 ========
  
  t(key) { /* 返回当前语言下 key 对应的文本 */ }
}
```

### 2.6 国际化翻译表 (i18n)

| Key | zh-CN | en |
|-----|-------|----|
| appTitle | S-Super Cat 技能管理器 | S-Super Cat Skill Manager |
| importTitle | 导入 | Import |
| importFolder | 从文件夹导入 | Import from Folder |
| importJson | 从 JSON 导入 | Import from JSON |
| export | 导出 | Export |
| refresh | 更新 | Refresh |
| searchPlaceholder | 搜索技能名称或描述... | Search skill name or description... |
| categoryAll | 全部 | All |
| addCategory | + 添加分类 | + Add Category |
| editCategory | 编辑分类 | Edit Category |
| deleteCategory | 删除分类 | Delete Category |
| newCategory | 新建分类 | New Category |
| categoryName | 分类名称 | Category Name |
| colCategory | 分类 | Category |
| colName | 名称 | Name |
| colDescription | 描述 | Description |
| colComment | 备注 | Comment |
| colAction | 操作 | Action |
| edit | 编辑 | Edit |
| delete | 删除 | Delete |
| openFolder | 打开文件夹 | Open Folder |
| editSkill | 编辑技能 | Edit Skill |
| confirmDelete | 确认删除 | Confirm Delete |
| confirmDeleteMsg | 确定要删除该技能吗？ | Are you sure you want to delete this skill? |
| confirmDeleteBatch | 确定要删除选中的 {count} 项技能吗？ | Are you sure to delete {count} skills? |
| deleteCategoryMsg | 删除分类后，该分类下的技能将移至"未分类" | Skills will be moved to "Uncategorized" |
| save | 保存 | Save |
| cancel | 取消 | Cancel |
| scanResult | 扫描结果 | Scan Result |
| scanComplete | 扫描完成 | Scan Complete |
| added | 新增 | Added |
| updated | 更新 | Updated |
| removed | 移除 | Removed |
| importResult | 导入结果 | Import Result |
| imported | 导入成功 | Imported |
| skipped | 跳过（重复） | Skipped (duplicate) |
| totalItems | 共 {count} 项 | Total {count} items |
| selectFolder | 选择文件夹 | Select Folder |
| folderPath | 文件夹路径 | Folder Path |
| browse | 浏览... | Browse... |
| noSkillsFound | 未找到技能文件 | No skill files found |
| operationSuccess | 操作成功 | Operation successful |
| confirm | 确认 | Confirm |
| skillName | 技能名称 | Skill Name |
| description | 描述 | Description |
| comment | 备注 | Comment |
| batchDelete | 批量删除 | Batch Delete |
| openFolderSuccess | 已打开文件夹 | Folder opened |
| openFolderFailed | 打开文件夹失败 | Failed to open folder |

### 2.7 界面尺寸与样式规范

| 区域 | 尺寸 | 说明 |
|------|------|------|
| 顶部栏高度 | 60px | 固定高度 |
| 左侧栏宽度 | 220px | 固定宽度 |
| 操作按钮宽度 | 100px 每组 | 导入按钮含下拉菜单 |
| 语言切换区域 | 120px | 右侧独立区域 |
| 表格行高 | 自适应 | 最小 40px |
| 对话框宽度 | 500px | 编辑/分类对话框 |
| 搜索框宽度 | 100% | 自适应 |
| 分类标签圆角 | 4px | 带颜色标记 |
| 主要色 | #409EFF | Element Plus 默认蓝 |
| 成功色 | #67C23A | 新增/导入成功 |
| 警告色 | #E6A23C | 更新/提示 |
| 危险色 | #F56C6C | 删除操作 |

---

## 3. 后端详细设计 (server.py)

### 3.1 Flask 应用架构

```python
# Flask 应用结构
app = Flask(__name__)
CORS(app)  # 允许跨域

# ===== 全局状态（内存中的数据结构） =====
app_state = {
    'skills': [],        # 技能列表
    'categories': [],    # 分类列表
    'config': {},        # 系统配置
    'data_path': ''      # data.json 路径
}

# ===== API 路由 =====
@app.route('/api/skills', methods=['GET'])          # 获取技能列表
@app.route('/api/skills/<skill_id>', methods=['GET'])  # 获取单个技能
@app.route('/api/skills/<skill_id>', methods=['PUT'])  # 更新技能
@app.route('/api/skills/<skill_id>', methods=['DELETE']) # 删除技能
@app.route('/api/skills/batch-delete', methods=['POST']) # 批量删除
@app.route('/api/scan', methods=['POST'])           # 文件夹扫描
@app.route('/api/import', methods=['POST'])         # JSON 导入
@app.route('/api/export', methods=['GET'])          # JSON 导出
@app.route('/api/categories', methods=['GET'])      # 获取分类
@app.route('/api/categories', methods=['POST'])     # 新建分类
@app.route('/api/categories/<cat_id>', methods=['PUT'])  # 更新分类
@app.route('/api/categories/<cat_id>', methods=['DELETE']) # 删除分类
@app.route('/api/categories/reorder', methods=['PUT']) # 分类排序
@app.route('/api/config', methods=['GET'])          # 获取配置
@app.route('/api/config', methods=['PUT'])          # 更新配置
@app.route('/api/open-folder', methods=['POST'])    # 打开文件夹
```

### 3.2 各模块函数签名与实现说明

#### 3.2.1 数据持久层

```python
# === 模块：data.json 读写 ===

DATA_FILE = 'Data/skills-data.json'

def init_data():
    """
    功能：初始化数据文件
    调用时机：应用启动时
    逻辑：
    1. 检查 Data/ 目录是否存在，不存在则创建
    2. 检查 skills-data.json 是否存在
       - 存在 → 调用 load_data() 加载到内存
       - 不存在 → 创建默认数据结构（含预设分类），调用 save_data() 写入
    """

def load_data():
    """
    功能：从 data.json 加载数据到内存
    返回：dict { skills, categories, config }
    异常处理：文件损坏时自动备份并重新初始化
    """

def save_data():
    """
    功能：将内存中的数据写入 data.json
    逻辑：
    1. 更新 updatedAt 时间戳
    2. 使用 json.dump 写入文件（ensure_ascii=False, indent=2）
    3. 写入期间加文件锁
    """

def backup_data():
    """
    功能：备份当前 data.json 为 data.json.bak
    调用时机：在写入前检测到文件可能损坏时
    """
```

#### 3.2.2 文件夹扫描模块

```python
def scan_folder(folder_path):
    """
    功能：递归扫描文件夹，收集所有 SKILL.md 文件
    参数：
        folder_path: str - 要扫描的文件夹路径
    返回：list[dict] - 技能数据列表
    异常：
        - 路径不存在 → 抛出 FileNotFoundError
        - 无权限 → 抛出 PermissionError
    逻辑：
    1. 使用 os.walk 递归遍历目录
    2. 过滤出文件名 == 'SKILL.md' 的文件（不区分大小写）
    3. 对每个文件调用 parse_skill_md(file_path)
    4. 返回解析后的技能列表
    """
```

#### 3.2.3 SKILL.md 解析模块

```python
def parse_skill_md(file_path):
    """
    功能：解析单个 SKILL.md 文件，提取 YAML 头中的元数据
    参数：
        file_path: str - SKILL.md 的完整路径
    返回：dict - 技能数据结构
    逻辑：
    1. 读取文件全部内容
    2. 通过正则或字符串匹配提取 --- ... --- 之间的 YAML 内容
    3. 使用 yaml.safe_load 解析 YAML
    4. 提取所有字段，组装技能数据对象
    5. id 生成：使用 file_path 的父文件夹名称
    6. 记录 sourcePath = file_path
    
    示例输出：
    {
        'id': 'lark-im',                    # 文件夹名称
        'name': 'lark-im',                   # YAML.name
        'description': '飞书即时通讯...',      # YAML.description
        'version': '1.0.0',                  # YAML.version（可选）
        'category': '',                       # 待自动分类模块填充
        'comment': '',                        # 用户备注（空）
        'sourcePath': 'C:/path/lark-im/SKILL.md',
        'importTime': '2026-05-23T10:00:00Z',
        'rawYaml': { ... }                    # 原始 YAML 全部字段
    }
    
    异常处理：
    - 文件不存在 → 抛出 FileNotFoundError
    - YAML 解析失败 → 记录错误，跳过该文件
    - 没有 YAML 头 → 记录错误，跳过该文件
    """
```

#### 3.2.4 自动分类模块

```python
# 预设关键词映射表（硬编码默认值）
DEFAULT_CATEGORY_RULES = {
    '开发工具': ['development', 'dev', 'coding', 'program', 'programming',
                 'git', 'compiler', 'debug', 'deploy', '代码', '开发',
                 '编程', '编译', '调试', '部署'],
    '办公效率': ['productivity', 'office', 'document', 'documentation',
                 'write', 'writing', 'template', 'report', '办公', '效率',
                 '文档', '写作', '模板', '报表', '协作'],
    '系统工具': ['system', 'tool', 'utility', 'shell', 'command',
                 'terminal', 'script', 'config', '系统', '工具', '命令行',
                 '终端', '脚本', '配置'],
    '沟通协作': ['communication', 'chat', 'message', 'messaging', 'email',
                 'calendar', 'meeting', 'notification', 'lark', '飞书',
                 '沟通', '聊天', '消息', '邮件', '日历', '会议', '通知'],
    '创意设计': ['design', 'creative', 'slide', 'presentation', 'visual',
                 'ui', 'ux', 'animation', 'image', '设计', '创意', '幻灯片',
                 '视觉', '动画', '图片', '演示']
}

def auto_categorize(skill, user_rules=None):
    """
    功能：根据技能的名称和描述自动匹配分类
    参数：
        skill: dict - 技能数据（需包含 name 和 description）
        user_rules: dict - 用户自定义规则（可选），格式同 DEFAULT_CATEGORY_RULES
    返回：str - 匹配到的分类名称，未匹配返回"未分类"
    逻辑：
    1. 合并规则：user_rules 优先覆盖 DEFAULT_CATEGORY_RULES
    2. 提取 name 和 description，转为小写
    3. 遍历分类规则，检查关键词是否命中
    4. 优先匹配 name，再匹配 description
    5. 返回第一个匹配成功的分类名称
    6. 未匹配 → 返回 "未分类"
    """
```

#### 3.2.5 分类管理模块

```python
def get_categories():
    """
    返回：list[dict] - 当前所有分类列表（按 sortOrder 排序）
    """

def add_category(name):
    """
    功能：新建分类
    参数：name - 分类名称
    逻辑：
    1. 生成 id: 'cat-' + uuid 简短形式 或 name 的拼音/英文转写
    2. sortOrder = 当前最大排序号 + 1
    3. builtin = False
    4. 追加到 categories 列表
    5. 调用 save_data()
    返回：新创建的分类对象
    """

def update_category(cat_id, name):
    """
    功能：更新分类名称
    逻辑：根据 cat_id 查找并更新 name，调用 save_data()
    """

def delete_category(cat_id):
    """
    功能：删除分类
    逻辑：
    1. 检查是否为 builtin（内置分类不可删除）
    2. 找到要删除的分类名称
    3. 遍历所有技能，将属于该分类的技能的 category 改为 "未分类"
    4. 从 categories 列表中移除
    5. 调用 save_data()
    异常：builtin=True 的分类删除时抛出异常
    """

def reorder_categories(category_ids):
    """
    功能：更新分类排序
    参数：category_ids - list[str]，按新顺序排列的分类 ID 列表
    逻辑：遍历列表，按顺序更新每个分类的 sortOrder（从 1 开始递增）
    "全部"分类 (cat-all) 始终 sortOrder=0
    调用 save_data()
    """
```

#### 3.2.6 技能管理模块

```python
def get_skills(category=None, keyword=None):
    """
    功能：获取技能列表，支持按分类和关键词筛选
    逻辑：
    1. 从 app_state 中读取 skills 列表
    2. 如果 category 参数有值，按分类过滤
    3. 如果 keyword 参数有值，按名称和描述模糊匹配
    4. 返回筛选后的列表
    """

def get_skill(skill_id):
    """
    功能：根据 id 获取单个技能
    返回：dict 或 None
    """

def update_skill(skill_id, data):
    """
    功能：更新技能信息
    参数：
        skill_id: str
        data: dict { name, description, category, comment }
    逻辑：
    1. 根据 skill_id 查找技能
    2. 更新 data 中提供的字段（只更新传入的字段）
    3. 调用 save_data()
    返回：更新后的技能对象
    异常：未找到 → 返回 404
    """

def delete_skill(skill_id):
    """
    功能：删除单个技能
    逻辑：从 skills 列表中移除，调用 save_data()
    """

def batch_delete_skills(skill_ids):
    """
    功能：批量删除技能
    参数：skill_ids - list[str]
    返回：实际删除的数量
    """

def sync_skills(folder_path):
    """
    功能：全量同步——扫描文件夹并与现有数据比对
    参数：folder_path - 根目录路径
    返回：dict { total, added, updated, removed, skills }
    逻辑：
    1. 调用 scan_folder(folder_path) 获取当前文件系统中的技能
    2. 读取 app_state 中的已有技能
    3. 比对逻辑：
       - 文件系统中的技能 id 不在 app_state 中 → added
       - 文件系统中的技能 id 在 app_state 中 → updated
       - app_state 中的 id 不在文件系统中 → removed
    4. 更新 app_state.skills
    5. 更新 app_state. skillsRootPath 为 folder_path
    6. 调用 save_data()
    """
```

#### 3.2.7 JSON 导入导出模块

```python
def import_from_json(json_data):
    """
    功能：从 JSON 数据导入技能
    参数：json_data - dict，从 JSON 解析后的完整数据包
    返回：dict { imported, skipped }
    逻辑：
    1. 验证 json_data 格式（必须有 version 和 skills 字段）
    2. 遍历 json_data['skills']：
       - id 在现有列表中 → skipped += 1
       - id 不在现有列表中 → 追加到 skills，imported += 1
    3. 合并 categories（不重复创建）
    4. 调用 save_data()
    异常：
    - 缺少必要字段 → 抛出 ValueError
    """

def export_to_json():
    """
    功能：导出全部数据为 JSON
    返回：dict - 完整的数据包（含 version, exportedAt, config, categories, skills）
    逻辑：
    1. 从 app_state 读取所有数据
    2. 组装导出格式
    3. 返回（前端负责下载）
    """
```

#### 3.2.8 文件夹操作模块

```python
import subprocess
import platform

def open_folder(skill_id):
    """
    功能：打开技能所在的文件夹
    参数：skill_id - 技能 ID
    返回：dict { folderPath }
    逻辑：
    1. 根据 skill_id 查找技能的 sourcePath
    2. 提取文件夹目录（os.path.dirname）
    3. 根据操作系统调用不同命令：
       - Windows: subprocess.Popen(['explorer', '/select,', sourcePath])
       - macOS: subprocess.Popen(['open', folderPath])
       - Linux: subprocess.Popen(['xdg-open', folderPath])
    异常：
    - 未找到技能 → 抛出 404
    - 源文件路径不存在 → 抛出 404
    """
```

#### 3.2.9 系统配置模块

```python
def get_config():
    """
    返回当前系统配置（language, autoCategoryRules, skillsRootPath）
    """

def update_config(data):
    """
    更新系统配置
    参数：data - dict { language?, autoCategoryRules?, skillsRootPath? }
    逻辑：只更新传入的字段，调用 save_data()
    """
```

### 3.3 预设分类与内置分类

| id | 名称 (zh-CN) | 名称 (en) | sortOrder | builtin | 描述 |
|----|-------------|-----------|-----------|---------|------|
| cat-all | 全部 | All | 0 | true | 显示所有技能，固定置顶 |
| cat-dev | 开发工具 | Development | 1 | true | 预设分类 |
| cat-office | 办公效率 | Productivity | 2 | true | 预设分类 |
| cat-system | 系统工具 | System Tools | 3 | true | 预设分类 |
| cat-comm | 沟通协作 | Communication | 4 | true | 预设分类 |
| cat-design | 创意设计 | Creative Design | 5 | true | 预设分类 |
| cat-other | 未分类 | Uncategorized | 99 | true | 兜底分类 |

**说明**：
- `builtin: true` 的分类不可删除
- `cat-all` 不在分类管理的 CRUD 范围内，由前端"全部"项固定处理
- `cat-other` 不可手动删除，作为兜底分类

### 3.4 API 统一响应格式

```python
def api_response(code=200, message='操作成功', data=None):
    """
    返回统一格式的 JSON 响应
    """
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    })

def api_error(code=400, message='请求参数错误'):
    """
    返回统一格式的错误响应
    """
    return jsonify({
        'code': code,
        'message': message,
        'data': None
    })
```

---

## 4. 启动流程设计

### 4.1 启动脚本

```python
def main():
    """
    应用启动入口
    流程：
    1. 初始化数据文件（init_data）
    2. 确定可用端口（默认 18080，被占用则尝试 18081, 18082...）
    3. 启动 Flask
    4. 打印启动信息
    """
    init_data()
    port = find_available_port(18080)
    print(f'🐱 S-Super Cat 技能管理器启动成功！')
    print(f'   请访问: http://localhost:{port}')
    print(f'   按 Ctrl+C 停止服务')
    app.run(host='0.0.0.0', port=port, debug=False)

def find_available_port(start_port, max_attempts=10):
    """
    查找可用端口
    尝试 start_port 开始的 max_attempts 个端口
    返回第一个可用端口
    """
```

### 4.2 requirements.txt

```
flask>=3.0
pyyaml>=6.0
flask-cors>=4.0
```

---

## 5. 错误处理与日志

### 5.1 全局错误处理

```python
@app.errorhandler(404)
def not_found(error):
    return api_error(404, '请求的资源不存在')

@app.errorhandler(500)
def internal_error(error):
    return api_error(500, f'服务器内部错误: {str(error)}')

# 每个 API 路由内的 try-except 结构
try:
    # 业务逻辑
    return api_response(200, '成功', data)
except FileNotFoundError as e:
    return api_error(400, f'文件夹不存在: {str(e)}')
except PermissionError as e:
    return api_error(400, f'无权限访问: {str(e)}')
except ValueError as e:
    return api_error(400, f'数据格式错误: {str(e)}')
except Exception as e:
    return api_error(500, f'未知错误: {str(e)}')
```

### 5.2 文件锁

```python
import filelock  # 或使用自定义的简单文件锁机制

lock = filelock.FileLock('Data/skills-data.json.lock')

def save_data_safe():
    with lock:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(app_state, f, ensure_ascii=False, indent=2)
```

---

## 6. dependencies

```
Silker Cat/
│
├── index.html                   ← 前端单页应用
├── server.py                    ← Python 后端服务器
├── requirements.txt             ← Python 依赖清单
├── Data/                        ← 自动创建
│   └── skills-data.json         ← 持久化数据
└── docs/
    ├── proposal.md              ← 需求文档
    ├── primary-level-design.md  ← 概要设计文档
    └── detailed-design.md       ← 本详细设计文档
```

---

*文档结束*
