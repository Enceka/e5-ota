#!/usr/bin/env python3
"""Write a LineageOS Updater response for an e5 OTA release asset."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote
from zipfile import BadZipFile, ZipFile


OTA_FILENAME = re.compile(
    r"lineage-(?P<version>[0-9]+\.[0-9]+)-[0-9]{8}(?:_[0-9]{6})?"
    r"-(?P<romtype>RELEASE|NIGHTLY|SNAPSHOT|EXPERIMENTAL|UNOFFICIAL)"
    r"(?:-[A-Za-z0-9._-]+)?-e5\.zip"
)


def generate_update(ota: Path, repo: str, tag: str) -> dict:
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ota", type=Path, help="path to the full LineageOS OTA ZIP")
    parser.add_argument("--repo", default="Enceka/e5-ota", help="GitHub repository (OWNER/REPO)")
    parser.add_argument("--tag", required=True, help="GitHub release tag")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.repo):
        parser.error("--repo 必须使用 OWNER/REPO 格式")
    if not args.tag.strip():
        parser.error("--tag 不能为空")

    try:
        update = generate_update(args.ota, args.repo, args.tag)
    except (OSError, BadZipFile, KeyError, ValueError) as error:
        parser.exit(1, f"生成更新列表失败：{error}\n")
    json.dump(update, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
