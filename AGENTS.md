# 开发指引

输入一个网页 URL，输出标题、按首次出现顺序去重的 HTTP(S) 绝对链接及数量。缺少标题时返回空字符串，网络失败时给出清晰提示。

- 使用 Python 3.12 和 uv 管理项目与锁文件。用 requests 获取页面并设置超时，用 BeautifulSoup 解析 HTML。
- 将业务代码放在 src/web_info_extractor/。独立解析函数只处理传入的数据，获取类负责网络请求并调用解析函数，命令行入口负责输入输出。
- 函数标注类型，名称体现职责。优先使用标准库处理相对 URL，避免引入额外框架。核心业务代码控制在约 100 行。
- 修改前先阅读相关文件，按作业阶段提交。每次修改后运行对应验证并记录真实结果，说明尚未验证的行为。
- 测试放在 tests/，用 pytest 模拟网络。不得提交凭据、环境目录或修改无关文件。

## 已实现的接口

- src/web_info_extractor/__init__.py 中的 parse_html 接收 HTML 和基址，返回 PageInfo。WebExtractor.extract 使用最终响应地址处理重定向。main 是 pyproject.toml 注册的命令行入口。
- tests/test_extractor.py 用模拟请求验证成功、超时和 HTTP 错误。新增行为时同时补充断言，保持测试离线。
- uv sync --locked 恢复环境。用 uv add 管理运行依赖，用 uv add --dev 管理工具，并同步提交 uv.lock。

## 验证与提交

1. 在仓库根目录执行以下测试。分别核对 coverage.json 的 covered_lines / num_statements 和 covered_branches / num_branches。业务语句必须覆盖 100%，分支至少覆盖 50%。有遗漏时说明代码位置及原因，不得排除业务代码来提高指标。

```sh
uv run pytest -q --cov=web_info_extractor --cov-branch --cov-report=term-missing --cov-report=json
```

2. 新克隆的仓库执行一次 uv run pre-commit install。确保 uv 在 PATH 中。提交前执行以下检查，若修改了格式，重新运行测试。

```sh
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

3. 检查 git diff --cached，确认只提交目标文件。保持 Ruff 行宽 88，启用 E4、E7、E9、F 规则。提交钩子对全项目执行静态检查和格式检查。
