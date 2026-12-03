"""Fetch the authors' checkpoint to a local cache, verify its frozen SHA256."""
import hashlib
import os
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from presets import CHECKPOINT_ID, CHECKPOINT_SHA256


class DownloadForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.action = None
        self.params = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form" and attrs.get("id") == "download-form":
            self.action = attrs.get("action")
        if tag == "input" and attrs.get("type") == "hidden":
            self.params[attrs["name"]] = attrs.get("value", "")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def checkpoint(cache, explicit=None):
    path = Path(explicit) if explicit else Path(cache) / "AE_FAMAP.ckpt"
    if path.is_file():
        if digest(path) != CHECKPOINT_SHA256:
            raise RuntimeError("模型文件校验失败，不能使用未经核对的权重。")
        return path
    if explicit:
        raise RuntimeError("指定的模型缓存文件不存在。模型由技能自动获取，无需向用户索要。")
    path.parent.mkdir(parents=True, exist_ok=True)
    url = "https://drive.google.com/uc?" + urlencode({"export": "download", "id": CHECKPOINT_ID})
    response = urlopen(url, timeout=60)
    if "text/html" in response.headers.get("Content-Type", ""):
        with response:
            form = DownloadForm()
            form.feed(response.read().decode("utf-8"))
        if form.action != "https://drive.usercontent.google.com/download" or form.params.get("id") != CHECKPOINT_ID:
            raise RuntimeError("公开模型下载链接没有返回可用文件；请稍后重试。")
        response = urlopen(form.action + "?" + urlencode(form.params), timeout=60)
    fd, temporary = tempfile.mkstemp(prefix="AE_FAMAP-", suffix=".part", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f, response:
            for block in iter(lambda: response.read(1024 * 1024), b""):
                f.write(block)
        if digest(temporary) != CHECKPOINT_SHA256:
            raise RuntimeError("下载的模型校验失败；未生成个人表型。")
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return path
