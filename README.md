
# Insight AI

一个基于 FastAPI 的高性能 AI 问答服务，提供聊天 API 和 Web UI 界面，支持多种 AI 模型。

## 功能特性

- 🚀 基于 FastAPI 的高性能 API 服务
- 💬 实时聊天流式响应
- 🌐 现代化的 Web UI 界面
- 🔧 支持多种 AI 模型集成
- 📚 文档处理和嵌入支持
- 🐳 Docker 容器化部署

## 快速开始

### 环境要求

- Python 3.10+
- Conda (推荐)

### 安装依赖

#### 创建主环境
```bash
conda create -n ai-insight python=3.10 -c conda-forge -c defaults -y
```

#### 创建嵌入 API 环境
```bash
conda create -n embedding_api python=3.10 -c conda-forge -c defaults -y
pip install fastapi uvicorn sentence-transformers pydantic
```

#### 安装项目依赖

激活环境后安装依赖：
```bash
pip install -r requirements.txt
```

### 启动服务

#### 使用启动脚本

```bash
chmod +x run.sh
./run.sh
```

启动脚本将运行 Uvicorn 服务器，默认端口 8000。

#### 手动启动

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 访问服务

- **API 服务**: http://localhost:8000
- **健康检查**: http://localhost:8000/health
- **Web UI**: 打开 `webui/index.html` 在浏览器中

## API 使用

### 聊天接口

#### POST /api/v1/chat

发送问题并获取 AI 回答。

**请求体:**
```json
{
  "question": "你的问题是？"
}
```

**响应:**
```json
{
  "question": "你的问题是？",
  "answer": "AI 的回答",
  "model_used": "使用的模型"
}
```

#### GET /api/chat

流式聊天接口。

**参数:**
- `message`: 聊天消息

### 健康检查

#### GET /health

检查服务状态。

## Web UI 使用

1. 打开 `webui/index.html` 文件
2. 在输入框中输入问题
3. 点击发送或按 Enter
4. 查看 AI 的实时回复

## 项目结构

```
insight-ai/
├── app/
│   ├── api/           # API 相关模块
│   ├── core/          # 核心服务
│   ├── models/        # 数据模型
│   ├── config.py      # 配置文件
│   └── main.py        # FastAPI 应用入口
├── webui/             # Web 前端界面
├── devops/            # 部署配置
├── requirements.txt   # Python 依赖
├── run.sh            # 启动脚本
└── README.md         # 项目文档
```

## 配置

编辑 `app/config.py` 文件来配置 AI 模型、API 密钥等。

## Docker 部署

使用 Docker Compose 进行容器化部署：

```bash
cd devops
docker-compose up -d
```

## 开发

### 运行测试

```bash
python -m pytest
```

#### 测试本地服务 (默认)
python test/test_api.py

#### 指定自定义 URL
python test/test_api.py --url http://your-server:8000

#### 保存结果到文件
python test/test_api.py --output test_results.json

#### 静默模式 (只输出最终结果)
python test/test_api.py --quiet

### 代码格式化

```bash
black .
isort .
```

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

本项目采用 MIT 许可证。