#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$ROOT/build_work"
APKTOOL="${APKTOOL:-apktool}"
AAPT2="${AAPT2:-}"
OUT="$ROOT/dist"
mkdir -p "$WORK" "$OUT"

echo "== Extract splits =="
python3 - <<'PY'
import zipfile
z=zipfile.ZipFile('whatslarp.apks')
z.extract('base.apk','build_work')
z.extract('split_config.arm64_v8a.apk','build_work')
print('ok')
PY

echo "== Decode base =="
rm -rf "$WORK/src"
$APKTOOL d -f -o "$WORK/src" "$WORK/base.apk"

echo "== Inject arm64 libs =="
mkdir -p "$WORK/src/lib/arm64-v8a"
unzip -o "$WORK/split_config.arm64_v8a.apk" 'lib/arm64-v8a/*' -d "$WORK/" >/dev/null
cp "$WORK/lib/arm64-v8a/"* "$WORK/src/lib/arm64-v8a/"

echo "== Apply mods =="
cp "$ROOT/dick.jpeg" "$WORK/dick.jpeg" || true
python3 "$ROOT/scripts/mod.py" "$WORK/src"

echo "== Build =="
rm -rf "$WORK/src/build"
# -j 1 reduces memory pressure (smali dex build)
if [ -n "$AAPT2" ] && [ -x "$(command -v "$AAPT2" 2>/dev/null || true)" ]; then
  $APKTOOL b -j 1 --aapt "$AAPT2" -o "$WORK/unsigned.apk" "$WORK/src"
else
  $APKTOOL b -j 1 -o "$WORK/unsigned.apk" "$WORK/src"
fi

echo "== Store native libs (extractNativeLibs=false requires STORED .so) =="
# apktool rebuilds libs DEFLATED. With extractNativeLibs="false" the package
# installer rejects the APK unless every lib/*.so is stored uncompressed and
# then 4096-aligned. zipalign alone cannot fix compressed entries.
STORED="$WORK/stored.apk"
python3 "$ROOT/scripts/native_libs.py" "$WORK/unsigned.apk" "$STORED"

echo "== Align (required before signing; unaligned APKs fail to parse on device) =="
ALIGNED="$WORK/aligned.apk"
if command -v zipalign >/dev/null 2>&1; then
  zipalign -f -p 4 "$STORED" "$ALIGNED"
elif [ -f "$ROOT/scripts/align_apk.py" ]; then
  python3 "$ROOT/scripts/align_apk.py" "$STORED" "$ALIGNED"
else
  echo "WARNING: no aligner found, signing unaligned APK"
  ALIGNED="$STORED"
fi

echo "== Sign =="
KS="$ROOT/vnm_upload.keystore"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -v -keystore "$KS" -alias vnm -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=QYVRO Ban Checker, O=QYVRO Apps, C=US" -storepass qyvrro123 -keypass qyvrro123
fi

if command -v apksigner >/dev/null 2>&1; then
  apksigner sign --ks "$KS" --ks-key-alias vnm --ks-pass pass:qyvrro123 --key-pass pass:qyvrro123 \
    --out "$OUT/QYVRO_BAN_CHECKER_WA_EDITION.apk" "$ALIGNED"
elif [ -n "${UBER_APK_SIGNER:-}" ] && [ -f "$UBER_APK_SIGNER" ]; then
  java -jar "$UBER_APK_SIGNER" --apks "$ALIGNED" --ks "$KS" --ksAlias vnm --ksPass qyvrro123 --ksKeyPass qyvrro123 --out "$WORK/signed"
  # uber-apk-signer names output; pick the signed one
  signed=$(ls "$WORK/signed"/*.apk | head -1)
  cp "$signed" "$OUT/QYVRO_BAN_CHECKER_WA_EDITION.apk"
else
  echo "No signer found"; exit 1
fi

echo "== Verify (fail the build if the APK does not parse) =="
FINAL="$OUT/QYVRO_BAN_CHECKER_WA_EDITION.apk"
unzip -t "$FINAL" >/dev/null && echo "zip OK"

# extractNativeLibs=false: any compressed .so makes the APK unparseable.
python3 - "$FINAL" <<'PY'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
bad = [i.filename for i in z.infolist()
       if i.filename.endswith('.so') and i.compress_type != zipfile.ZIP_STORED]
if bad:
    print('FATAL: native libs are compressed:', bad)
    sys.exit(1)
print('native libs stored OK')
PY

# Alignment is the #1 cause of "Problem parsing the package": with
# extractNativeLibs=false every stored .so must be 4096-aligned and
# resources.arsc 4-aligned. zipalign -c verifies exactly that, so make
# it a hard failure instead of a warning.
if command -v zipalign >/dev/null 2>&1; then
  zipalign -c -p 4 "$FINAL" || { echo "FATAL: APK is not aligned"; exit 1; }
  echo "align OK (so=4096, other=4)"
else
  python3 - "$FINAL" <<'PY'
import struct, sys, zipfile
blob = open(sys.argv[1], 'rb').read()
z = zipfile.ZipFile(sys.argv[1])
bad = []
for i in z.infolist():
    if i.compress_type != 0 or not (i.filename.endswith('.so') or i.filename == 'resources.arsc'):
        continue
    pos = i.header_offset
    if blob[pos:pos + 4] != b'PK\x03\x04':
        bad.append((i.filename, 'bad local header', 0))
        continue
    # read filename/extra lengths from the LOCAL header: the central
    # directory copy of the extra field is not padded the same way.
    nlen, elen = struct.unpack_from('<HH', blob, pos + 26)
    off = pos + 30 + nlen + elen
    need = 4096 if i.filename.endswith('.so') else 4
    if off % need:
        bad.append((i.filename, off % need, need))
if bad:
    print('FATAL: misaligned entries:', bad[:5])
    sys.exit(1)
print('align OK (python check)')
PY
fi

if command -v apksigner >/dev/null 2>&1; then
  apksigner verify --verbose "$FINAL" | head -8 || exit 1
else
  echo "WARNING: apksigner not installed, signature scheme not verified"
fi

for b in aapt2 aapt; do
  if command -v "$b" >/dev/null 2>&1; then
    "$b" dump badging "$FINAL" >/dev/null || { echo "FATAL: $b cannot parse the APK"; exit 1; }
    echo "manifest OK ($b)"
    break
  fi
done

echo "== Done =="
ls -lh "$FINAL"
