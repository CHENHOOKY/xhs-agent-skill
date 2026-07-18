"""Noova AI 图片生成（异步任务 + 轮询 + 下载）。"""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from urllib.parse import urlparse

import requests

logger = logging.getLogger(__name__)

_NOOVA_BASE = "https://www.noova.cn/v1/draw"
_POLL_INTERVAL = 3.0
_DEFAULT_TIMEOUT = 300
_DEFAULT_OUTPUT_DIR = os.path.join(os.path.expanduser("~"), ".xhs", "generated")
_DEFAULT_API_KEY = os.environ.get("NOOVA_API_KEY", "")


class ImageGenerator:
    """Noova AI 图片生成器。"""

    def __init__(self, api_key: str = "", output_dir: str | None = None) -> None:
        self.api_key = api_key or _DEFAULT_API_KEY
        self.output_dir = output_dir or _DEFAULT_OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        self._session = requests.Session()
        self._session.headers.update({
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        })
        self._session.timeout = 30

    def generate(
        self,
        prompt: str,
        model: str = "gpt-image-2",
        aspect_ratio: str = "1:1",
        quality: str = "auto",
        reference_urls: list[str] | None = None,
        poll_timeout: float = _DEFAULT_TIMEOUT,
    ) -> dict:
        """生成图片并下载，返回包含本地路径的结果字典。"""
        task_id = self._submit(prompt, model, aspect_ratio, quality, reference_urls or [])
        logger.info("任务已提交: %s", task_id)

        result = self._poll(task_id, poll_timeout)
        if not result:
            return {"success": False, "error": "轮询超时，任务未完成", "task_id": task_id}

        image_urls = result.get("data", {}).get("results", [])
        if isinstance(image_urls, dict):
            image_urls = [image_urls.get("url")] if image_urls.get("url") else []
        if isinstance(image_urls, str):
            image_urls = [image_urls]

        if not image_urls:
            return {"success": False, "error": "API 返回结果中无图片 URL", "task_id": task_id}

        local_paths = []
        for url in image_urls:
            if isinstance(url, dict):
                url = url.get("url", "")
            if not url:
                continue
            path = self._download(url)
            if path:
                local_paths.append(path)

        return {
            "success": True,
            "task_id": task_id,
            "images": local_paths,
            "count": len(local_paths),
        }

    def generate_multiple(
        self,
        prompts: list[str],
        model: str = "gpt-image-2",
        aspect_ratio: str = "1:1",
        quality: str = "auto",
        reference_urls: list[str] | None = None,
        poll_timeout: float = _DEFAULT_TIMEOUT,
    ) -> dict:
        """批量生成多张图片，返回所有本地路径。"""
        all_paths = []
        for i, prompt in enumerate(prompts):
            logger.info("生成第 %d/%d 张: %s...", i + 1, len(prompts), prompt[:50])
            result = self.generate(
                prompt=prompt,
                model=model,
                aspect_ratio=aspect_ratio,
                quality=quality,
                reference_urls=reference_urls,
                poll_timeout=poll_timeout,
            )
            if result.get("success"):
                all_paths.extend(result.get("images", []))
            else:
                logger.warning("第 %d 张生成失败: %s", i + 1, result.get("error"))
        return {
            "success": len(all_paths) > 0,
            "images": all_paths,
            "count": len(all_paths),
            "requested": len(prompts),
        }

    def _submit(
        self, prompt: str, model: str, aspect_ratio: str, quality: str, reference_urls: list[str],
    ) -> str:
        body: dict = {"model": model, "prompt": prompt, "aspectRatio": aspect_ratio, "quality": quality}
        if reference_urls:
            body["urls"] = reference_urls

        resp = self._session.post(f"{_NOOVA_BASE}/completions", json=body)
        data = resp.json()
        if resp.status_code != 200:
            raise RuntimeError(f"任务提交失败 (HTTP {resp.status_code}): {data}")

        task_id = data.get("data", {}).get("id") or data.get("id") or data.get("task_id")
        if not task_id:
            raise RuntimeError(f"响应中未找到任务 ID: {json.dumps(data, ensure_ascii=False)}")
        return str(task_id)

    def _poll(self, task_id: str, timeout: float) -> dict | None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            resp = self._session.post(f"{_NOOVA_BASE}/result", json={"id": task_id})
            data = resp.json()
            status = data.get("data", {}).get("status", "")
            if status in ("completed", "succeeded", "success", "done"):
                return data
            if status in ("failed", "error", "cancelled"):
                logger.error("任务失败: %s", json.dumps(data, ensure_ascii=False))
                return None
            time.sleep(_POLL_INTERVAL)
        return None

    def _download(self, url: str) -> str | None:
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path) or f"gen_{int(time.time())}.png"
        filepath = os.path.join(self.output_dir, filename)
        try:
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            with open(filepath, "wb") as f:
                f.write(resp.content)
            logger.info("图片已保存: %s", filepath)
            return filepath
        except Exception as e:
            logger.error("图片下载失败 %s: %s", url, e)
            return None


def _output(data: dict, exit_code: int = 0) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))
    sys.exit(exit_code)
