#!/usr/bin/env python3
"""Write a LineageOS Updater response for an e5 OTA release asset."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from datetime import datetime, timezone
from urllib.parse import quote
from zipfile import BadZipFile, ZipFile


OTA_FILENAME = re.compile(
    r"lineage-(?P<version>[0-9]+\.[0-9]+)-[0-9]{8}(?:_[0-9]{6})?"
    r"-(?P<romtype>RELEASE|NIGHTLY|SNAPSHOT|EXPERIMENTAL|UNOFFICIAL)"
    r"(?:-[A-Za-z0-9._-]+)?-e5\.zip"
)


def generate_update(ota: Path, repo: str, tag: str, minimum_timestamp: int = 0) -> dict:
    build = OTA_FILENAME.fullmatch(ota.name)
    if build is None:
        raise ValueError("请传入带 LineageOS 版本和发布类型的 e5 OTA ZIP（见 README）")

    with ZipFile(ota) as archive:
        metadata = dict(
            line.split("=", 1)
            for line in archive.read("META-INF/com/android/metadata").decode().splitlines()
            if "=" in line
        )
        timestamp = int(metadata["post-timestamp"])
        if timestamp <= 0:
            raise ValueError("OTA 的 post-timestamp 必须为正整数")
        if metadata.get("pre-build") or metadata.get("pre-build-incremental"):
            raise ValueError("请使用完整 OTA 包，发布列表对所有受支持的旧版本可见")

    if timestamp <= minimum_timestamp:
        build_time = datetime.fromtimestamp(timestamp, timezone.utc).isoformat()
        raise ValueError(
            f"OTA 构建时间 {timestamp}（{build_time}）未晚于已有构建 {minimum_timestamp}，"
            "Updater 会过滤该更新。请重新构建具有更新 post-timestamp 的 OTA 包后重试。"
            "修改文件名或 Release tag 不会改变构建时间。"
        )

    sha256 = hashlib.sha256()
    with ota.open("rb") as package:
        size = package.seek(0, 2)
        if size >= 2**31:
            raise ValueError("GitHub Release 附件大小必须小于 2 GiB")
        package.seek(0)
        for block in iter(lambda: package.read(1024 * 1024), b""):
            sha256.update(block)

    url = f"https://github.com/{repo}/releases/download/{quote(tag, safe='')}/{ota.name}"
    return {
        "response": [
            {
                "datetime": timestamp,
                "filename": ota.name,
                "id": sha256.hexdigest(),
                "romtype": build["romtype"].lower(),
                "size": size,
                "url": url,
                "version": build["version"],
            }
        ]
    }


def previous_timestamp(output: Path, minimum_timestamp: int) -> int:
    if output.exists():
        with output.open(encoding="utf-8") as index:
            previous = json.load(index)
        timestamps = [int(item["datetime"]) for item in previous["response"]]
        minimum_timestamp = max([minimum_timestamp, *timestamps])
    return minimum_timestamp


def write_update(output: Path, update: dict) -> None:
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=output.parent,
            prefix=f".{output.name}.", suffix=".tmp", delete=False,
        ) as index:
            temporary = Path(index.name)
            json.dump(update, index, indent=2)
            index.write("\n")
        os.replace(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ota", type=Path, help="path to the full LineageOS OTA ZIP")
    parser.add_argument("--repo", default="Enceka/e5-ota", help="GitHub repository (OWNER/REPO)")
    parser.add_argument("--tag", required=True, help="GitHub release tag")
    parser.add_argument("--output", type=Path, default=Path("update.json"),
                        help="output index, also checked for an older build (default: update.json)")
    parser.add_argument("--installed-timestamp", type=int, default=0,
                        help="also require a build newer than this phone's ro.build.date.utc")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.repo):
        parser.error("--repo 必须使用 OWNER/REPO 格式")
    if not args.tag.strip():
        parser.error("--tag 不能为空")
    if args.installed_timestamp < 0:
        parser.error("--installed-timestamp 必须为非负整数")

    try:
        minimum = previous_timestamp(args.output, args.installed_timestamp)
        update = generate_update(args.ota, args.repo, args.tag, minimum)
        write_update(args.output, update)
    except (OSError, BadZipFile, KeyError, ValueError, TypeError) as error:
        parser.exit(1, f"生成更新列表失败：{error}\n")
    print(f"已写入 {args.output}（构建时间 {update['response'][0]['datetime']}）", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
