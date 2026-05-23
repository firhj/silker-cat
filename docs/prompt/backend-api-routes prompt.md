# Vibe Coding 启动提示 — backend-api-routes

## 模块信息

| 项目 | 值 |
|------|-----|
| 模块标识 | B-6: backend-api-routes |
| 模块名称 | API 路由与启动脚本（含文件夹操作） |
| 所属项目 | S-Super Cat 技能管理系统 |
| 依赖关系 | 依赖所有后端业务模块（B-1 ~ B-5）的所有函数 |
| | 内含文件夹操作模块（backend-folder-ops） |
| 开发顺序 | 第 6 个（最后一个后端模块） |
| 源任务文件 | `docs/tasks/backend-api-routes.md` |

---

## 1. 核心功能需求

### 1.1 模块职责
1. 搭建 Flask 应用骨架（CORS、JSON 编码）
2. 注册所有 REST API 路由，将 HTTP 请求分发给对应业务模块
3. 实现统一的请求/响应格式
4. 实现全局错误处理器
5. 实现应用启动入口（端口检测、初始化调用）
6. 实现文件夹操作功能（打开技能所在文件夹）
7. 静态文件服务（访问 / 返回 index.html）

### 1.2 关键能力
- 16 个 REST API 端点
- 统一的 JSON 响应格式 `{ code, message, data }`
- 跨域支持（CORS）
- 启动时自动检测可用端口（18080 → 18081 → ...）
- 静态文件服务

---

## 2. 详细设计指标

### 2.1 API 接口总览

| 方法 | 路径 | 对应函数 | 说明 |
|------|------|----------|------|
| GET | `/api/skills` | get_skills() | 获取技能列表（?category=&keyword=） |
| GET | `/api/skills/<id>` | get_skill() | 获取单个技能 |
| PUT | `/api/skills/<id>` | update_skill() | 更新技能 |
| DELETE | `/api/skills/<id>` | delete_skill() | 删除技能 |
| POST | `/api/skills/batch-delete` | batch_delete_skills() | 批量删除 |
| POST | `/api/scan` | sync_skills() | 文件夹扫描/刷新 |
| POST | `/api/import` | import_from_json() | JSON 导入 |
| GET | `/api/export` | export_to_json() | JSON 导出 |
| GET | `/api/categories` | get_categories() | 获取分类列表 |
| POST | `/api/categories` | add_category() | 新建分类 |
| PUT | `/api/categories/<id>` | update_category() | 更新分类 |
| DELETE | `/api/categories/<id>` | delete_category() | 删除分类 |
| PUT | `/api/categories/reorder` | reorder_categories() | 分类排序 |
| GET | `/api/config` | get_config() | 获取配置 |
| PUT | `/api/config` | update_config() | 更新配置 |
| POST | `/api/open-folder` | open_folder() | 打开文件夹 |

### 2.2 Flask 应用骨架

```python
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # 允许所有来源跨域

# ===== 全局状态（在 init_data 中初始化） =====
app_state = {}  # 包含 skills, categories, config, data_path
```

### 2.3 统一响应格式

```python
def api_response(code=200, message='操作成功', data=None):
    """成功响应"""
    return jsonify({'code': code, 'message': message, 'data': data})

def api_error(code=400, message='请求参数错误'):
    """错误响应"""
    return jsonify({'code': code, 'message': message, 'data': None})
```

| code | 含义 |
|------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

### 2.4 各 API 路由实现规范

每个路由的实现结构如下：

```python
@app.route('/api/example', methods=['POST'])
def handle_example():
    try:
        # 1. 解析请求参数
        data = request.get_json()
        
        # 2. 参数校验
        if not data or 'field' not in data:
            return api_error(400, '缺少必要参数')
        
        # 3. 调用业务函数
        result = some_business_function(data['field'])
        
        # 4. 返回成功响应
        return api_response(200, '操作成功', result)
        
    except FileNotFoundError as e:
        return api_error(400, str(e))
    except PermissionError as e:
        return api_error(400, str(e))
    except ValueError as e:
        return api_error(400, str(e))
    except Exception as e:
        return api_error(500, str(e))
```

### 2.5 关键 API 请求/响应格式

#### POST /api/scan — 文件夹扫描
```json
// 请求
{ "folderPath": "C:/users/xxx/skills" }

// 响应
{
  "code": 200,
  "message": "扫描完成：新增 3 项，更新 2 项，移除 1 项",
  "data": {
    "total": 42, "added": 3, "updated": 2, "removed": 1,
    "skills": [ ... ]
  }
}
```

#### POST /api/import — JSON 导入
```json
// 请求：完整的 JSON 数据包（与导出格式一致）

// 响应
{
  "code": 200,
  "message": "导入完成：成功 10 项，跳过 2 项（重复）",
  "data": { "imported": 10, "skipped": 2 }
}
```

#### POST /api/open-folder — 打开文件夹
```json
// 请求
{ "skillId": "example-skill" }

// 响应
{
  "code": 200,
  "message": "已打开文件夹",
  "data": { "folderPath": "C:/path/example-skill" }
}
```

### 2.6 文件夹操作模块

```python
import subprocess
import platform
import os

def open_folder(skill_id: str) -> dict:
    """
    功能：打开技能所在的文件夹（操作系统文件管理器）
    参数：skill_id - 技能 ID
    返回：{ 'folderPath': 'C:/xxx' }
    逻辑：
    1. 根据 skill_id 查找技能的 sourcePath
    2. 提取文件夹目录（os.path.dirname）
    3. 根据操作系统调用不同命令：
       - Windows: subprocess.Popen(['explorer', '/select,', sourcePath])
       - macOS: subprocess.Popen(['open', folderPath])
       - Linux: subprocess.Popen(['xdg-open', folderPath])
    异常：
    - 未找到技能 → 返回 404
    - 源文件路径不存在 → 返回 404
    """
```

### 2.7 系统配置模块

```python
def get_config() -> dict:
    """返回当前系统配置"""
    return app_state['config']

def update_config(data: dict):
    """
    更新系统配置
    参数：data - { language?, autoCategoryRules?, skillsRootPath? }
    逻辑：只更新传入的字段，调用 save_data()
    """
```

### 2.8 启动入口

```python
def find_available_port(start_port=18080, max_attempts=10) -> int:
    """
    查找可用端口
    尝试 start_port 开始的 max_attempts 个端口
    使用 socket 检测端口是否被占用
    返回第一个可用端口
    如果全部被占用则返回 start_port
    """

def main():
    """应用启动入口"""
    # 1. 初始化数据文件
    init_data()
    
    # 2. 确定可用端口
    port = find_available_port(18080)
    
    # 3. 打印启动信息
    print(f'🐱 S-Super Cat 技能管理器启动成功！')
    print(f'   请访问: http://localhost:{port}')
    print(f'   按 Ctrl+C 停止服务')
    
    # 4. 启动 Flask
    app.run(host='0.0.0.0', port=port, debug=False)

if __name__ == '__main__':
    main()
```

---

## 3. 接口规范

### 3.1 Flask 路由与业务函数的映射

每个路由按功能分组，代码中按以下顺序排列：

```
# ===== 技能管理 API =====
GET    /api/skills              → get_skills()
GET    /api/skills/<id>         → get_skill()
PUT    /api/skills/<id>         → update_skill()
DELETE /api/skills/<id>         → delete_skill()
POST   /api/skills/batch-delete → batch_delete_skills()

# ===== 扫描与同步 API =====
POST   /api/scan                → sync_skills()

# ===== 导入导出 API =====
POST   /api/import              → import_from_json()
GET    /api/export              → export_to_json()

# ===== 分类管理 API =====
GET    /api/categories          → get_categories()
POST   /api/categories          → add_category()
PUT    /api/categories/<id>     → update_category()
DELETE /api/categories/<id>     → delete_category()
PUT    /api/categories/reorder  → reorder_categories()

# ===== 系统配置 API =====
GET    /api/config              → get_config()
PUT    /api/config              → update_config()

# ===== 文件夹操作 API =====
POST   /api/open-folder         → open_folder()
```

---

## 4. 开发约束

### 4.1 技术栈约束
- Flask + flask-cors + PyYAML，不可引入其他第三方库
- 文件夹操作使用 `subprocess` 和 `platform` 标准库

### 4.2 静态文件服务
```python
# 使用 Flask 的 send_from_directory 提供静态文件
from flask import send_from_directory

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')
```

### 4.3 启动信息规范
```
🐱 S-Super Cat 技能管理器启动成功！
   请访问: http://localhost:18080
   按 Ctrl+C 停止服务
```

### 4.4 代码放置
- 所有代码在 `server.py` 中
- API 路由代码放在所有业务函数定义之后
- 启动入口（main）放在文件最底部

### 4.5 安全性
- CORS 允许所有来源（开发阶段方便调试）
- 所有用户输入在路由层做基本校验（非空、类型检查）

---

## 5. 验收标准

### 5.1 功能验收

- [ ] **TC-1**: Flask 应用正常启动，访问 http://localhost:18080 返回 index.html
- [ ] **TC-2**: CORS 头正确设置，前端可跨域访问
- [ ] **TC-3**: 所有 API 返回统一格式 `{ code, message, data }`
- [ ] **TC-4**: GET /api/skills 返回技能列表
- [ ] **TC-5**: GET /api/skills?category=开发工具 正确过滤
- [ ] **TC-6**: PUT /api/skills/:id 正确更新技能
- [ ] **TC-7**: DELETE /api/skills/:id 正确删除
- [ ] **TC-8**: POST /api/skills/batch-delete 正确批量删除
- [ ] **TC-9**: POST /api/scan 正确扫描并返回结果
- [ ] **TC-10**: POST /api/import 正确导入数据
- [ ] **TC-11**: GET /api/export 返回完整数据包
- [ ] **TC-12**: GET/POST/PUT/DELETE /api/categories 正确管理分类
- [ ] **TC-13**: PUT /api/categories/reorder 正确更新排序
- [ ] **TC-14**: GET/PUT /api/config 正确读写配置
- [ ] **TC-15**: POST /api/open-folder 正确打开文件夹

### 5.2 异常验收

- [ ] **TC-16**: 请求参数缺失时返回 400 + 错误信息
- [ ] **TC-17**: 请求不存在的资源时返回 404
- [ ] **TC-18**: 内部错误时返回 500 且不暴露堆栈细节
- [ ] **TC-19**: 端口被占用时自动切换到下一个端口
- [ ] **TC-20**: 打开不存在的技能文件夹返回 404

### 5.3 启动验收

- [ ] **TC-21**: 首次启动自动创建 Data/ 目录和默认 data.json
- [ ] **TC-22**: 端口 18080 被占用时自动切换到 18081
- [ ] **TC-23**: 启动信息正确打印

### 5.4 测试覆盖率要求

- 单元测试覆盖率：100%
- 必须覆盖：每个 API 路由的正常响应和错误响应、CORS 头、端口查找逻辑
