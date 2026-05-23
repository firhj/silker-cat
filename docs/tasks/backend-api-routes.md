# 后端模块：API 路由与启动脚本 (API Routes & Startup)

## 模块职责
负责注册所有 REST API 路由、统一响应格式、跨域配置、应用启动脚本。

## 依赖关系
- 依赖所有后端业务模块（skill-mgmt, category-mgmt, import-export, data-persistence）
- 依赖 `backend-folder-ops` 的 open_folder()

---

## 任务清单

- [ ] **6.1 搭建 Flask 应用骨架**
  - 创建 Flask app 实例
  - 配置 CORS（允许所有来源，支持开发调试）
  - 设置 JSON 编码（ensure_ascii=False，支持中文）

- [ ] **6.2 实现统一响应辅助函数**
  - `api_response(code, message, data)` → 成功响应
  - `api_error(code, message)` → 错误响应
  - 统一格式：`{ code, message, data }`
  - code: 200 成功 / 400 参数错误 / 404 未找到 / 500 服务器错误

- [ ] **6.3 注册技能管理 API 路由**
  - `GET /api/skills` → get_skills(category, keyword)
  - `GET /api/skills/<id>` → get_skill(id)
  - `PUT /api/skills/<id>` → update_skill(id, data)
  - `DELETE /api/skills/<id>` → delete_skill(id)
  - `POST /api/skills/batch-delete` → batch_delete_skills(ids)
  - `POST /api/scan` → sync_skills(folderPath)
  - 每个路由内 try-except 处理异常

- [ ] **6.4 注册分类管理 API 路由**
  - `GET /api/categories` → get_categories()
  - `POST /api/categories` → add_category(name)
  - `PUT /api/categories/<id>` → update_category(id, name)
  - `DELETE /api/categories/<id>` → delete_category(id)
  - `PUT /api/categories/reorder` → reorder_categories(categoryIds)
  - 每个路由内 try-except 处理异常

- [ ] **6.5 注册导入导出 API 路由**
  - `POST /api/import` → import_from_json(json_data)
  - `GET /api/export` → export_to_json()
  - 每个路由内 try-except 处理异常

- [ ] **6.6 注册系统配置 API 路由**
  - `GET /api/config` → get_config()
  - `PUT /api/config` → update_config(data)
  - 每个路由内 try-except 处理异常

- [ ] **6.7 注册文件夹操作 API 路由**
  - `POST /api/open-folder` → open_folder(skillId)
  - 每个路由内 try-except 处理异常

- [ ] **6.8 实现静态文件服务**
  - 将 index.html 作为静态文件提供
  - 访问 / 时返回 index.html

- [ ] **6.9 实现全局错误处理器**
  - 404 错误 → 返回统一格式
  - 500 错误 → 返回统一格式
  - 所有 API 抛出的异常统一捕获

- [ ] **6.10 实现端口查找函数 `find_available_port(start_port)`**
  - 从 18080 开始尝试
  - 被占用则依次尝试 18081, 18082...
  - 最多尝试 10 次

- [ ] **6.11 实现启动主函数 `main()`**
  - 调用 init_data() 初始化数据
  - 查找可用端口
  - 打印启动信息（包含访问地址）
  - 启动 Flask（debug=False）

- [ ] **6.12 编写单元测试**
  - 测试每个 API 路由的响应格式
  - 测试错误场景的响应码
  - 测试跨域配置生效
  - 测试端口查找逻辑
