# Silker Cat

**让你的技能数据库保持丝滑整洁 🐱**

技能目录管理器 — 从本地 SKILL.md 批量导入，一键分类管理，快速导航到源文件夹。

[简体中文](#简体中文) · [English](#english)

---

## 简体中文

### 什么是 Silker Cat？

Silker Cat 是一个专为 AI 编码助手生态打造的**技能目录管理器**。如果你每天都在和 Trae、Claude Code、Cursor 这类 agent-first 编辑器打交道，你的 `.agents/skills/` 目录下一定会积累大量技能文件。Silker Cat 帮你：

- 批量扫描导入所有 `SKILL.md`
- 自动按关键词归类到预设分类（开发工具、办公效率、系统工具、沟通协作、创意设计）
- 支持自定义分类与拖拽排序
- 点击"打开文件夹"一键定位到技能源码目录
- 全搜索支持，按名称/描述/备注快速筛选

一切都在本地运行，一个 Flask 后端 + 一个 Vue 单页应用，开箱即用。

### 为什么叫 Silker Cat？

Silker → "Silk"（丝绸） + "Skill"（技能）。我们希望你的技能仓库像丝绸一样丝滑顺畅，干净整洁，触手可及。就像猫喜欢把玩具整理得整整齐齐一样 🐱。

### 功能特性

| 功能 | 说明 |
|---|---|
| **批量扫描导入** | 自动递归遍历目录，收集所有 `SKILL.md` |
| **自动分类** | 基于关键词规则自动分配到预设分类，也支持手动编辑 |
| **完整路径记录** | 每个技能记录 `sourcePath` + `sourceDir`，永远知道文件在哪里 |
| **一键打开文件夹** | Windows 上直接调用 `explorer` 定位到技能目录 |
| **全文搜索** | 搜索技能名称、描述、备注，实时过滤 |
| **自定义分类** | 增删改分类，拖拽排序，灵活组织你的技能库 |
| **导出导入** | 支持 JSON 格式全量导出 / 导入 |
| **响应式布局** | 基于 Element Plus，适配不同屏幕尺寸 |
| **双语支持** | 内置简体中文 / English 切换 |

### 快速开始

**前置要求:** Python 3.8+，pip。

```bash
# 克隆项目
git clone <your-repo-url>
cd "Silker Cat"

# 安装依赖
pip install -r requirements.txt

# 启动服务
python server.py
```

服务默认运行在 `http://127.0.0.1:18080`，打开浏览器访问即可。

### 导入技能

Silker Cat 支持三种导入方式：

1. **选择文件夹** — 通过浏览器 `webkitdirectory` API 选择包含技能的根目录，直接读取文件并上传
2. **输入路径扫描** — 在服务端直接输入本地完整路径（比如 `C:\Users\you\.trae\skills`），由后端递归扫描
3. **从 JSON 导入** — 导入之前导出的技能数据

推荐导入 Trae 的 `.agents/skills/` 目录，扫描一次即可一键管理所有已有技能。

### 项目结构

```
Silker Cat/
├── server.py              # Flask 后端服务（入口）
├── index.html             # Vue 3 + Element Plus 前端单页应用
├── requirements.txt       # Python 依赖
├── Data/                  # 数据存储目录（JSON）
│   └── skills-data.json   # 技能数据文件（自动生成）
├── start.bat              # Windows 一键启动脚本
└── README.md              # 本文件
```

### 技术栈

| 层级 | 技术 |
|---|---|
| 后端 | Flask (Python) |
| 前端 | Vue 3 + Element Plus (CDN 加载，无需打包) |
| 数据存储 | JSON 文件（无数据库依赖） |
| 技能解析 | PyYAML 解析 SKILL.md 头部 YAML 前置 |

### 使用流程

1. 启动服务 → 打开浏览器
2. 点击"导入" → 选择"输入路径扫描"
3. 输入你的技能根目录（例如 `C:\Users\your-name\Workspace\Trae Workplace`）
4. 点击扫描 → 等待结果确认
5. 开始浏览、搜索、管理你的技能
6. 点击任意技能行的"打开文件夹" → 直接在文件管理器中打开

### 开发

如果你想要修改代码，直接编辑 `index.html` 或 `server.py` 即可。前端使用 CDN 加载 Vue 和 Element Plus，不需要 npm 打包，可以直接刷新浏览器看效果。

重启服务即可加载修改后的后端代码。

---

## English

### What is Silker Cat?

Silker Cat is a **skill catalog manager** built for the AI coding assistant ecosystem. If you work daily with agent-first editors like Trae, Claude Code, or Cursor, your `.agents/skills/` directory will inevitably accumulate dozens of skill files. Silker Cat helps you:

- Batch scan and import all `SKILL.md` files
- Auto-categorize skills by keyword rules (Development, Productivity, System Tools, Communication, Design)
- Support custom categories with drag-and-drop reordering
- One-click "Open Folder" to navigate directly to the skill source directory
- Full-text search across name, description, and comments

Everything runs locally: a Flask backend + a Vue SPA, ready to use out of the box.

### Why "Silker Cat"?

Silker → "Silk" + "Skill". We want your skill repository to be as smooth and silky as silk — clean, organized, and always at your fingertips. Just like a cat who likes to keep its toys tidy 🐱.

### Features

| Feature | Description |
|---|---|
| **Batch Scan & Import** | Recursively scan directories and collect all `SKILL.md` files |
| **Auto Categorization** | Auto-assign to categories based on keyword rules, editable manually |
| **Full Path Tracking** | Every skill records `sourcePath` + `sourceDir`, never lose track of files |
| **One-Click Folder Open** | Call `explorer` directly on Windows to open the skill directory |
| **Full-Text Search** | Search across name, description, and comments with real-time filtering |
| **Custom Categories** | Add/remove/edit categories, drag-and-drop reordering |
| **Import / Export** | Full JSON export / import support |
| **Responsive Layout** | Built on Element Plus, adapts to different screen sizes |
| **i18n Ready** | Built-in Simplified Chinese / English switching |

### Quick Start

**Prerequisites:** Python 3.8+, pip.

```bash
# Clone the repository
git clone <your-repo-url>
cd "Silker Cat"

# Install dependencies
pip install -r requirements.txt

# Start the server
python server.py
```

The server runs on `http://127.0.0.1:18080` by default. Open it in your browser and you're ready to go.

### Importing Skills

Silker Cat supports three import methods:

1. **Choose Folder** — Use the browser's `webkitdirectory` API to select the root directory containing skills, reads files directly in the browser
2. **Enter Path Scan** — Input the full local path on the server (e.g., `C:\Users\you\.trae\skills`), scanned recursively by the backend
3. **Import from JSON** — Import previously exported skill data

We recommend importing Trae's `.agents/skills/` directory. One scan and you can manage all existing skills with one click.

### Project Structure

```
Silker Cat/
├── server.py              # Flask backend server (entry point)
├── index.html             # Vue 3 + Element Plus single-page frontend
├── requirements.txt       # Python dependencies
├── Data/                  # Data directory (JSON storage)
│   └── skills-data.json   # Skills data file (auto-generated)
├── start.bat              # One-click startup script for Windows
└── README.md              # This file
```

### Tech Stack

| Layer | Tech |
|---|---|
| Backend | Flask (Python) |
| Frontend | Vue 3 + Element Plus (loaded via CDN, no build required) |
| Data Storage | JSON file (no database dependency) |
| Skill Parsing | PyYAML parses YAML frontmatter in SKILL.md |

### Workflow

1. Start server → open browser
2. Click **Import** → select **Enter Path Scan**
3. Enter your skill root directory (e.g., `C:\Users\your-name\Workspace\Trae Workplace`)
4. Click **Scan** → confirm the result
5. Start browsing, searching, and managing your skills
6. Click **Open Folder** on any skill → opens directly in File Explorer

### Development

If you want to modify the code, just edit `index.html` or `server.py` directly. The frontend loads Vue and Element Plus via CDN — no npm build step required, just refresh the browser to see changes. Restart the server to pick up backend changes.
