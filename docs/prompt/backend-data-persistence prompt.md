# Vibe Coding 启动提示 — backend-data-persistence

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | B-1: backend-data-persistence |
| 模块名称 | 数据持久层 |
| 所属项目 | S-Super Cat 技能管理系统 |
| 开发顺序 | 第 1 个（无任何依赖，所有其他模块依赖本模块） |
| 源任务文件 | `docs/tasks/backend-data-persistence.md` |

---

## 1. 核心功能需求

### 1.1 项目背景
S-Super Cat 是一个本地运行的技能管理系统，所有技能数据、分类数据、系统配置均通过 JSON 文件持久化存储在 `Data/skills-data.json` 中。

### 1.2 本模块职责
实现 `Data/skills-data.json` 的初始化、读取、写入、备份能力，作为整个系统的数据存储基础层。所有后端业务模块（扫描解析、分类管理、技能管理、导入导出、API 路由）都依赖本模块提供的数据读写能力。

### 1.3 关键能力
1. 应用启动时自动检测并初始化数据文件
2. 从 data.json 加载数据到内存
3. 将内存中的数据写回 data.json
4. 数据损坏时自动备份并重建
5. 写操作期间加文件锁防止并发问题

---

## 2. 详细设计指标

### 2.1 默认数据结构

```python
DEFAULT_DATA = {
    'version': '1.0',
    'updatedAt': '',  # ISO 格式时间戳
    'skillsRootPath': '',
    'config': {
        'language': 'zh-CN',
        'autoCategoryRules': {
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
    },
    'categories': [
        {'id': 'cat-all', 'name': '全部', 'sortOrder': 0, 'builtin': True},
        {'id': 'cat-dev', 'name': '开发工具', 'sortOrder': 1, 'builtin': True},
        {'id': 'cat-office', 'name': '办公效率', 'sortOrder': 2, 'builtin': True},
        {'id': 'cat-system', 'name': '系统工具', 'sortOrder': 3, 'builtin': True},
        {'id': 'cat-comm', 'name': '沟通协作', 'sortOrder': 4, 'builtin': True},
        {'id': 'cat-design', 'name': '创意设计', 'sortOrder': 5, 'builtin': True},
        {'id': 'cat-other', 'name': '未分类', 'sortOrder': 99, 'builtin': True}
    ],
    'skills': []
}
```

### 2.2 函数设计

```python
DATA_FILE = 'Data/skills-data.json'

def init_data()
    """
    功能：初始化数据文件
    调用时机：应用启动时
    逻辑：
    1. 检查 Data/ 目录是否存在，不存在则创建
    2. 检查 skills-data.json 是否存在
       - 存在 → 调用 load_data() 加载到内存
       - 不存在 → 创建默认数据结构，调用 save_data() 写入
    """

def load_data() -> dict
    """
    功能：从 data.json 加载数据到内存
    返回：dict { skills, categories, config }
    异常处理：文件损坏时自动备份并重新初始化
    """

def save_data()
    """
    功能：将内存中的数据写入 data.json
    逻辑：
    1. 更新 updatedAt 时间戳
    2. 使用 json.dump（ensure_ascii=False, indent=2）
    3. 写入期间加文件锁
    返回值：无
    """

def backup_data()
    """
    功能：备份当前 data.json 为 data.json.bak
    调用时机：在写入前检测到文件可能损坏时
    """
```

### 2.3 全局状态设计

```python
# 应用全局状态（单例字典，所有模块共享）
app_state = {
    'skills': [],        # list[dict] - 技能列表
    'categories': [],    # list[dict] - 分类列表
    'config': {},        # dict - 系统配置
    'data_path': ''      # str - data.json 路径
}
```

---

## 3. 接口规范

### 3.1 本模块提供的函数接口

| 函数名 | 参数 | 返回值 | 说明 |
|--------|------|--------|------|
| `init_data()` | 无 | None | 初始化数据文件，应用启动时调用一次 |
| `load_data()` | 无 | dict | 从磁盘加载数据 |
| `save_data()` | 无 | None | 将内存数据写入磁盘 |
| `backup_data()` | 无 | None | 备份当前数据文件 |

### 3.2 与其他模块的交互方式

本模块是底层基础设施模块，不直接与其他模块通信。其他模块通过以下方式使用本模块：

```python
# 其他模块通过 app_state 读取数据
skills = app_state['skills']
categories = app_state['categories']

# 其他模块修改数据后调用 save_data() 持久化
from server import save_data  # 或通过 app_state 引用
save_data()
```

---

## 4. 开发约束

### 4.1 技术栈约束
- 仅使用 Python 标准库（os, json, datetime）即可
- 文件锁优先使用 `filelock` 库，如果不可用则使用 `fcntl`（Linux/Mac）或 `msvcrt`（Windows）
- 禁止引入不必要的第三方库

### 4.2 代码规范
- 所有函数必须有清晰的文档字符串（docstring）
- 异常处理使用 try-except，不能裸抛异常
- 文件路径使用 `os.path.join` 拼接，不能硬编码路径分隔符
- 代码文件为 `server.py`，本模块代码放在文件顶部

### 4.3 文件路径规范
```
Silker Cat/
  Data/
    skills-data.json      ← 本模块管理的主数据文件
    skills-data.json.bak  ← 本模块生成的备份文件
  server.py               ← 代码所在文件
```

### 4.4 数据安全
- 写操作必须加文件锁
- 写操作前先写临时文件再改名，防止写中断导致文件损坏
- 读取时如果 JSON 解析失败，自动备份再重建

---

## 5. 验收标准

### 5.1 功能验收

- [ ] **TC-1**: 首次启动时自动创建 `Data/` 目录
- [ ] **TC-2**: 首次启动时自动创建 `Data/skills-data.json` 并写入默认数据结构
- [ ] **TC-3**: 默认数据包含 7 个内置分类和空技能列表
- [ ] **TC-4**: 第二次启动时能正确读取已存在的 data.json
- [ ] **TC-5**: save_data() 正确更新 updatedAt 时间戳
- [ ] **TC-6**: save_data() 写入的中文字符可正常阅读（非 unicode 转义）
- [ ] **TC-7**: 文件损坏时自动备份为 .bak 并重建

### 5.2 异常验收

- [ ] **TC-8**: Data/ 目录不可写时抛出异常
- [ ] **TC-9**: JSON 格式损坏时能自动恢复并记录日志
- [ ] **TC-10**: 写操作期间其他读取请求不会拿到不完整数据

### 5.3 测试覆盖率要求

- 单元测试覆盖率：100%
- 必须覆盖：正常初始化、正常读写、文件损坏恢复、空文件处理、并发写入
