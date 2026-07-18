"""小红书一键发布 Agent：分析内容 → 生成配图 → 发布。

使用方法:
    python scripts/cli.py agent-publish \
        --title "标题" \
        --content "正文" \
        --image-prompts "提示词1" "提示词2" ...

如果不提供 --image-prompts，Agent 会自动根据标题和正文生成 3 张配图的提示词。
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import tempfile

from image_generator import ImageGenerator

logger = logging.getLogger(__name__)

_DEFAULT_IMAGE_COUNT = 3


def _generate_default_prompts(title: str, content: str, count: int = _DEFAULT_IMAGE_COUNT) -> list[str]:
    """根据标题和正文自动生成图片提示词。"""
    base = (
        "高质量摄影/插画风格，明亮自然光线，精致构图，适合社交媒体分享，"
        "画面干净整洁，色彩柔和饱满，有生活氛围感"
    )
    prompts = []
    for i in range(count):
        if i == 0:
            prompt = '一张精美的封面图，主题与\u201c' + title + '\u201d相关，' + base + '，适合作为小红书笔记首图，无需文字叠加'
            prompts.append(prompt)
        else:
            prompt = '一张与以下内容相关的配图：' + content[:200] + '，' + base + '，第' + str(i + 1) + '张，风格与首图保持一致'
            prompts.append(prompt)
    return prompts


def agent_publish(
    title: str,
    content: str,
    image_prompts: list[str] | None = None,
    tags: list[str] | None = None,
    aspect_ratio: str = "1:1",
    model: str = "gpt-image-2",
    quality: str = "auto",
    image_count: int = _DEFAULT_IMAGE_COUNT,
    reference_urls: list[str] | None = None,
    api_key: str = "",
) -> dict:
    """Agent 主流程：生成图片 + 填写发布表单。"""
    if image_prompts:
        prompts = image_prompts
    else:
        logger.info("未提供图片提示词，自动根据内容生成 %d 个提示词...", image_count)
        prompts = _generate_default_prompts(title, content, image_count)
        for i, p in enumerate(prompts):
            logger.info("  提示词 %d: %s...", i + 1, p[:80])

    logger.info("开始生成 %d 张图片 (比例: %s, 质量: %s)...", len(prompts), aspect_ratio, quality)
    gen = ImageGenerator(api_key=api_key)
    gen_result = gen.generate_multiple(
        prompts=prompts,
        model=model,
        aspect_ratio=aspect_ratio,
        quality=quality,
        reference_urls=reference_urls,
    )

    if not gen_result.get("success"):
        return {
            "success": False,
            "stage": "image_generation",
            "error": "所有图片生成失败",
            "details": gen_result,
        }

    image_paths = gen_result["images"]
    logger.info("图片生成完成: %d/%d 张成功", len(image_paths), len(prompts))

    title_file = os.path.join(tempfile.gettempdir(), "xhs_agent_title.txt")
    content_file = os.path.join(tempfile.gettempdir(), "xhs_agent_content.txt")
    with open(title_file, "w", encoding="utf-8") as f:
        f.write(title)
    with open(content_file, "w", encoding="utf-8") as f:
        f.write(content)

    return {
        "success": True,
        "stage": "ready_to_publish",
        "title": title,
        "title_file": title_file,
        "content_file": content_file,
        "images": image_paths,
        "image_count": len(image_paths),
        "tags": tags or [],
        "next_step": "publish",
        "hint": "执行 fill-publish 填写表单，用户确认后 click-publish 发布",
    }


def _output(data: dict, exit_code: int = 0) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))
    sys.exit(exit_code)


def cmd_agent_publish(args: argparse.Namespace) -> None:
    """CLI 入口：一键发布。"""
    title = args.title or ""
    content = args.content or ""
    if args.title_file:
        with open(args.title_file, encoding="utf-8") as f:
            title = f.read().strip()
    if args.content_file:
        with open(args.content_file, encoding="utf-8") as f:
            content = f.read().strip()

    if not title or not content:
        _output(
            {"success": False, "error": "标题和正文不能为空，请通过 --title/--content 或文件传入"},
            exit_code=2,
        )

    result = agent_publish(
        title=title,
        content=content,
        image_prompts=args.image_prompts,
        tags=args.tags or [],
        aspect_ratio=args.aspect_ratio,
        model=args.model,
        quality=args.quality,
        image_count=args.image_count,
        reference_urls=getattr(args, "reference", None) or None,
        api_key=args.api_key or os.environ.get("NOOVA_API_KEY", ""),
    )

    _output(result, exit_code=0 if result.get("success") else 2)


def build_parser(subparsers) -> None:
    sub = subparsers.add_parser(
        "agent-publish",
        help="一键发布：分析内容 -> 生成配图 -> 准备发布",
    )
    sub.add_argument("--title", help="笔记标题")
    sub.add_argument("--content", help="笔记正文")
    sub.add_argument("--title-file", help="标题文件路径")
    sub.add_argument("--content-file", help="正文文件路径")
    sub.add_argument("--image-prompts", nargs="*", help="图片提示词（不提供则自动生成）")
    sub.add_argument("--tags", nargs="*", help="话题标签")
    sub.add_argument("--aspect-ratio", default="1:1", help="图片比例 (default: 1:1)")
    sub.add_argument("--model", default="gpt-image-2", help="模型")
    sub.add_argument("--quality", default="auto", choices=["auto", "low", "medium", "high"])
    sub.add_argument("--image-count", type=int, default=3, help="自动生成图片数量 (default: 3)")
    sub.add_argument("--reference", nargs="*", help="???? URL????????")
    sub.add_argument("--api-key", help="Noova API Key")
    sub.set_defaults(func=cmd_agent_publish)
