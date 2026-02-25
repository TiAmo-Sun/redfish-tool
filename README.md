# Redfish 服务器管理工具

基于 Redfish 协议的服务器管理工具，支持单次查询测试、可视化选择参数、批量 IP 执行，并导出可复用的 Python 脚本。

## 功能特性

- 单次查询测试：测试单个服务器的 Redfish API
- JSON 可视化：树形展示 JSON 数据，支持多选参数
- 批量查询：支持多个 IP 批量查询
- 结果导出：支持 CSV/JSON 格式导出
- 脚本导出：生成可独立运行的 Python 脚本

## 快速开始

### 1. 安装后端依赖

```bash
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

### 3. 构建前端

```bash
npm run build
```

### 4. 启动服务

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

或使用启动脚本（Windows）：

```bash
start_backend.bat
```

### 5. 访问应用

打开浏览器访问：http://localhost:8000

## 使用说明

### 单次查询测试

1. 输入服务器 IP 地址
2. 输入 Redfish API 路径（使用 `{{ip}}` 作为 IP 占位符）
3. 输入用户名和密码
4. 点击"执行测试"
5. 在 JSON 树形展示区勾选需要的参数

### 批量查询

1. 输入多个 IP 地址（支持逗号、空格、换行分隔）或上传文件
2. 系统自动使用上次单次查询选中的参数
3. 点击"执行批量查询"
4. 查看结果表格，支持导出 CSV/JSON

### 脚本导出

1. 导出的 Python 脚本可独立运行
2. 将脚本与 `ip.txt` 文件放在同一目录
3. 运行脚本：`python redfish_query_xxx.py`
4. 脚本会提示输入密码，或通过环境变量设置

## 项目结构

```
redfish_web/
├── backend/                 # FastAPI 后端
│   ├── main.py             # 主入口
│   ├── routers/            # API 路由
│   ├── services/           # 业务逻辑
│   └── utils/              # 工具函数
├── frontend/               # Vue3 前端
│   ├── src/
│   │   ├── views/          # 页面组件
│   │   ├── components/     # 公共组件
│   │   ├── router/         # 路由配置
│   │   └── api/            # API 调用
│   └── dist/              # 构建产物
├── dist/                   # 前端静态文件
├── requirements.txt        # Python 依赖
└── ip.txt.example         # IP 列表示例
```

## API 文档

启动服务后访问：http://localhost:8000/docs

## 技术栈

- 后端：Python 3.9+, FastAPI, Uvicorn, Requests, jsonpath-ng
- 前端：Vue 3, Element Plus, Axios, Vite

## 注意事项

- 密码仅在内存传输，不存储
- 支持忽略 SSL 证书验证（内网自签名证书）
- 批量查询采用串行执行，无并发压力
