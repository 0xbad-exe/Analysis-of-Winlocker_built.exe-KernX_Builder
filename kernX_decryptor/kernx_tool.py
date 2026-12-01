#!/usr/bin/env python3
r"""kernx_tool.py - unlock-code generator and file decryptor for the
"Winlocker (#2 Kernx)" / KernX locker.

Recovered from the unpacked sample (classes 1DAEE91E and 86A28B34):
  unlock code = first 8 hex chars of SHA-256(ID + "KernX_Lab")
  file key    = SHA-256(ID + "KernX_Salt_2026")                 (AES-256)
  file format = b"WLKR" | IV (16 bytes) | AES-256-CBC ciphertext, PKCS7

The ID is the 8 hex characters shown on the lock screen ("ID: xxxx-xxxx"),
or the value after "HW:" in C:\ProgramData\Microsoft\Windows\WinHost\sys_id.dat
(a path to that file also works as the ID argument).

usage:
  python3 kernx_tool.py code    <ID>

  folders / mounted volumes:
  python3 kernx_tool.py scan    <file-or-folder> [...]
  python3 kernx_tool.py decrypt --id <ID> --out <dir> <file-or-folder> [...]

  disk images, read-only, no mounting:
  python3 kernx_tool.py scan    --image <img> [--offset SECTORS] [--imgtype T] [--prefix Users/]
  python3 kernx_tool.py decrypt --id <ID> --out <dir> --image <img> [--offset SECTORS] [--imgtype T] [--prefix Users/]

Image mode drives The Sleuth Kit (mmls, fsstat, fls, icat must be on PATH),
so it takes whatever your TSK build reads: raw/dd, E01, VMDK, or a block
device such as /dev/nbd0 from qemu-nbd. If the partition table is gone (the
locker's punishment zeroes the first 10 MB of the disk), NTFS volumes in a
raw image are found again by scanning for their boot sectors.
Nothing is ever written to the source; plaintext goes under --out with the
original folder structure. Needs 'cryptography' or 'pycryptodome'.
"""
import argparse
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys

MAGIC = b"WLKR"
HEADER = len(MAGIC) + 16          # magic + IV
CODE_SALT = "KernX_Lab"
KEY_SALT = "KernX_Salt_2026"
CHUNK = 1 << 20
PROBES = 8


# ---------------------------------------------------------------- AES backend
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    def _cbc(key, iv):
        return Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor().update
except ImportError:
    try:
        from Crypto.Cipher import AES

        def _cbc(key, iv):
            return AES.new(key, AES.MODE_CBC, iv).decrypt
    except ImportError:
        _cbc = None


# ---------------------------------------------------------------- ID handling
def read_id(arg):
    """Accept 'a1b2c3d4', 'a1b2-c3d4', 'ID: a1b2-c3d4', 'HW:a1b2c3d4' or a path to sys_id.dat."""
    if os.path.isfile(arg):
        with open(arg, 'r', encoding='utf-8-sig', errors='replace') as fh:
            arg = fh.read()
    s = arg.strip()
    for prefix in ('ID:', 'HW:'):
        if s.upper().startswith(prefix):
            s = s[len(prefix):]
    s = s.replace('-', '').replace(' ', '').strip()
    if len(s) != 8 or any(c not in '0123456789abcdefABCDEF' for c in s):
        sys.exit('ID should be 8 hex characters, got %r' % s)
    return s


def unlock_codes(id_):
    out = []
    for v in (id_.upper(), id_.lower()):
        c = hashlib.sha256((v + CODE_SALT).encode('utf-8')).hexdigest()[:8].upper()
        if c not in out:
            out.append(c)
    return out


def file_keys(id_):
    """The ID is hashed as stored; the case is tried both ways in case it differs from what you typed."""
    out, seen = [], set()
    for v in (id_, id_.lower(), id_.upper()):
        if v not in seen:
            seen.add(v)
            out.append((v, hashlib.sha256((v + KEY_SALT).encode('utf-8')).digest()))
    return out


# ---------------------------------------------------------------- core crypto
def size_ok(size):
    return size >= HEADER + 16 and (size - HEADER) % 16 == 0


def read_exact(f, n):
    data = b''
    while len(data) < n:
        part = f.read(n - len(data))
        if not part:
            break
        data += part
    return data


def decrypt_from(fin, key, out_path=None):
    """False if the stream has no WLKR header; True after a good decrypt (written to out_path
    if given); raises ValueError on bad padding / truncation (wrong key or damaged file)."""
    hdr = read_exact(fin, HEADER)
    if len(hdr) < HEADER or hdr[:4] != MAGIC:
        return False
    dec = _cbc(key, hdr[4:])
    fout = tmp = None
    try:
        if out_path:
            os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
            tmp = out_path + '.part'
            fout = open(tmp, 'wb')
        buf = pending = b''
        while True:
            chunk = fin.read(CHUNK)
            if not chunk:
                break
            buf += chunk
            n = len(buf) - len(buf) % 16
            if n:
                data = pending + dec(buf[:n])
                buf = buf[n:]
                pending, data = data[-16:], data[:-16]
                if fout:
                    fout.write(data)
        if buf or not pending:
            raise ValueError('truncated ciphertext')
        pad = pending[-1]
        if not (1 <= pad <= 16 and pending[-pad:] == bytes([pad]) * pad):
            raise ValueError('bad padding (wrong key or damaged file)')
        if fout:
            fout.write(pending[:-pad])
            fout.close()
            fout = None
            os.replace(tmp, out_path)
        return True
    finally:
        if fout:
            fout.close()
        if tmp and os.path.exists(tmp):
            os.remove(tmp)


# ---------------------------------------------------------------- sources
class Item:
    def __init__(self, rel, size, opener, label):
        self.rel, self.size, self.open, self.label = rel, size, opener, label


def dir_items(paths):
    for p in paths:
        if os.path.isfile(p):
            todo = [(os.path.dirname(os.path.abspath(p)), os.path.abspath(p))]
        elif os.path.isdir(p):
            root = os.path.abspath(p)
            todo = ((root, os.path.join(d, f)) for d, _, fs in os.walk(root) for f in fs)
        else:
            print('skip (not found): %s' % p, file=sys.stderr)
            continue
        for root, f in todo:
            try:
                size = os.path.getsize(f)
            except OSError:
                continue
            yield Item(os.path.relpath(f, root), size, lambda f=f: open(f, 'rb'), f)


class IcatStream:
    def __init__(self, cmd):
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def read(self, n=-1):
        return self.p.stdout.read(n)

    def close(self):
        if self.p.poll() is None:
            self.p.kill()
        self.p.stdout.close()
        self.p.wait()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class Image:
    """Read-only access to a disk image through The Sleuth Kit command-line tools."""

    def __init__(self, path, imgtype=None):
        missing = [t for t in ('mmls', 'fsstat', 'fls', 'icat') if shutil.which(t) is None]
        if missing:
            sys.exit('Sleuth Kit tools not found on PATH: %s (apt install sleuthkit)' % ', '.join(missing))
        if not os.path.exists(path):
            sys.exit('image not found: %s' % path)
        self.path, self.imgtype = path, imgtype
        self.iopt = ['-i', imgtype] if imgtype else []

    def _run(self, tool, opts, extra=()):
        return subprocess.run([tool] + self.iopt + opts + [self.path] + list(extra),
                              capture_output=True, text=True, errors='replace')

    def is_ntfs(self, off):
        r = self._run('fsstat', ['-o', str(off)])
        return r.returncode == 0 and re.search(r'File System Type:\s*NTFS', r.stdout) is not None

    def volumes(self, forced=None):
        if forced is not None:
            if not self.is_ntfs(forced):
                sys.exit('no NTFS file system at sector %d' % forced)
            return [forced]
        found = []
        r = self._run('mmls', [])
        if r.returncode == 0:
            for line in r.stdout.splitlines():
                m = re.match(r'\s*\d+:\s+(\S+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(.*)$', line)
                if not m or m.group(1) == 'Meta' or m.group(1).startswith('-'):
                    continue
                start = int(m.group(2))
                if start not in found and self.is_ntfs(start):
                    found.append(start)
        if not found and self.is_ntfs(0):
            found.append(0)                     # image of a single volume
        if not found:
            if self.imgtype not in (None, 'raw'):
                sys.exit('no partition table or NTFS volume found; pass --offset <sector>')
            print('no usable partition table - scanning the image for NTFS boot sectors ...', file=sys.stderr)
            for off in find_ntfs_boot_sectors(self.path):
                if self.is_ntfs(off):
                    print('  NTFS volume at sector %d' % off, file=sys.stderr)
                    found.append(off)
        if not found:
            sys.exit('no NTFS volume found (E01/VMDK with a wiped table: pass --offset, or convert to raw)')
        return found

    def items(self, off, prefix=None):
        cmd = ['fls'] + self.iopt + ['-r', '-p', '-l', '-u', '-o', str(off), self.path]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors='replace')
        for line in p.stdout:
            parts = line.rstrip('\n').split('\t')
            if len(parts) < 7:
                continue
            head = parts[0].split()
            if not head or head[0] != 'r/r' or '*' in head:      # regular, allocated files only
                continue
            inode, name = head[-1].rstrip(':'), parts[1]
            if ':' in name:                                      # NTFS alternate data stream
                continue
            if prefix and not name.lower().startswith(prefix.lower()):
                continue
            try:
                size = int(parts[6])
            except ValueError:
                continue
            cmd_cat = ['icat'] + self.iopt + ['-o', str(off), self.path, inode]
            yield Item(name, size, lambda c=cmd_cat: IcatStream(c), '%s (sector %d, inode %s)' % (name, off, inode))
        p.wait()


def find_ntfs_boot_sectors(path, step=1 << 20):
    """Sector offsets of NTFS boot sectors in a raw image, checked at 1 MiB alignment plus the
    old 63-sector alignment; skips past each volume found."""
    found = []
    with open(path, 'rb') as f:
        end = f.seek(0, os.SEEK_END)

        def positions():
            yield 0
            yield 63 * 512
            k = 1
            while k * step < end:
                yield k * step
                k += 1

        next_ok = 0
        for pos in positions():
            if pos < next_ok:
                continue
            f.seek(pos)
            b = f.read(512)
            if len(b) == 512 and b[3:11] == b'NTFS    ' and b[510:512] == b'\x55\xaa':
                bps = struct.unpack_from('<H', b, 11)[0] or 512
                total = struct.unpack_from('<Q', b, 40)[0]
                found.append(pos // 512)
                next_ok = pos + max(total * bps, 512)
    return found


def sources(a):
    """Yield (label, prefix_for_output, iterator of Items)."""
    if a.image:
        img = Image(a.image, a.imgtype)
        vols = img.volumes(a.offset)
        for off in vols:
            yield 'NTFS volume at sector %d' % off, ('vol_%d' % off if len(vols) > 1 else ''), img.items(off, a.prefix)
    else:
        if not a.paths:
            sys.exit('give folders/files, or --image')
        yield 'files', '', dir_items(a.paths)


def has_magic(item):
    try:
        with item.open() as f:
            return read_exact(f, 4) == MAGIC
    except OSError:
        return False


def safe_join(root, prefix, rel):
    parts = [('_' if p in ('..', '.') else p) for p in re.split(r'[\\/]+', rel) if p]
    return os.path.join(root, prefix, *parts) if prefix else os.path.join(root, *parts)


# ---------------------------------------------------------------- commands
def cmd_code(a):
    id_ = read_id(a.id)
    codes = unlock_codes(id_)
    print('ID           : %s' % id_)
    print('unlock code  : %s' % codes[0])
    if len(codes) > 1:
        print('if rejected  : %s   (same ID hashed in the other case)' % codes[1])
    print('note: the 4th wrong code almost certainly triggers the disk wipe + forced BSOD - stop after 3.')


def cmd_scan(a):
    total_enc = total_tmp = 0
    for label, _, items in sources(a):
        enc = tmp = checked = 0
        for it in items:
            if it.rel.lower().endswith('.wlkr.tmp'):
                tmp += 1
                print('leftover  %s   (partial temp file - the original next to it was not replaced)' % it.label)
            elif size_ok(it.size):
                checked += 1
                if checked % 500 == 0:
                    print('  ... %d candidates checked' % checked, file=sys.stderr)
                if has_magic(it):
                    enc += 1
                    if a.verbose:
                        print('encrypted %s' % it.label)
        print('%s: %d encrypted file(s), %d leftover .wlkr.tmp file(s)' % (label, enc, tmp))
        total_enc += enc
        total_tmp += tmp
    if total_enc == 0:
        print('nothing encrypted found')


def pick_key(id_, candidates):
    probes = []
    for it in sorted(candidates, key=lambda i: i.size):
        if has_magic(it):
            probes.append(it)
            if len(probes) == PROBES:
                break
    if not probes:
        return None, 0
    for variant, key in file_keys(id_):
        good = True
        for it in probes:
            try:
                with it.open() as f:
                    if decrypt_from(f, key) is not True:
                        good = False
            except ValueError:
                good = False
            if not good:
                break
        if good:
            print('key          : SHA-256("%s" + "%s")  (checked on %d file(s))' % (variant, KEY_SALT, len(probes)))
            return key, len(probes)
    sys.exit('none of the key variants fits these files - is the ID right?')


def cmd_decrypt(a):
    if _cbc is None:
        sys.exit("need 'cryptography' (apt install python3-cryptography) or 'pycryptodome'")
    id_ = read_id(a.id)
    out_root = os.path.abspath(a.out)
    if a.image and os.path.abspath(a.image).startswith(out_root + os.sep):
        sys.exit('--out must not contain the image')
    grand = 0
    for label, prefix, items in sources(a):
        candidates = [it for it in items if size_ok(it.size)]
        key, _ = pick_key(id_, candidates)
        if key is None:
            print('%s: no encrypted files' % label)
            continue
        ok = fail = skipped = 0
        for n, it in enumerate(candidates, 1):
            if n % 500 == 0:
                print('  ... %d / %d candidates' % (n, len(candidates)), file=sys.stderr)
            dst = safe_join(out_root, prefix, it.rel)
            if os.path.exists(dst) and not a.force:
                skipped += 1
                continue
            try:
                with it.open() as f:
                    done = decrypt_from(f, key, dst)
                if done:
                    ok += 1
                    if a.verbose:
                        print('ok    %s' % it.label)
            except Exception as e:      # keep going on damaged files
                fail += 1
                print('FAIL  %s: %s' % (it.label, e))
        print('%s: decrypted %d, failed %d, skipped (already in --out) %d' % (label, ok, fail, skipped))
        grand += ok
    print('output: %s' % out_root)


def main():
    ap = argparse.ArgumentParser(description='KernX locker: unlock code + file decryption')
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('code', help='compute the unlock code from the ID')
    c.add_argument('id')
    for name in ('scan', 'decrypt'):
        s = sub.add_parser(name, help='%s files in folders or in a disk image' % name)
        if name == 'decrypt':
            s.add_argument('--id', required=True)
            s.add_argument('--out', required=True)
            s.add_argument('--force', action='store_true', help='overwrite files already in --out')
        s.add_argument('--image', help='disk image or block device (read through The Sleuth Kit)')
        s.add_argument('--offset', type=int, help='sector offset of the NTFS volume (skips detection)')
        s.add_argument('--imgtype', help='TSK image type for -i (raw, ewf, vmdk, ...); usually auto')
        s.add_argument('--prefix', help='only paths starting with this, e.g. Users/  (image mode)')
        s.add_argument('-v', '--verbose', action='store_true')
        s.add_argument('paths', nargs='*')
    a = ap.parse_args()
    {'code': cmd_code, 'scan': cmd_scan, 'decrypt': cmd_decrypt}[a.cmd](a)


if __name__ == '__main__':
    main()
