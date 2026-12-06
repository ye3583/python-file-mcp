# Python 文件读写 MCP（入门示例）

用官方 Python 包 `mcp` 里的 **FastMCP** + **stdio**，做一个只能操作项目内 `sandbox/` 的本地文件 MCP Server。  
适合第一次接触 MCP：三个工具、路径沙箱、直接接到 Cursor。

## 目录结构

```text
.
├── pyproject.toml      # 依赖：mcp[cli]>=1.2,<2
├── server.py           # FastMCP 服务端（list_dir / read_file / write_file）
├── sandbox/
│   └── hello.txt       # 示例文件
└── README.md
```

## 环境要求

- Python 3.11+
- 本机已安装 `pip`（或 `uv`）

## 克隆仓库

```bash
git clone https://github.com/ye3583/python-file-mcp.git
cd python-file-mcp
git checkout main
```

仓库地址：https://github.com/ye3583/python-file-mcp

## 安装

在仓库根目录：

```bash
cd python-file-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

只用依赖、不装成包也可以：

```bash
pip install "mcp[cli]>=1.2,<2"
```

> 说明：当前教程固定在 `mcp` 1.x（`<2`）。2.x 把 FastMCP 改名为 MCPServer，API 有变化；入门先跟 1.x 学最省事。

## 本地运行

MCP 走 stdio：一般由 Cursor 拉起子进程，不要自己在终端里“空跑”后期望交互界面。

直接启动（stdio，适合被客户端调用）：

```bash
python server.py
# 或
python -m server
```

用官方 CLI 跑（同样是 stdio）：

```bash
PATH="$HOME/.local/bin:$PATH" mcp run server.py
```

快速自检路径沙箱（不启动完整会话）：

```bash
python -c "
from server import list_dir, read_file, write_file, _resolve_in_sandbox
print(list_dir('.'))
print(read_file('hello.txt')[:40])
print(write_file('notes/smoke.txt', 'ok'))
try:
    _resolve_in_sandbox('../README.md')
except ValueError as e:
    print('blocked:', e)
"
```

## 工具说明

所有路径都是**相对 `sandbox/`** 的相对路径；绝对路径、`..` 越界会被拒绝。

| 工具 | 作用 |
|------|------|
| `list_dir(path=".")` | 列出目录 |
| `read_file(path)` | 读文本文件 |
| `write_file(path, content)` | 写文本文件（自动创建父目录） |

## 接入 Cursor（mcp.json）

在 Cursor 的 MCP 配置里加入（把路径换成你本机的绝对路径）：

```json
{
  "mcpServers": {
    "python-file-mcp": {
      "command": "/绝对路径/到/python",
      "args": ["/绝对路径/到/python-file-mcp/server.py"],
      "cwd": "/绝对路径/到/python-file-mcp"
    }
  }
}
```

克隆到本机后的参考写法（按实际 Python / 仓库路径改）：

```json
{
  "mcpServers": {
    "python-file-mcp": {
      "command": "/usr/bin/python3",
      "args": ["/你的路径/python-file-mcp/server.py"],
      "cwd": "/你的路径/python-file-mcp"
    }
  }
}
```

若你用虚拟环境，把 `command` 换成：

```text
/你的路径/python-file-mcp/.venv/bin/python
```

配置保存后重启 MCP / Cursor，然后在对话里试：`list_dir` → `read_file("hello.txt")` → `write_file(...)`。

## 安全提示

这是学习用沙箱：只暴露 `sandbox/`。不要把沙箱根目录改成家目录或系统目录。
