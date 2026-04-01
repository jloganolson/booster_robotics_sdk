#!/usr/bin/env python3

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path


ARCH_CONFIG = {
    "x86_64": {
        "compat_lib_dir": "usr/lib/x86_64-linux-gnu",
        "downloads": {
            "libssl1.1_1.1.1f-1ubuntu2.24_amd64.deb": "http://archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2.24_amd64.deb",
            "libtinyxml2-6a_7.0.0+dfsg-1build1_amd64.deb": "http://archive.ubuntu.com/ubuntu/pool/universe/t/tinyxml2/libtinyxml2-6a_7.0.0+dfsg-1build1_amd64.deb",
        },
    },
    "aarch64": {
        "compat_lib_dir": "usr/lib/aarch64-linux-gnu",
        "downloads": {
            "libssl1.1_1.1.1f-1ubuntu2.24_arm64.deb": "http://ports.ubuntu.com/ubuntu-ports/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2.24_arm64.deb",
            "libtinyxml2-6a_7.0.0+dfsg-1build1_arm64.deb": "http://ports.ubuntu.com/ubuntu-ports/pool/universe/t/tinyxml2/libtinyxml2-6a_7.0.0+dfsg-1build1_arm64.deb",
        },
    },
}

RUNTIME_LINKS = {
    "libfastrtps.so.2.13": "../../third_party/lib/{arch}/20/libfastrtps.so",
    "libfastcdr.so.2": "../../third_party/lib/{arch}/20/libfastcdr.so",
    "libssl.so.1.1": "../vendor-compat/prefix/{compat_lib_dir}/libssl.so.1.1",
    "libcrypto.so.1.1": "../vendor-compat/prefix/{compat_lib_dir}/libcrypto.so.1.1",
    "libtinyxml2.so.6": "../vendor-compat/prefix/{compat_lib_dir}/libtinyxml2.so.6",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sdk-root", type=Path, required=True)
    return parser.parse_args()


def download_file(url: str, dest: Path) -> None:
    if dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest.with_suffix(dest.suffix + ".tmp")
    try:
        print(f"Downloading {url} -> {dest}", file=sys.stderr)
        with urllib.request.urlopen(url) as response, tmp_path.open("wb") as out:
            shutil.copyfileobj(response, out)
        tmp_path.replace(dest)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        dest.unlink(missing_ok=True)
        raise


def extract_deb(deb_path: Path, prefix: Path) -> None:
    print(f"Extracting {deb_path.name}", file=sys.stderr)
    subprocess.run(
        ["dpkg-deb", "-x", str(deb_path), str(prefix)],
        check=True,
    )


def ensure_symlink(target: Path, link_path: Path) -> None:
    relative_target = os.path.relpath(target, link_path.parent)
    if link_path.is_symlink() and os.readlink(link_path) == relative_target:
        return
    link_path.unlink(missing_ok=True)
    link_path.symlink_to(relative_target)


def main() -> int:
    args = parse_args()
    sdk_root = args.sdk_root.resolve()
    arch = os.uname().machine
    if arch == "amd64":
        arch = "x86_64"
    if arch not in ARCH_CONFIG:
        raise SystemExit(f"Unsupported architecture: {arch}")

    config = ARCH_CONFIG[arch]
    compat_root = sdk_root / ".deps" / "vendor-compat"
    compat_debs = compat_root / "debs"
    compat_prefix = compat_root / "prefix"
    compat_lib_dir = compat_prefix / config["compat_lib_dir"]
    vendor_runtime = sdk_root / ".deps" / "vendor-runtime"
    vendor_third_party_dir = sdk_root / "third_party" / "lib" / arch / "20"

    if not vendor_third_party_dir.exists():
        raise SystemExit(f"Vendor runtime directory not found: {vendor_third_party_dir}")

    for filename, url in config["downloads"].items():
        download_file(url, compat_debs / filename)

    needed_compat_libs = [
        compat_lib_dir / "libssl.so.1.1",
        compat_lib_dir / "libcrypto.so.1.1",
        compat_lib_dir / "libtinyxml2.so.6",
    ]
    if not all(path.exists() for path in needed_compat_libs):
        compat_prefix.mkdir(parents=True, exist_ok=True)
        for filename in config["downloads"]:
            extract_deb(compat_debs / filename, compat_prefix)

    vendor_runtime.mkdir(parents=True, exist_ok=True)
    for link_name, relative_target in RUNTIME_LINKS.items():
        target = (vendor_runtime / relative_target.format(arch=arch, compat_lib_dir=config["compat_lib_dir"])).resolve()
        if not target.exists():
            raise SystemExit(f"Expected runtime target missing: {target}")
        ensure_symlink(target, vendor_runtime / link_name)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
