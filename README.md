# 基于Python的微服务API测试缺陷管理系统

## 技术栈

### 后端

- Python 3.11
- FastAPI 0.104.1
- SQLAlchemy 2.0.25
- PostgreSQL 15
- JWT认证 (python-jose)
- 密码加密 (passlib[bcrypt])

### 前端

- Vue.js 3.4
- Vite 5.0
- Element Plus 2.4
- Axios 1.6
- ECharts 5.4
- Pinia (状态管理)
- Vue Router 4

## 项目结构

```
project/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 应用入口
│   │   ├── database.py      # 数据库配置
│   │   ├── models/          # SQLAlchemy 数据模型
│   │   ├── routers/         # API 路由
│   │   ├── schemas/         # Pydantic 模型
│   │   └── utils/           # 工具函数（认证等）
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/           # 页面组件
│   │   ├── components/      # 公共组件
│   │   ├── router/          # 路由配置
│   │   ├── store/           # 状态管理
│   │   ├── api/             # API 接口封装
│   │   └── assets/          # 样式资源
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 启动方式

### 1. 数据库准备

安装 PostgreSQL 15，创建数据库：

```sql
CREATE DATABASE api_defect_db;
```

### 2. 后端启动

```bash
cd project/backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动服务（默认端口 8000）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 前端启动

```bash
cd project/frontend

# 安装依赖
npm install

# 启动开发服务器（默认端口 3000）
npm run dev
```

### 4. 访问系统

- 前端页面：http://localhost:3000
- 后端API文档：http://localhost:8000/docs

### 默认账号

| 用户名      | 密码     | 角色     |
| ----------- | -------- | -------- |
| admin       | admin123 | 管理员   |
| tester01    | 123456   | 测试人员 |
| developer01 | 123456   | 开发人员 |

## 功能模块

1. **用户登录与权限校验** - JWT认证，角色权限控制
2. **工作台** - 数据概览，缺陷趋势，模块分布
3. **项目管理** - 项目CRUD，筛选，分页
4. **模块管理** - 服务模块维护，接口前缀配置
5. **测试用例管理** - 用例CRUD，按项目/模块/方法筛选
6. **执行记录** - 执行结果记录，外部结果导入（Postman/pytest）
7. **缺陷管理** - 缺陷全生命周期管理，状态流转，评论协同
8. **统计报表** - 缺陷分布，趋势分析，模块统计，导出
9. **系统设置** - 用户管理，角色权限配置
