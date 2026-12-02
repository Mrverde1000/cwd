#!/usr/bin/env python3
"""Pack the upload and the backup as zip files with the pages at the top level.

neighborhoods-upload.zip      the 42 new pages
live-backup-2026-12-02.zip    the 43 pages as they were on the live site on 2 December 2026

Both unpack straight into the site's neighborhoods folder. File dates inside the zips are
fixed so that rebuilding unchanged pages gives byte-identical zips.

Run from anywhere:  python3 tools/make_zips.py
"""
import os
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAMP = (2026, 12, 2, 12, 0, 0)


def pack(src_dir, out_path):
    names = sorted(f for f in os.listdir(src_dir) if f.endswith(".html"))
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in names:
            info = zipfile.ZipInfo(name, date_time=STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(os.path.join(src_dir, name), "rb") as fh:
                z.writestr(info, fh.read())
    return len(names)


def main():
    jobs = [
        (os.path.join(BASE, "neighborhoods"), os.path.join(BASE, "neighborhoods-upload.zip")),
        (os.path.join(BASE, "live-backup-2026-12-02", "neighborhoods"), os.path.join(BASE, "live-backup-2026-12-02.zip")),
    ]
    for src, out in jobs:
        n = pack(src, out)
        print("%s: %d pages, %d KB" % (os.path.basename(out), n, os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
