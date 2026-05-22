# API测试缺陷管理系统 - 部署指南

## 快速部署（推荐）

### 第一步：安装依赖
双击运行 `deploy.bat`，自动检测并安装 Python 和 Node.js 依赖。

### 第二步：启动服务
双击运行 `start.bat`，自动启动后端和前端服务。

### 第三步：访问
打开浏览器访问 http://localhost:5173

---

## 手动部署

### 1. 环境要求
- Python 3.11+
- Node.js 18+
- npm

### 2. 安装后端
```bash
cd project/backend
pip install -r requirements.txt
```

### 3. 安装前端
```bash
cd project/frontend
npm install
```

### 4. 启动服务
```bash
# 后端
cd project/backend
python -m uvicorn app.main:app --reload --port 8000

# 前端（新窗口）
cd project/frontend
npm run dev
```

---

## 默认账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |
| tester01 | 123456 | 测试人员 |
| developer01 | 123456 | 开发人员 |

---

## 数据说明

- 默认使用 SQLite 数据库（无需额外安装）
- 数据库文件：`project/backend/defect_management.db`
- 如需切换 PostgreSQL，修改 `project/backend/app/database.py` 中的 `DATABASE_URL`

---

## 文件结构

```
项目根目录/
├── deploy.bat          # 一键部署脚本
├── start.bat           # 启动脚本
├── README.md           # 本文件
└── 琚佹硥py/project/
    ├── backend/        # 后端代码
    ├── frontend/       # 前端代码
    └── docs/           # 文档
```