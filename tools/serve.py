"""本地预览用的静态服务器（支持 Range 请求）

Python 自带的 `http.server` 不处理 Range 请求，浏览器因此认为视频
只有第 0 秒可跳转 —— 即使文件已经全部下载完，拖进度条也会弹回开头。
4K 成片尤其明显。

这个脚本只是给本地开发用；部署到 GitHub Pages / Nginx 等正式环境时，
服务端本来就支持 Range，不需要它。

用法：
    python tools/serve.py            # 默认 8000 端口
    python tools/serve.py 8766       # 指定端口
    然后浏览器打开 http://127.0.0.1:8766/web/index.html
"""
import os
import re
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


class RangeHandler(SimpleHTTPRequestHandler):
    """在 SimpleHTTPRequestHandler 上补上 Range 支持。"""

    def send_head(self):
        range_header = self.headers.get("Range")
        if not range_header:
            return super().send_head()

        path = self.translate_path(self.path)
        if not os.path.isfile(path):
            return super().send_head()

        size = os.path.getsize(path)
        m = RANGE_RE.match(range_header.strip())
        if not m:
            return super().send_head()

        start_s, end_s = m.groups()
        if start_s == "":
            # bytes=-N 表示最后 N 字节
            length = int(end_s or 0)
            start = max(0, size - length)
            end = size - 1
        else:
            start = int(start_s)
            end = int(end_s) if end_s else size - 1

        if start >= size:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return None

        end = min(end, size - 1)
        length = end - start + 1

        f = open(path, "rb")
        f.seek(start)

        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(length))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        return _Slice(f, length)


class _Slice:
    """只吐出 length 字节的包装，供 copyfile 使用。"""

    def __init__(self, fp, length):
        self.fp = fp
        self.remaining = length

    def read(self, n=-1):
        if self.remaining <= 0:
            return b""
        if n < 0 or n > self.remaining:
            n = self.remaining
        data = self.fp.read(n)
        self.remaining -= len(data)
        return data

    def close(self):
        self.fp.close()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    handler = partial(RangeHandler, directory=ROOT)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"服务已启动： http://127.0.0.1:{port}/web/index.html")
    print(f"根目录： {ROOT}")
    print("Ctrl+C 停止")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
