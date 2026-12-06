"""本地文件读写 MCP Server（仅限项目内 sandbox/）。

用官方 mcp 包里的 FastMCP + stdio，方便接到 Cursor。
学习要点：工具函数 = MCP tools；路径校验防止目录穿越。
"""

from __future__ import annotations

from pathlib import Path

from mcp.server.fastmcp import FastMCP

# 沙箱根目录：所有读写都必须落在这里面
SANDBOX = (Path(__file__).resolve().parent / "sandbox").resolve()

mcp = FastMCP("python-file-mcp")


def _resolve_in_sandbox(path: str) -> Path:
    """把相对路径解析到 sandbox 内；拒绝绝对路径与 .. 越界。"""
    # 禁止绝对路径（否则可直接指向 /etc 等）
    raw = Path(path)
    if raw.is_absolute():
        raise ValueError(f"不允许绝对路径: {path!r}，请使用相对 sandbox 的路径")

    # resolve() 会展开 .. 与符号链接，便于用 is_relative_to 做边界检查
    target = (SANDBOX / raw).resolve()
    if not target.is_relative_to(SANDBOX):
        raise ValueError(f"路径越出 sandbox/: {path!r}")
    return target


@mcp.tool()
def list_dir(path: str = ".") -> str:
    """列出 sandbox 下某个目录的内容（默认当前沙箱根）。"""
    directory = _resolve_in_sandbox(path)
    if not directory.exists():
        raise FileNotFoundError(f"目录不存在: {path}")
    if not directory.is_dir():
        raise NotADirectoryError(f"不是目录: {path}")

    entries: list[str] = []
    for child in sorted(directory.iterdir(), key=lambda p: p.name.lower()):
        kind = "dir" if child.is_dir() else "file"
        rel = child.relative_to(SANDBOX).as_posix()
        entries.append(f"{kind}\t{rel}")
    return "\n".join(entries) if entries else "(空目录)"


@mcp.tool()
def read_file(path: str) -> str:
    """读取 sandbox 内的文本文件。"""
    file_path = _resolve_in_sandbox(path)
    if not file_path.exists():
        raise FileNotFoundError(f"文件不存在: {path}")
    if not file_path.is_file():
        raise IsADirectoryError(f"不是文件: {path}")
    return file_path.read_text(encoding="utf-8")


@mcp.tool()
def write_file(path: str, content: str) -> str:
    """写入 sandbox 内的文本文件；必要时自动创建父目录。"""
    file_path = _resolve_in_sandbox(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")
    rel = file_path.relative_to(SANDBOX).as_posix()
    return f"已写入 {rel}（{len(content.encode('utf-8'))} 字节）"


def main() -> None:
    # 确保沙箱目录存在（首次 clone 后也应已有 sample）
    SANDBOX.mkdir(parents=True, exist_ok=True)
    # Cursor / MCP 客户端会以子进程启动本脚本，默认走 stdio
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
