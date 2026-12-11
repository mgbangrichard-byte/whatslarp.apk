#!/usr/bin/env python3
"""zipalign equivalent (pre-signing step).

Rewrites an unsigned APK so every stored entry's data is aligned:
4096 bytes for .so files, 4 bytes for everything else (resources.arsc
requires stored + 4-byte alignment). Compression, CRCs, timestamps and
data descriptors are copied verbatim; only local-header extra padding
and central-directory offsets change.

Usage: align_apk.py in.apk out.apk
"""
import struct
import sys

src, dst = sys.argv[1], sys.argv[2]
blob = open(src, 'rb').read()

# Locate End Of Central Directory
eocd_pos = blob.rfind(b'PK\x05\x06')
if eocd_pos < 0:
    sys.exit('EOCD not found')
disk, cd_disk, n_disk, n_total, cd_size, cd_off, comment_len = struct.unpack_from(
    '<HHHHIIH', blob, eocd_pos + 4)
comment = blob[eocd_pos + 22:eocd_pos + 22 + comment_len]

out = bytearray()
central = []
pos = 0
while pos < cd_off:
    if blob[pos:pos + 4] != b'PK\x03\x04':
        break  # APK signing block or unrelated data: stop copying entries
    (ver, flag, method, mtime, mdate, crc, csize, usize, nlen, elen) = struct.unpack_from(
        '<HHHHHIIIHH', blob, pos + 4)
    name = blob[pos + 30:pos + 30 + nlen]
    extra = blob[pos + 30 + nlen:pos + 30 + nlen + elen]
    data_start = pos + 30 + nlen + elen
    data = blob[data_start:data_start + csize]
    desc_len = 16 if (flag & 0x08 and blob[data_start + csize:data_start + csize + 4] == b'PK\x07\x08') else (12 if flag & 0x08 else 0)
    descriptor = blob[data_start + csize:data_start + csize + desc_len]

    new_extra = extra
    if method == 0:  # stored
        align = 4096 if name.endswith(b'.so') else 4
        # total local header length with new extra must land data on boundary
        base = len(out) + 30 + nlen + len(extra)
        pad_needed = (-base) % align
        if pad_needed:
            if pad_needed < 4:
                pad_needed += align
            block = struct.pack('<HH', 0xFFFF, pad_needed - 4) + b'\x00' * (pad_needed - 4)
            new_extra = extra + block

    new_offset = len(out)
    out += struct.pack('<IHHHHHIIIHH', 0x04034B50, ver, flag, method, mtime, mdate,
                        crc, csize, usize, nlen, len(new_extra))
    out += name + new_extra + data + descriptor
    central.append((pos, new_offset))
    pos = data_start + csize + desc_len

new_cd_off = len(out)

# Rebuild central directory from original, patching offsets
cd = bytearray()
cpos = cd_off
by_old = dict(central)
for _ in range(n_total):
    if blob[cpos:cpos + 4] != b'PK\x01\x02':
        break
    hlen = 46 + struct.unpack_from('<H', blob, cpos + 28)[0] \
        + struct.unpack_from('<H', blob, cpos + 30)[0] \
        + struct.unpack_from('<H', blob, cpos + 32)[0]
    entry = bytearray(blob[cpos:cpos + hlen])
    old_local = struct.unpack_from('<I', entry, 42)[0]
    if old_local in by_old:
        struct.pack_into('<I', entry, 42, by_old[old_local])
    cd += entry
    cpos += hlen

out += cd
out += struct.pack('<IHHHHIIH', 0x06054B50, disk, cd_disk, n_disk, n_total,
                    len(cd), new_cd_off, len(comment)) + comment

open(dst, 'wb').write(out)
print(f'aligned: {src} -> {dst} ({len(blob)} -> {len(out)} bytes, {n_total} entries)')
