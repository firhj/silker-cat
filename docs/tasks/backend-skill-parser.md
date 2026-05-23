# 后端模块：文件夹扫描与 YAML 解析 (Scanner & Parser)

## 模块职责
负责递归扫描指定文件夹、查找所有 SKILL.md 文件、解析 YAML 头提取元数据。

## 依赖关系
- 依赖 `backend-data-persistence` 的数据结构定义

---

## 任务清单

- [ ] **2.1 实现文件夹递归扫描函数 `scan_folder(folder_path)`**
  - 接收文件夹路径参数
  - 使用 os.walk 递归遍历所有子目录
  - 过滤出文件名 === 'SKILL.md' 的文件（不区分大小写）
  - 收集所有 SKILL.md 的完整路径
  - 处理路径不存在、无权限等异常

- [ ] **2.2 实现 SKILL.md YAML 头解析函数 `parse_skill_md(file_path)`**
  - 读取 SKILL.md 文件内容
  - 识别文件开头 `--- ... ---` 之间的 YAML 头
  - 使用 yaml.safe_load 解析 YAML 内容
  - 提取所有字段（name, description, version 等）
  - 自动使用 SKILL.md 所在文件夹名称作为技能 id
  - 记录 sourcePath 为文件完整路径
  - 记录 importTime 为当前时间

- [ ] **2.3 处理无 YAML 头或解析失败的 SKILL.md**
  - 无 YAML 头 → 记录错误日志，跳过该文件
  - YAML 解析异常 → 记录错误日志，跳过该文件
  - 空文件 → 跳过

- [ ] **2.4 处理 SKILL.md 的数据组装**
  - 将解析结果组装为标准技能数据格式：
    ```json
    {
      "id": "文件夹名称",
      "name": "来自 YAML",
      "description": "来自 YAML",
      "version": "来自 YAML（可选）",
      "category": "",
      "comment": "",
      "sourcePath": "完整路径/SKILL.md",
      "importTime": "ISO 时间",
      "rawYaml": { 全部 YAML 字段 }
    }
    ```

- [ ] **2.5 编写单元测试**
  - 测试正常 SKILL.md 解析
  - 测试无 YAML 头的 SKILL.md
  - 测试空文件夹
  - 测试嵌套子目录中的 SKILL.md
  - 测试路径不存在场景
