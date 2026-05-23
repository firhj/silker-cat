import os
import json
import uuid
import socket
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path

try:
    from flask import Flask, request, jsonify, send_from_directory
except ImportError:
    print("Flask not installed. Please run: pip install flask pyyaml")
    import sys
    sys.exit(1)

try:
    import yaml
except ImportError:
    print("PyYAML not installed. Please run: pip install pyyaml")
    import sys
    sys.exit(1)

BASE_DIR = Path(__file__).parent.absolute()
DATA_DIR = BASE_DIR / 'Data'
DATA_FILE = DATA_DIR / 'skills-data.json'
LOCK = threading.Lock()

app_state = {}

DEFAULT_CATEGORY_RULES = {
    '开发工具': ['development', 'dev', 'coding', 'program', 'git', 'debug', 'ide', 'api', 'sdk', '开发', '编程', '代码', '调试', '测试', '前端', '后端', '构建'],
    '办公效率': ['productivity', 'office', 'document', 'write', 'note', 'calendar', 'task', 'todo', 'okr', '办公', '效率', '文档', '笔记', '日程', '任务', '待办', '审批'],
    '系统工具': ['system', 'tool', 'utility', 'shell', 'command', 'terminal', '系统', '工具', '磁盘', '文件'],
    '沟通协作': ['communication', 'chat', 'message', 'email', 'lark', 'feishu', 'slack', 'meeting', 'im', '沟通', '消息', '飞书', '会议', '协作', '邮箱'],
    '创意设计': ['design', 'creative', 'slide', 'presentation', 'visual', 'art', 'image', 'video', 'whiteboard', '设计', '创意', '幻灯片', '演示', '画板', '白板', '可视化', '视频'],
}

DEFAULT_CATEGORIES = [
    {'id': 'cat-all', 'name': '全部', 'sortOrder': 0, 'builtin': True},
    {'id': 'cat-dev', 'name': '开发工具', 'sortOrder': 1, 'builtin': True},
    {'id': 'cat-productivity', 'name': '办公效率', 'sortOrder': 2, 'builtin': True},
    {'id': 'cat-system', 'name': '系统工具', 'sortOrder': 3, 'builtin': True},
    {'id': 'cat-communication', 'name': '沟通协作', 'sortOrder': 4, 'builtin': True},
    {'id': 'cat-design', 'name': '创意设计', 'sortOrder': 5, 'builtin': True},
    {'id': 'cat-custom', 'name': '自定义分类', 'sortOrder': 6, 'builtin': True},
]

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False


def api_response(data=None, message='success', code=200):
    return jsonify({'code': code, 'message': message, 'data': data}), code


def api_error(message='error', code=400):
    return jsonify({'code': code, 'message': message, 'data': None}), code


def now_iso():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


# ========================
#  DATA PERSISTENCE LAYER
# ========================

def cleanup_old_saves():
    for old_file in DATA_DIR.glob('skills-data-*.json'):
        try:
            old_file.unlink()
        except Exception:
            pass


def init_data():
    global app_state
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    data = load_latest_data()
    if data:
        app_state = data
        cleanup_old_saves()
        _migrate_source_dir()
        save_data()
    else:
        app_state = {
            'version': '1.0',
            'updatedAt': now_iso(),
            'skillsRootPath': '',
            'config': {'language': 'zh-CN', 'autoCategoryRules': dict(DEFAULT_CATEGORY_RULES)},
            'categories': [dict(c) for c in DEFAULT_CATEGORIES],
            'skills': []
        }
        save_data()


def _migrate_source_dir():
    for skill in app_state.get('skills', []):
        if not skill.get('sourceDir') and skill.get('sourcePath'):
            skill['sourceDir'] = str(Path(skill['sourcePath']).parent)


def load_latest_data():
    save_files = sorted(DATA_DIR.glob('skills-data-*.json'), key=lambda f: f.stat().st_mtime, reverse=True)
    for f in save_files:
        try:
            with open(f, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
            if isinstance(data, dict) and 'skills' in data and 'categories' in data:
                print(f"Loaded latest save: {f.name}")
                return data
        except Exception:
            continue

    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, dict) and 'skills' in data and 'categories' in data:
                return data
        except Exception:
            pass

    return None


def load_data():
    global app_state
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if not isinstance(data, dict) or 'skills' not in data or 'categories' not in data:
            raise ValueError('Invalid data format')
        app_state = data
    except Exception:
        backup_data()
        app_state = {
            'version': '1.0',
            'updatedAt': now_iso(),
            'skillsRootPath': '',
            'config': {'language': 'zh-CN', 'autoCategoryRules': dict(DEFAULT_CATEGORY_RULES)},
            'categories': [dict(c) for c in DEFAULT_CATEGORIES],
            'skills': []
        }
        save_data()


def save_data():
    global app_state
    app_state['updatedAt'] = now_iso()
    with LOCK:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(app_state, f, ensure_ascii=False, indent=2)


def backup_data():
    if DATA_FILE.exists():
        bak = DATA_DIR / 'skills-data.json.bak'
        try:
            import shutil
            shutil.copy2(DATA_FILE, bak)
        except Exception:
            pass


# ========================
#  SKILL.md PARSER
# ========================

def parse_skill_md(file_path):
    file_path = Path(file_path)
    if not file_path.exists():
        return None

    try:
        content = file_path.read_text(encoding='utf-8')
    except Exception:
        return None

    lines = content.split('\n')
    yaml_lines = []
    in_yaml = False
    yaml_started = False

    for line in lines:
        stripped = line.rstrip()
        if stripped == '---' and not yaml_started:
            yaml_started = True
            in_yaml = True
            continue
        if stripped == '---' and yaml_started and in_yaml:
            in_yaml = False
            break
        if in_yaml:
            yaml_lines.append(line)

    if not yaml_started or not yaml_lines:
        return None

    yaml_text = '\n'.join(yaml_lines)
    try:
        parsed = yaml.safe_load(yaml_text)
    except yaml.YAMLError:
        return None

    if parsed is None or not isinstance(parsed, dict):
        return None

    skill_id = file_path.parent.name
    name = parsed.get('name', skill_id)
    description = parsed.get('description', '')

    return {
        'id': skill_id,
        'name': str(name) if name else skill_id,
        'description': str(description) if description else '',
        'version': str(parsed.get('version', '')),
        'category': '',
        'comment': '',
        'sourcePath': str(file_path),
        'sourceDir': str(file_path.parent),
        'importTime': now_iso(),
        'rawYaml': parsed
    }


def scan_folder(folder_path):
    folder_path = Path(folder_path)
    if not folder_path.exists():
        raise FileNotFoundError(f'Folder not found: {folder_path}')

    skills = []
    for root, dirs, files in os.walk(folder_path):
        for f in files:
            if f.lower() == 'skill.md':
                file_path = Path(root) / f
                skill = parse_skill_md(file_path)
                if skill:
                    skills.append(skill)
    return skills


# ========================
#  CATEGORY MANAGEMENT
# ========================

def _get_category_rules():
    return app_state['config'].get('autoCategoryRules', DEFAULT_CATEGORY_RULES)


def auto_categorize(skill):
    rules = _get_category_rules()
    name_lower = (skill.get('name', '') + ' ' + skill.get('description', '')).lower()

    for cat_name, keywords in rules.items():
        for kw in keywords:
            if kw.lower() in name_lower:
                return cat_name
    return '自定义分类'


def get_categories():
    return sorted(app_state['categories'], key=lambda c: c['sortOrder'])


def add_category(name):
    if not name or not name.strip():
        raise ValueError('Category name is required')
    name = name.strip()
    if any(c['name'] == name for c in app_state['categories']):
        raise ValueError('Category already exists')

    max_order = max((c['sortOrder'] for c in app_state['categories']), default=0)
    new_cat = {
        'id': 'cat-' + uuid.uuid4().hex[:8],
        'name': name,
        'sortOrder': max_order + 1,
        'builtin': False
    }
    app_state['categories'].append(new_cat)
    save_data()
    return new_cat


def update_category(cat_id, name):
    if not name or not name.strip():
        raise ValueError('Category name is required')

    cat = next((c for c in app_state['categories'] if c['id'] == cat_id), None)
    if not cat:
        raise ValueError('Category not found')

    name = name.strip()
    if any(c['name'] == name and c['id'] != cat_id for c in app_state['categories']):
        raise ValueError('Category name already exists')

    old_name = cat['name']
    cat['name'] = name

    for skill in app_state['skills']:
        if skill.get('category') == old_name:
            skill['category'] = name

    save_data()
    return cat


def delete_category(cat_id):
    cat = next((c for c in app_state['categories'] if c['id'] == cat_id), None)
    if not cat:
        raise ValueError('Category not found')

    old_name = cat['name']
    app_state['categories'] = [c for c in app_state['categories'] if c['id'] != cat_id]

    for skill in app_state['skills']:
        if skill.get('category') == old_name:
            skill['category'] = '自定义分类'

    save_data()


def reorder_categories(category_ids):
    for idx, cid in enumerate(category_ids):
        for cat in app_state['categories']:
            if cat['id'] == cid:
                cat['sortOrder'] = idx
                break
    save_data()


# ========================
#  SKILL MANAGEMENT
# ========================

def get_skills(category=None, keyword=None):
    skills = list(app_state['skills'])

    if category:
        skills = [s for s in skills if s.get('category') == category]

    if keyword:
        kw = keyword.lower()
        skills = [s for s in skills
                  if kw in s.get('name', '').lower()
                  or kw in s.get('description', '').lower()
                  or kw in s.get('comment', '').lower()]

    return skills


def get_skill(skill_id):
    for s in app_state['skills']:
        if s['id'] == skill_id:
            return s
    return None


def update_skill(skill_id, data):
    skill = get_skill(skill_id)
    if not skill:
        raise ValueError('Skill not found')

    for field in ['name', 'description', 'category', 'comment']:
        if field in data and data[field] is not None:
            skill[field] = data[field]

    save_data()
    return skill


def delete_skill(skill_id):
    skill = get_skill(skill_id)
    if not skill:
        raise ValueError('Skill not found')
    app_state['skills'] = [s for s in app_state['skills'] if s['id'] != skill_id]
    save_data()


def batch_delete_skills(skill_ids):
    skill_id_set = set(skill_ids)
    count = sum(1 for s in app_state['skills'] if s['id'] in skill_id_set)
    app_state['skills'] = [s for s in app_state['skills'] if s['id'] not in skill_id_set]
    save_data()
    return count


def import_skills_from_folder(folder_path):
    scanned = scan_folder(folder_path)
    existing_map = {s['id']: s for s in app_state['skills']}
    existing_ids = set(existing_map.keys())

    added = []
    updated = []

    for s in scanned:
        if s['id'] not in existing_ids:
            s['category'] = auto_categorize(s)
            app_state['skills'].append(s)
            existing_ids.add(s['id'])
            added.append(s)
        else:
            existing = existing_map[s['id']]
            existing['name'] = s['name']
            existing['description'] = s['description']
            existing['version'] = s.get('version', '')
            existing['sourcePath'] = s['sourcePath']
            existing['sourceDir'] = s.get('sourceDir', existing.get('sourceDir', ''))
            if not existing.get('category'):
                existing['category'] = auto_categorize(s)
            updated.append(existing)

    if not app_state.get('skillsRootPath'):
        app_state['skillsRootPath'] = folder_path

    save_data()
    return {
        'total': len(scanned),
        'added': len(added),
        'updated': len(updated),
        'removed': 0,
        'addedSkills': added,
        'updatedSkills': updated,
        'removedSkills': []
    }


def sync_skills(folder_path):
    scanned = scan_folder(folder_path)
    scanned_ids = {s['id'] for s in scanned}
    existing_map = {s['id']: s for s in app_state['skills']}
    existing_ids = set(existing_map.keys())

    added_ids = scanned_ids - existing_ids
    common_ids = scanned_ids & existing_ids
    removed_ids = existing_ids - scanned_ids

    added = []
    updated = []

    for s in scanned:
        if s['id'] in added_ids:
            s['category'] = auto_categorize(s)
            app_state['skills'].append(s)
            added.append(s)
        elif s['id'] in common_ids:
            existing = existing_map[s['id']]
            existing['name'] = s['name']
            existing['description'] = s['description']
            existing['version'] = s.get('version', '')
            existing['sourcePath'] = s['sourcePath']
            existing['sourceDir'] = s.get('sourceDir', existing.get('sourceDir', ''))
            if not existing.get('category'):
                existing['category'] = auto_categorize(s)
            updated.append(existing)

    removed = []
    for sid in removed_ids:
        s = existing_map[sid]
        removed.append(s)
        app_state['skills'] = [x for x in app_state['skills'] if x['id'] != sid]

    app_state['skillsRootPath'] = folder_path
    save_data()

    return {
        'total': len(scanned),
        'added': len(added),
        'updated': len(updated),
        'removed': len(removed),
        'addedSkills': added,
        'updatedSkills': updated,
        'removedSkills': removed
    }


# ========================
#  IMPORT / EXPORT
# ========================

def import_from_json(json_data):
    if not isinstance(json_data, dict):
        raise ValueError('Invalid import data format')
    if 'skills' not in json_data:
        raise ValueError('Missing skills field in import data')

    imported = 0
    skipped = 0
    existing_ids = {s['id'] for s in app_state['skills']}

    for skill in json_data['skills']:
        if not skill.get('id') or not skill.get('name'):
            continue
        if skill['id'] in existing_ids:
            skipped += 1
        else:
            skill.setdefault('category', '自定义分类')
            skill.setdefault('comment', '')
            skill.setdefault('description', '')
            skill.setdefault('sourcePath', '')
            skill.setdefault('sourceDir', '')
            skill.setdefault('importTime', now_iso())
            skill.pop('rawYaml', None)
            app_state['skills'].append(skill)
            existing_ids.add(skill['id'])
            imported += 1

    if 'categories' in json_data:
        existing_names = {c['name'] for c in app_state['categories']}
        max_order = max((c['sortOrder'] for c in app_state['categories']), default=0)
        for cat in json_data['categories']:
            cat_name = cat.get('name', '')
            if cat_name and cat_name not in existing_names:
                max_order += 1
                app_state['categories'].append({
                    'id': 'cat-' + uuid.uuid4().hex[:8],
                    'name': cat_name,
                    'sortOrder': max_order,
                    'builtin': False
                })
                existing_names.add(cat_name)

    save_data()
    return {'imported': imported, 'skipped': skipped}


def export_to_json():
    return {
        'version': app_state['version'],
        'exportedAt': now_iso(),
        'config': app_state['config'],
        'categories': [c for c in app_state['categories'] if c['id'] != 'cat-all'],
        'skills': app_state['skills']
    }


# ========================
#  OPEN FOLDER
# ========================

def _resolve_path(path_str):
    p = Path(path_str)
    if p.is_absolute():
        return p if p.exists() else None

    root = app_state.get('skillsRootPath', '')
    if root:
        root_parts = Path(root).parts
        path_parts = p.parts
        if len(path_parts) >= len(root_parts) and path_parts[:len(root_parts)] == root_parts:
            stripped = Path(*path_parts[len(root_parts):])
            candidate = BASE_DIR.parent / stripped
            if candidate.exists():
                return candidate

    candidate = BASE_DIR.parent / p
    if candidate.exists():
        return candidate

    return None


def _find_skill_dir(skill_id):
    for found in BASE_DIR.parent.rglob(skill_id):
        if found.is_dir():
            for child in found.iterdir():
                if child.is_file() and child.name.upper() == 'SKILL.MD':
                    return str(found)
    return None


def open_skill_folder(skill_id):
    skill = get_skill(skill_id)
    if not skill:
        raise ValueError('Skill not found')

    folder = None

    source_dir = skill.get('sourceDir', '')
    if source_dir:
        resolved = _resolve_path(source_dir)
        if resolved and resolved.is_dir():
            folder = str(resolved)

    if folder is None:
        source_path = skill.get('sourcePath', '')
        if source_path:
            resolved = _resolve_path(source_path)
            if resolved and resolved.is_file():
                folder = str(resolved.parent)

    if folder is None:
        root_path = app_state.get('skillsRootPath', '')
        if root_path:
            base = _resolve_path(root_path)
            if base is None:
                base = BASE_DIR.parent / root_path
            candidates = [
                base / '.agents' / 'skills' / skill_id,
                base / 'skills' / skill_id,
                base / skill_id,
            ]
            for candidate in candidates:
                if candidate.is_dir():
                    folder = str(candidate)
                    break

    if folder is None:
        folder = _find_skill_dir(skill_id)

    if folder is None:
        raise ValueError(
            'Folder path not available or does not exist. '
            'Please use "Enter Path Scan" to import skills with absolute paths for folder access.'
        )

    subprocess.Popen(['explorer', folder])
    return True


# ========================
#  FLASK API ROUTES
# ========================

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    return response


@app.route('/api/skills', methods=['GET'])
def route_get_skills():
    try:
        category = request.args.get('category')
        keyword = request.args.get('keyword')
        skills = get_skills(category, keyword)
        return api_response({'skills': skills, 'total': len(skills)})
    except Exception as e:
        return api_error(str(e))


@app.route('/api/skills/<skill_id>', methods=['GET'])
def route_get_skill(skill_id):
    try:
        skill = get_skill(skill_id)
        if not skill:
            return api_error('Skill not found', 404)
        return api_response(skill)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/skills/<skill_id>', methods=['PUT'])
def route_update_skill(skill_id):
    try:
        data = request.get_json(force=True)
        skill = update_skill(skill_id, data)
        return api_response(skill)
    except ValueError as e:
        return api_error(str(e), 404)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/skills/<skill_id>', methods=['DELETE'])
def route_delete_skill(skill_id):
    try:
        delete_skill(skill_id)
        return api_response({'id': skill_id})
    except ValueError as e:
        return api_error(str(e), 404)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/skills/batch-delete', methods=['POST'])
def route_batch_delete():
    try:
        data = request.get_json(force=True)
        ids = data.get('ids', [])
        count = batch_delete_skills(ids)
        return api_response({'deleted': count})
    except Exception as e:
        return api_error(str(e))


@app.route('/api/scan', methods=['POST'])
def route_scan():
    try:
        data = request.get_json(force=True)
        folder_path = data.get('folderPath', '')
        sync_mode = data.get('sync', False)
        if not folder_path:
            return api_error('folderPath is required')
        if sync_mode:
            result = sync_skills(folder_path)
        else:
            result = import_skills_from_folder(folder_path)
        return api_response(result)
    except FileNotFoundError as e:
        return api_error(str(e), 404)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/scan-files', methods=['POST'])
def route_scan_files():
    try:
        data = request.get_json(force=True)
        files = data.get('files', [])
        if not files:
            return api_error('files is required')

        incoming = []
        for f in files:
            file_path = f.get('path', '')
            content = f.get('content', '')
            if not content:
                continue
            lines = content.split('\n')
            yaml_lines = []
            in_yaml = False
            yaml_started = False
            for line in lines:
                stripped = line.rstrip()
                if stripped == '---' and not yaml_started:
                    yaml_started = True
                    in_yaml = True
                    continue
                if stripped == '---' and yaml_started and in_yaml:
                    in_yaml = False
                    break
                if in_yaml:
                    yaml_lines.append(line)
            if not yaml_started or not yaml_lines:
                continue
            yaml_text = '\n'.join(yaml_lines)
            try:
                parsed = yaml.safe_load(yaml_text)
            except yaml.YAMLError:
                continue
            if parsed is None or not isinstance(parsed, dict):
                continue

            folder_name = Path(file_path).parent.name
            name = parsed.get('name', folder_name)
            description = parsed.get('description', '')

            skill = {
                'id': folder_name,
                'name': str(name) if name else folder_name,
                'description': str(description) if description else '',
                'version': str(parsed.get('version', '')),
                'category': '',
                'comment': '',
                'sourcePath': file_path,
                'sourceDir': str(Path(file_path).parent),
                'importTime': now_iso(),
                'rawYaml': parsed
            }
            incoming.append(skill)

        existing_ids = {s['id'] for s in app_state['skills']}
        added = []
        updated = []

        for skill in incoming:
            if skill['id'] not in existing_ids:
                skill['category'] = auto_categorize(skill)
                app_state['skills'].append(skill)
                existing_ids.add(skill['id'])
                added.append(skill)
            else:
                existing = next(s for s in app_state['skills'] if s['id'] == skill['id'])
                existing['name'] = skill['name']
                existing['description'] = skill['description']
                existing['version'] = skill.get('version', '')
                new_path = skill['sourcePath']
                if Path(new_path).is_absolute() or not existing.get('sourcePath') or not Path(existing['sourcePath']).is_absolute():
                    existing['sourcePath'] = new_path
                new_dir = skill.get('sourceDir', '')
                if Path(new_dir).is_absolute() or not existing.get('sourceDir') or not Path(existing['sourceDir']).is_absolute():
                    existing['sourceDir'] = new_dir
                if not existing.get('category'):
                    existing['category'] = auto_categorize(skill)
                updated.append(existing)

        save_data()
        return api_response({
            'total': len(incoming),
            'added': len(added),
            'updated': len(updated),
            'removed': 0,
            'addedSkills': added,
            'updatedSkills': updated,
            'removedSkills': []
        })
    except Exception as e:
        return api_error(str(e))


@app.route('/api/import', methods=['POST'])
def route_import():
    try:
        data = request.get_json(force=True)
        result = import_from_json(data)
        return api_response(result)
    except ValueError as e:
        return api_error(str(e))
    except Exception as e:
        return api_error(str(e))


@app.route('/api/export', methods=['GET'])
def route_export():
    try:
        data = export_to_json()
        return api_response(data)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/categories', methods=['GET'])
def route_get_categories():
    try:
        cats = get_categories()
        return api_response({'categories': cats})
    except Exception as e:
        return api_error(str(e))


@app.route('/api/categories', methods=['POST'])
def route_add_category():
    try:
        data = request.get_json(force=True)
        name = data.get('name', '')
        cat = add_category(name)
        return api_response(cat)
    except ValueError as e:
        return api_error(str(e))
    except Exception as e:
        return api_error(str(e))


@app.route('/api/categories/<cat_id>', methods=['PUT'])
def route_update_category(cat_id):
    try:
        data = request.get_json(force=True)
        name = data.get('name', '')
        cat = update_category(cat_id, name)
        return api_response(cat)
    except ValueError as e:
        return api_error(str(e), 404)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/categories/<cat_id>', methods=['DELETE'])
def route_delete_category(cat_id):
    try:
        delete_category(cat_id)
        return api_response({'id': cat_id})
    except ValueError as e:
        return api_error(str(e), 404)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/categories/reorder', methods=['PUT'])
def route_reorder_categories():
    try:
        data = request.get_json(force=True)
        category_ids = data.get('categoryIds', [])
        reorder_categories(category_ids)
        return api_response({'success': True})
    except Exception as e:
        return api_error(str(e))


@app.route('/api/config', methods=['GET'])
def route_get_config():
    try:
        config = dict(app_state['config'])
        config['skillsRootPath'] = app_state.get('skillsRootPath', '')
        return api_response(config)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/config', methods=['PUT'])
def route_update_config():
    try:
        data = request.get_json(force=True)
        app_state['config'].update(data)
        save_data()
        return api_response(app_state['config'])
    except Exception as e:
        return api_error(str(e))


@app.route('/api/open-folder', methods=['POST'])
def route_open_folder():
    try:
        data = request.get_json(force=True)
        skill_id = data.get('skillId', '')
        open_skill_folder(skill_id)
        return api_response({'success': True})
    except ValueError as e:
        return api_error(str(e), 404)
    except Exception as e:
        return api_error(str(e))


@app.route('/api/save-on-close', methods=['POST'])
def route_save_on_close():
    try:
        cleanup_old_saves()
        if DATA_FILE.exists():
            try:
                DATA_FILE.unlink()
            except Exception:
                pass
        ts = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        filename = f'skills-data-{ts}.json'
        filepath = DATA_DIR / filename
        app_state['updatedAt'] = now_iso()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(app_state, f, ensure_ascii=False, indent=2)
        return api_response({'filename': filename})
    except Exception as e:
        return api_error(str(e))


@app.route('/')
def serve_index():
    return send_from_directory(str(BASE_DIR), 'index.html')


@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return api_error('Not found', 404)
    return send_from_directory(str(BASE_DIR), 'index.html')


@app.errorhandler(500)
def server_error(e):
    return api_error('Internal server error', 500)


# ========================
#  STARTUP
# ========================

def find_available_port(start_port=18080, max_attempts=10):
    for port in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            try:
                sock.bind(('127.0.0.1', port))
                return port
            except OSError:
                continue
    raise RuntimeError(f'No available port from {start_port} to {start_port + max_attempts - 1}')


def main():
    print("=" * 50)
    print("  Silker Cat Skill Manager v1.0")
    print("=" * 50)

    print("Initializing data...")
    init_data()
    print(f"Data loaded ({len(app_state['skills'])} skills in {len(app_state['categories'])} categories)")

    port = find_available_port()
    url = f"http://127.0.0.1:{port}"
    print(f"\n  Server: {url}")
    print("  Press Ctrl+C to stop\n")
    print("=" * 50)

    app.run(host='127.0.0.1', port=port, debug=False)


if __name__ == '__main__':
    main()
