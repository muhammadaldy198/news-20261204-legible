#!/usr/bin/env python3
"""Copy the rendered news page to the output directory as entry.png.

Destination: $MAKEFUN_OUTPUT_DIR/entry.png, default /output/entry.png.
Standard library only.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "news-20261204.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main()
