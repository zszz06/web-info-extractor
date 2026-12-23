# Web Info Extractor

使用 Python 3.12 和 uv，在项目根目录执行以下命令。

```sh
uv sync --locked
uv run web-info-extractor https://example.com/
```

程序输出标题、唯一链接数和链接列表。以重定向后的页面地址为基准解析相对路径，仅保留 HTTP(S) 链接，按首次出现顺序去重。忽略空地址和纯页内锚点，保留其他链接中的查询参数和片段。只解析服务器返回的 HTML，不运行 JavaScript。请求超时参数为 10 秒，失败时向标准错误输出原因并返回状态码 1。

## 构建和验证软件包

在项目根目录运行 `uv build`，在 `dist/` 中生成 Wheel 和源码分发包。以下 PowerShell 命令将 Wheel 安装到项目外的新环境中，并用本地 HTML 检查链接补全与去重。

```powershell
uv build
uv venv --python 3.12 ../wheel-check
uv pip install --python ../wheel-check/Scripts/python.exe dist/web_info_extractor-0.1.0-py3-none-any.whl
../wheel-check/Scripts/python.exe -I -c "import web_info_extractor as w; print(w.__file__); p = w.parse_html('<title>Demo</title><a href=/docs>A</a><a href=/docs>B</a>', 'https://example.org/'); print(p, p.count); assert (p.title, p.links, p.count) == ('Demo', ['https://example.org/docs'], 1)"
```

## 在容器中运行测试

```sh
docker build -t web-info-extractor:0.1.0 .
docker images web-info-extractor
docker run --rm web-info-extractor:0.1.0
```

镜像使用锁文件安装依赖。容器启动时自动执行全部离线测试，并以 pytest 的退出码结束。每次推送和面向 `main` 的拉取请求都会触发 [CI](.github/workflows/ci.yml)。在成功运行的摘要页中，可从 Artifacts 下载 `python-dist`，其中包含 Wheel 和源码分发包。
