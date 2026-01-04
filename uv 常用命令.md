以下是一份**详细 `uv` 常用命令手册**（基于 `uv 0.9.21`，发布于 2025-12-30），按 **基础功能** 和 **高级功能** 两大部分整理，贴合你使用 PowerShell 的实际环境（如 `PS E:\workspace_qiuye\Course_FastAPI>`），并特别包含 **更换阿里源、切换 Python 版本、虚拟环境管理** 等高频需求。

> ✅ 注：`uv` 是由 Astral 开发的超高速 Python 包工具（`pip`/`venv`/`pip-tools` 替代品），兼容 `pip` CLI，但性能提升 10–100 倍，支持 `pyproject.toml`、锁定文件、虚拟环境等。

---

## 📘 一、基础功能（日常开发高频使用）

### 1. 查看版本与帮助
```powershell
uv --version
# 输出：uv 0.9.21 (0dc9556ad 2025-12-30)

uv --help
uv help          # 同上
uv help install  # 查看 install 子命令帮助
```

---

### 2. 配置镜像源（如阿里云源）

`uv` 支持通过环境变量或配置文件设置 index-url（类似 `pip` 的 `-i`）。

#### ✅ 临时使用阿里源（单次命令）
```powershell
uv pip install requests -i https://mirrors.aliyun.com/pypi/simple/
```

#### ✅ 永久设置阿里源（推荐）

##### 方法一：设置环境变量（PowerShell）
```powershell
# 当前会话生效
$env:UV_INDEX_URL = "https://mirrors.aliyun.com/pypi/simple/"

# 永久写入用户环境变量（重启 PowerShell 生效）
[Environment]::SetEnvironmentVariable("UV_INDEX_URL", "https://mirrors.aliyun.com/pypi/simple/", "User")
```

> ✅ 验证是否生效：
> ```powershell
> $env:UV_INDEX_URL
> ```

##### 方法二：写入配置文件（跨平台通用）
`uv` 会读取 `~/.config/uv/uv.toml`（Windows 是 `%USERPROFILE%\.config\uv\uv.toml`）

```powershell
# 创建配置目录与文件
mkdir -Force "$env:USERPROFILE\.config\uv"
@"
[index]
url = "https://mirrors.aliyun.com/pypi/simple/"
"@ | Out-File "$env:USERPROFILE\.config\uv\uv.toml" -Encoding utf8
```

> ⚠️ 注意：`uv` 不支持 `.pypirc`，只认 `uv.toml` 和环境变量。

---

### 3. Python 版本管理（需配合 `uv python`）

> 🔔 `uv python` 是 `uv` 0.5+ 新增的 Python 安装与版本管理功能（类似 `pyenv`，但更快）。

#### ✅ 查看已安装的 Python 版本
```powershell
uv python list
# 输出示例：
#   cpython-3.11.9 (E:\Python311\python.exe) (default)
#   cpython-3.10.13 (E:\Python310\python.exe)
#   cpython-3.12.3 (E:\Python312\python.exe)
```

#### ✅ 安装指定 Python 版本（自动下载预编译二进制）
```powershell
uv python install 3.10      # 安装最新 3.10.x
uv python install 3.12.3    # 精确版本
uv python install 3.13      # 尝鲜版（如有）
```

> 📌 默认安装路径：`%USERPROFILE%\.local\uv\python\`
> 支持 `--python-platform windows` / `--arch x86_64` 等（Windows 默认 x64）

#### ✅ 切换全局默认 Python（影响 `uv run`、`uv venv` 等）
```powershell
uv python pin 3.10          # 将当前目录设为使用 3.10（写入 .python-version）
uv python pin 3.12 --global # 全局默认设为 3.12
```

> ✅ 查看当前生效版本：
> ```powershell
> uv python find
> # 或
> Get-Content .python-version  # 若存在
> ```

> 💡 提示：`uv python pin` 本质是生成/修改 `.python-version` 文件，类似 `pyenv`。

---

### 4. 虚拟环境管理（`uv venv` / `uv run`）

#### ✅ 创建虚拟环境（自动使用当前 `uv python find` 的版本）
```powershell
# 默认创建 `.venv` 目录（推荐）
uv venv

# 指定路径 & Python 版本
uv venv ./myenv --python 3.10

# 使用系统已有 Python 解释器路径
uv venv --python E:\Python311\python.exe
```

#### ✅ 激活虚拟环境（PowerShell）
```powershell
# uv 本身不激活，需手动
.\.venv\Scripts\Activate.ps1
# 或
myenv\Scripts\Activate.ps1
```

> ✅ 建议：将 `.\.venv\Scripts\Activate.ps1` 加入快捷别名：
> ```powershell
> Set-Alias av .\.venv\Scripts\Activate.ps1
> ```

#### ✅ 查看虚拟环境（列出所有项目下 `.venv` 及其 Python 版本）
```powershell
# uv 无直接 list venv 命令，但可用：
dir -Recurse -Directory -Filter ".venv" | ForEach-Object {
    "$($_.FullName) -> $(& $_.FullName\Scripts\python.exe --version 2>$null)"
}
```

> 🔍 更优雅方式：结合 `uv run` 查询：
> ```powershell
> uv run python -c "import sys; print(sys.executable)"
> # 若未激活，uv run 会自动使用项目 .venv 或临时 venv
> ```

#### ✅ 删除虚拟环境
```powershell
# 直接删目录（安全）
Remove-Item -Recurse -Force .venv
# 或
rm -r ./myenv
```

> 🧹 `uv` 无 `uv venv remove` 命令，因其本质就是文件夹。

---

### 5. 包管理（`uv pip` 兼容 `pip`）

#### ✅ 安装包（走阿里源）
```powershell
uv pip install requests rich
uv pip install -r requirements.txt
uv pip install -e .        # 安装当前项目（editable）
```

#### ✅ 卸载包
```powershell
uv pip uninstall requests
```

#### ✅ 查看已安装包
```powershell
uv pip list
uv pip show requests
```

#### ✅ 导出依赖
```powershell
uv pip freeze > requirements.txt
```

> ⚡️ 比 `pip freeze` 快数倍，且自动去重、规范格式。

---

## 🚀 二、高级功能（项目工程化/CI/CD/协作）

### 1. 依赖解析与锁定（`uv lock` + `uv sync`）——推荐现代工作流

> 类似 `poetry lock` + `poetry install`，但更快、兼容 `requirements.txt`

#### ✅ 初始化项目（含 `pyproject.toml`）
```powershell
# 创建标准 pyproject.toml（若无）
uv init
```

#### ✅ 添加依赖并生成锁定文件
```powershell
# 添加运行时依赖
uv add requests httpx

# 添加开发依赖（--dev 或 -d）
uv add pytest pytest-cov --dev

# 自动生成/更新 uv.lock（等价于 poetry.lock / pip-tools 的 requirements.txt.lock）
uv lock
```

> 📁 生成文件：
> - `pyproject.toml`（含 `[project]` 和 `[dependency-groups]`）
> - `uv.lock`（精确版本+hash，确保可复现）

#### ✅ 根据锁定文件安装（生产环境推荐）
```powershell
uv sync          # 创建 .venv 并安装所有依赖（含 dev）
uv sync --frozen # 严格按 uv.lock，禁止更新（CI/CD 推荐）
uv sync --no-dev # 仅安装运行时依赖（部署用）
```

> ✅ `uv sync` 会：
> 1. 自动检测或创建 `.venv`
> 2. 按 `uv.lock` 安装包（极快，支持并行下载+安装）
> 3. 避免版本漂移

---

### 2. 多 Python 版本测试（`uv run --python`）

```powershell
# 在 3.10 和 3.12 下分别运行测试
uv run --python 3.10 pytest
uv run --python 3.12 pytest

# 指定多个版本并行（CI/CD 场景）
uv run --python "3.10 3.11 3.12" pytest
```

> 🔍 内部自动为每个版本创建隔离临时 venv，测试完即销毁。

---

### 3. 构建与发布（`uv build` / `uv publish`）

#### ✅ 构建 wheel & sdist
```powershell
uv build
# 输出 dist/yourpkg-0.1.0-py3-none-any.whl 和 .tar.gz
```

#### ✅ 发布到 PyPI（支持 Token）
```powershell
# 需先配置 PYPI_TOKEN（或使用 -u/-p）
$env:UV_PYPI_TOKEN = "pypi-xxx"
uv publish
```

> 🔐 安全提示：**永远不要在命令行写密码**！优先用 `UV_PYPI_TOKEN` 环境变量。

---

### 4. 缓存管理（`uv cache`）

#### ✅ 查看缓存
```powershell
uv cache dir      # 显示缓存路径（Windows: %LOCALAPPDATA%\uv\cache）
uv cache stats    # 缓存大小统计
```

#### ✅ 清理缓存
```powershell
uv cache clean          # 清空所有
uv cache clean --package numpy  # 清 numpy 相关
uv cache clean --ci     # 清 CI 相关临时文件（如 venv 缓存）
```

> 💡 缓存内容：wheel、源码包、虚拟环境模板、解析结果等。

---

### 5. 项目脚本管理（`uv run` + `scripts` in pyproject.toml）

在 `pyproject.toml` 中定义：
```toml
[project.scripts]
server = "uvicorn main:app --reload"
test = "pytest -v"
lint = "ruff check ."
```

运行：
```powershell
uv run server   # 启动服务（自动用 .venv Python）
uv run test
uv run lint
```

> ✅ 无需激活 venv，`uv run` 自动处理 PATH 和解释器。

---

### 6. 依赖审计与漏洞扫描（`uv pip check` + `uv pip audit`）

```powershell
# 检查依赖冲突
uv pip check

# 扫描已知漏洞（实验性，需联网查询）
uv pip audit
```

> 🔔 `uv pip audit` 基于 [OSV](https://osv.dev/) 数据库，类似 `pip-audit`。

---

## 🧩 附：常用速查表（PowerShell 专用）

| 场景 | 命令 |
|------|------|
| **换阿里源（永久）** | `[Environment]::SetEnvironmentVariable("UV_INDEX_URL", "https://mirrors.aliyun.com/pypi/simple/", "User")` |
| **安装 Python 3.10** | `uv python install 3.10` |
| **设 3.10 为当前项目默认** | `uv python pin 3.10` |
| **新建虚拟环境** | `uv venv`（默认 `.venv`） |
| **激活 venv** | `.\.venv\Scripts\Activate.ps1` |
| **安装依赖** | `uv pip install -r requirements.txt` |
| **现代工作流初始化** | `uv init && uv add fastapi "uvicorn[standard]" && uv add pytest --dev && uv lock && uv sync` |
| **运行测试（隔离环境）** | `uv run pytest` |
| **清理 pip 缓存** | `uv cache clean` |

---

## 📚 参考链接

- 官方文档：https://docs.astral.sh/uv/
- GitHub：https://github.com/astral-sh/uv
- 阿里云 PyPI 镜像：https://developer.aliyun.com/mirror/pypi

---

如需我为你生成一份 **PowerShell 函数/别名脚本**（如 `Set-UvAliyunSource`、`New-UvVenv`），可随时告诉我，我可帮你写成 `profile.ps1` 插件 😊