#!/usr/bin/env python3
"""
ALSKai image2 skill — OpenAI gpt-image-2 生图脚本

职责:
  1. 从环境变量或 skill 目录的 .env 读取 OPENAI_API_KEY
  2. 调用 gpt-image-2 生成图像
  3. 保存 base64 编码结果为 PNG 文件
  4. 在 stdout 打印每张图的绝对路径(供 Claude 读取)

非职责:
  - prompt 解析(由 Claude 在调用前完成)
  - 图像后处理(如水印、裁剪)

Exit codes:
  0 — 成功
  2 — 缺少 API key
  3 — API 调用失败
  4 — 没有任何图片被保存
"""
from __future__ import annotations

import argparse
import base64
import os
import sys
from datetime import datetime
from pathlib import Path


def _ranged_int(lo: int, hi: int):
    """返回一个 argparse type 函数: 必须是整数且落在 [lo, hi] 范围内."""
    def _check(s: str) -> int:
        try:
            v = int(s)
        except ValueError:
            raise argparse.ArgumentTypeError(f"必须是整数,你传的是 '{s}'")
        if not lo <= v <= hi:
            raise argparse.ArgumentTypeError(f"必须在 {lo}-{hi} 之间,你传的是 {v}")
        return v
    return _check


def load_env_file(env_path: Path) -> None:
    """极简 .env 解析器,无需 python-dotenv 依赖。只处理 KEY=VALUE 行。"""
    if not env_path.is_file():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        # 只在未设置时才写入,环境变量优先
        os.environ.setdefault(key, val)


def resolve_api_key() -> str | None:
    """按优先级解析 API key: 环境变量 > skill 目录下的 .env"""
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    # skill 目录 = 当前脚本的父目录的父目录
    skill_dir = Path(__file__).resolve().parent.parent
    load_env_file(skill_dir / ".env")
    return os.environ.get("OPENAI_API_KEY")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate images via OpenAI gpt-image-2",
    )
    parser.add_argument("--prompt", required=True, help="生图提示词")
    parser.add_argument(
        "--output-dir",
        default="./image2_outputs",
        help="输出目录(默认 ./image2_outputs)",
    )
    parser.add_argument(
        "--size",
        default="1024x1024",
        choices=["1024x1024", "1536x1024", "1024x1536"],
    )
    parser.add_argument("--n", type=_ranged_int(1, 4), default=1,
                        help="生成张数 (1-4)")
    parser.add_argument(
        "--quality",
        default="high",
        choices=["low", "medium", "high"],
    )
    parser.add_argument("--model", default="gpt-image-2")
    args = parser.parse_args()

    api_key = resolve_api_key()
    if not api_key:
        print(
            "ERROR: 未找到 OPENAI_API_KEY。\n"
            "  方式 A: export OPENAI_API_KEY=sk-...\n"
            "  方式 B: 复制 .env.example 为 .env 并填入 key",
            file=sys.stderr,
        )
        return 2

    try:
        from openai import OpenAI
    except ImportError:
        print(
            "ERROR: 缺少 openai SDK。请运行:\n"
            "  pip install -r .claude/skills/image2/scripts/requirements.txt",
            file=sys.stderr,
        )
        return 2

    # 支持自定义 base_url(反代/镜像用户)
    base_url = os.environ.get("OPENAI_BASE_URL")
    client_kwargs = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    client = OpenAI(**client_kwargs)

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        resp = client.images.generate(
            model=args.model,
            prompt=args.prompt,
            size=args.size,
            n=args.n,
            quality=args.quality,
        )
    except Exception as e:  # noqa: BLE001
        print(f"ERROR: API 调用失败 — {type(e).__name__}: {e}", file=sys.stderr)
        return 3

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved: list[Path] = []
    for idx, item in enumerate(resp.data, start=1):
        b64 = getattr(item, "b64_json", None)
        if not b64:
            print(f"WARN: 第 {idx} 张响应缺少 b64_json,已跳过", file=sys.stderr)
            continue
        fname = output_dir / f"image2_{ts}_{idx:02d}.png"
        fname.write_bytes(base64.b64decode(b64))
        saved.append(fname)

    if not saved:
        print("ERROR: 响应中没有任何可保存的图像数据", file=sys.stderr)
        return 4

    for p in saved:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())