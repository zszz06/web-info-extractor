# Web Info Extractor

使用 Python 3.12 和 uv，在项目根目录执行以下命令。

```sh
uv sync --locked
uv run web-info-extractor https://example.com/
```

程序输出标题、唯一链接数和链接列表。以重定向后的页面地址为基准解析相对路径，仅保留 HTTP(S) 链接，按首次出现顺序去重。忽略空地址和纯页内锚点，保留其他链接中的查询参数和片段。只解析服务器返回的 HTML，不运行 JavaScript。请求超时参数为 10 秒，失败时向标准错误输出原因并返回状态码 1。
