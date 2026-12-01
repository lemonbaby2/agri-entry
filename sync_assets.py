# -*- coding: utf-8 -*-
"""把软件内的地图证据包复制到 GitHub Pages 入口页，供公网静态展示。"""
import json
import shutil
from PIL import Image
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GD = ROOT / "data" / "guangdong"


def main():
    pairs = [
        (GD / "field_evidence.json", HERE / "guangdong" / "field_evidence.json"),
        (GD / "township_evidence.json", HERE / "township" / "township_evidence.json"),
        (GD / "stitch_validation.json", HERE / "panorama" / "stitch_validation.json"),
    ]
    for src, dst in pairs:
        if not src.is_file():
            print("skip", src.name)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    for src_dir, dest_dir in (
        (GD / "field_images", HERE / "guangdong"),
        (GD / "town_images", HERE / "township"),
        (GD / "town_photos", HERE / "township-photo"),
        (GD / "panoramas", HERE / "panorama"),
    ):
        if not src_dir.is_dir():
            continue
        dest_dir.mkdir(parents=True, exist_ok=True)
        n = 0
        for f in src_dir.glob("*"):
            if not f.is_file():
                continue
            dst = dest_dir / f.name
            try:
                im = Image.open(f).convert("RGB")
                limit = 1600 if dest_dir.name == "panorama" else 640
                if max(im.size) > limit:
                    im.thumbnail((limit, limit))
                im.save(dst, "JPEG", quality=78, optimize=True)
            except Exception:
                shutil.copyfile(f, dst)
            n += 1
        print("copied", n, "->", dest_dir.name)

    # 让页面在文件缺失时也不报错：写出实际计数
    manifest = json.loads((HERE / "township" / "township_evidence.json").read_text(encoding="utf-8"))
    print("ready", len(manifest.get("townships", [])), "townships")


if __name__ == "__main__":
    main()
