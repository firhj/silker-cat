# 后端模块：JSON 导入导出 (Import & Export)

## 模块职责
负责将系统数据导出为标准 JSON 格式，以及从标准 JSON 格式导入数据。

## 依赖关系
- 依赖 `backend-data-persistence` 的 app_state 和 save_data()

---

## 任务清单

- [ ] **5.1 实现 JSON 导入函数 `import_from_json(json_data)`**
  - 验证 json_data 格式（必须有 version 和 skills 字段）
  - 遍历 json_data['skills']：
    - 如果技能 id 在现有列表中 → skipped += 1（跳过保留）
    - 如果技能 id 不在现有列表中 → 追加到 skills，imported += 1
  - 合并 json_data['categories']，不重复创建
  - 合并 json_data['config']（保留用户自定义配置）
  - 调用 save_data()
  - 返回 { imported: N, skipped: N }

- [ ] **5.2 实现 JSON 导出函数 `export_to_json()`**
  - 从 app_state 读取所有数据
  - 组装导出数据包：
    ```json
    {
      "version": "1.0",
      "exportedAt": "ISO 时间",
      "config": { "language", "autoCategoryRules" },
      "categories": [ ... ],
      "skills": [ ... ]
    }
    ```
  - 返回完整数据包

- [ ] **5.3 验证导入数据格式**
  - 检查必要的顶层字段（version, skills）
  - 检查每个技能的必要字段（id, name, description）
  - 格式异常时抛出 ValueError，附带具体错误信息

- [ ] **5.4 编写单元测试**
  - 测试标准导出格式完整性
  - 测试导入新技能（无重复）
  - 测试导入重复 id 技能（跳过）
  - 测试导入损坏/缺失字段的 JSON（报错）
  - 测试导入后数据合并正确性
