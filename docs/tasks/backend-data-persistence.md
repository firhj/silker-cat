# 后端模块：数据持久层 (Data Persistence)

## 模块职责
负责 data.json 文件的读写、初始化、备份，作为所有数据操作的底层基础。

## 依赖关系
- 被所有后端模块依赖
- 无其他依赖（独立模块）

---

## 任务清单

- [ ] **1.1 创建 Data/ 目录自动检测逻辑**
  - 启动时检查 Data/ 目录是否存在，不存在则自动创建
  
- [ ] **1.2 实现 data.json 初始化函数 `init_data()`**
  - 检查 Data/skills-data.json 是否存在
  - 不存在则创建带预设分类和空技能列表的默认数据结构
  - 存在则加载到内存

- [ ] **1.3 实现 data.json 加载函数 `load_data()`**
  - 读取 data.json 文件
  - 解析 JSON 到 Python dict
  - 处理文件损坏异常（自动备份并重新初始化）

- [ ] **1.4 实现 data.json 保存函数 `save_data()`**
  - 将内存中的 app_state 数据写入 data.json
  - 自动更新 updatedAt 时间戳
  - 使用 ensure_ascii=False, indent=2 保证中文字符可读

- [ ] **1.5 实现文件锁机制**
  - 使用 filelock 或简单的文件锁防止并发写入
  - 确保写操作期间其他模块不会读取到不完整数据

- [ ] **1.6 实现备份函数 `backup_data()`**
  - 在检测到文件损坏时自动创建 data.json.bak
  - 提供手动备份入口

- [ ] **1.7 定义默认数据结构**
  - version: "1.0"
  - updatedAt: 当前时间
  - skillsRootPath: ""
  - config: { language: "zh-CN", autoCategoryRules: {...} }
  - categories: 7 个内置分类（全部、开发工具、办公效率、系统工具、沟通协作、创意设计、未分类）
  - skills: []

- [ ] **1.8 编写单元测试**
  - 测试初始化创建文件
  - 测试加载已存在文件
  - 测试文件损坏时备份并重建
  - 测试保存后数据完整性
