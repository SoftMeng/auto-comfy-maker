#!/usr/bin/env python3
"""从多个文件夹下的 txt 文件中提取提示词，去重后输出。"""

import argparse
import sys
from pathlib import Path

QUOTES = ('"', "'", "“", "”", "‘", "’")


def read_folders(input_file: Path) -> list[Path]:
    folders = []
    for line in input_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        folders.append(Path(line).expanduser())
    return folders


def clean_prompt(text: str) -> str:
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ").replace("\t", " ")
    for q in QUOTES:
        text = text.replace(q, "")
    return " ".join(text.split())


def collect(folders: list[Path]) -> list[str]:
    seen: set[str] = set()
    prompts: list[str] = []
    for folder in folders:
        if not folder.is_dir():
            print(f"跳过非目录：{folder}", file=sys.stderr)
            continue
        for txt in sorted(folder.rglob("*.txt")):
            prompt = clean_prompt(txt.read_text(encoding="utf-8", errors="ignore"))
            if prompt and prompt not in seen:
                seen.add(prompt)
                prompts.append(prompt)
    return prompts


def main() -> int:
    p = argparse.ArgumentParser(description="收集文件夹内的提示词。")
    p.add_argument("list", type=Path, help="文件夹列表文件，每行一个路径。")
    p.add_argument("-o", "--output", type=Path, default=Path("prompts.txt"), help="输出文件。")
    args = p.parse_args()

    if not args.list.is_file():
        print(f"输入文件不存在：{args.list}", file=sys.stderr)
        return 1

    prompts = collect(read_folders(args.list))
    args.output.write_text("\n".join(prompts) + ("\n" if prompts else ""), encoding="utf-8")
    print(f"已收集 {len(prompts)} 条唯一提示词 → {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())