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

echo "== Sign =="
KS="$ROOT/vnm_upload.keystore"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -v -keystore "$KS" -alias vnm -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=QYVRO Ban Checker, O=QYVRO Apps, C=US" -storepass qyvrro123 -keypass qyvrro123
fi

if command -v apksigner >/dev/null 2>&1; then
  apksigner sign --ks "$KS" --ks-key-alias vnm --ks-pass pass:qyvrro123 --key-pass pass:qyvrro123 \
    --out "$OUT/QYVRO_BAN_CHECKER_WA_EDITION.apk" "$WORK/unsigned.apk"
  apksigner verify --print-certs "$OUT/QYVRO_BAN_CHECKER_WA_EDITION.apk" | head -5 || true
elif [ -n "${UBER_APK_SIGNER:-}" ] && [ -f "$UBER_APK_SIGNER" ]; then
  java -jar "$UBER_APK_SIGNER" --apks "$WORK/unsigned.apk" --ks "$KS" --ksAlias vnm --ksPass qyvrro123 --ksKeyPass qyvrro123 --out "$WORK/signed"
  # uber-apk-signer names output; pick the signed one
  signed=$(ls "$WORK/signed"/*.apk | head -1)
  cp "$signed" "$OUT/QYVRO_BAN_CHECKER_WA_EDITION.apk"
else
  echo "No signer found"; exit 1
fi

echo "== Done =="
ls -lh "$OUT/QYVRO_BAN_CHECKER_WA_EDITION.apk"
