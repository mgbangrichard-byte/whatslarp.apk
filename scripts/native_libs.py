#!/usr/bin/env python3
"""Force every native library in an APK to be STORED (uncompressed).

When AndroidManifest.xml has android:extractNativeLibs="false", the package
installer requires each lib/*.so to be stored uncompressed and 4096-byte
aligned. apktool rebuilds APKs with the libs DEFLATED, which makes the APK
fail at install time with "Problem parsing the package".

Run this BEFORE zipalign:

    python3 native_libs.py unsigned.apk stored.apk

All other entries keep their original compression method. zipalign must run
afterwards so the stored .so files land on page boundaries.
"""
import sys
import zipfile


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2

    src, dst = sys.argv[1], sys.argv[2]
    converted = 0

    with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)

            if info.filename.endswith(".so") and info.compress_type != zipfile.ZIP_STORED:
                info.compress_type = zipfile.ZIP_STORED
                converted += 1

            zout.writestr(info, data)

    print(f"native libs stored: {converted} file(s) rewritten in {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
