"""Verified upstream SEA-G2P C ABI. No Python wheel or synthetic phonemes."""
import ctypes as C
import hashlib
import json
import os
import platform
import sys
import tempfile
from pathlib import Path
from urllib.request import urlopen

LOCK = json.loads(Path(__file__).with_name("upstream.lock.json").read_text(encoding="utf-8"))["sea"]
MAX_ASSET = 128 * 1024 * 1024

def platform_key():
    machine = platform.machine().lower()
    machine = {"amd64": "x86_64", "aarch64": "arm64"}.get(machine, machine)
    return platform.system().lower() + "-" + machine

def asset_list(key):
    if key not in LOCK["platforms"]:
        raise RuntimeError("unsupported native platform: " + key)
    return [LOCK["platforms"][key], LOCK["dictionary"]]

def verify(path, spec):
    if not path.is_file() or path.stat().st_size > MAX_ASSET:
        raise RuntimeError("missing or oversized native asset")
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != spec["sha256"]:
            raise RuntimeError("native asset SHA-256 mismatch: " + spec["name"])

def provision(root):
    root.mkdir(parents=True, exist_ok=True)
    for spec in asset_list(platform_key()):
        dest = root / spec["name"]
        if dest.exists():
            verify(dest, spec)
            continue
        url = LOCK["repository"] + "/releases/download/" + LOCK["tag"] + "/" + spec["name"]
        tmp = None
        try:
            with tempfile.NamedTemporaryFile(dir=root, delete=False) as output:
                tmp = Path(output.name)
                with urlopen(url, timeout=60) as response:
                    total = 0
                    while chunk := response.read(65536):
                        total += len(chunk)
                        if total > MAX_ASSET:
                            raise RuntimeError("asset size limit")
                        output.write(chunk)
            verify(tmp, spec)
            os.replace(tmp, dest)
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)

class SEA:
    def __init__(self, root):
        lib, dictionary = asset_list(platform_key())
        root = root.resolve()
        self.version = LOCK['version']
        if os.environ.get('SEA_LOCAL_BUILD') == '1':
            manifest = json.loads((root / 'build.json').read_text(encoding='utf-8'))
            lock_path = root / 'SEA.Cargo.lock'
            lock_sha = hashlib.sha256(lock_path.read_bytes()).hexdigest()
            if manifest['source_revision'] != LOCK['revision'] or manifest['lock_sha256'] != lock_sha or manifest['platform'] != platform_key() or manifest['library']['name'] != lib['name']:
                raise RuntimeError('local build manifest mismatch')
            lib = manifest['library']
            self.version = LOCK['version'] + '-patched.' + lock_sha
        verify(root / lib["name"], lib)
        verify(root / dictionary["name"], dictionary)
        self.lib = C.CDLL(str(root / lib["name"]))
        self.lib.sea_g2p_abi_version.argtypes = []
        self.lib.sea_g2p_abi_version.restype = C.c_int
        if self.lib.sea_g2p_abi_version() != LOCK["abi"]:
            raise RuntimeError("SEA-G2P ABI mismatch")
        self.lib.sea_g2p_open.argtypes = [C.c_char_p]
        self.lib.sea_g2p_open.restype = C.c_void_p
        self.lib.sea_g2p_close.argtypes = [C.c_void_p]
        self.lib.sea_g2p_close.restype = None
        self.lib.sea_g2p_string_free.argtypes = [C.c_void_p]
        self.lib.sea_g2p_string_free.restype = None
        self.lib.sea_g2p_phonemize.argtypes = [C.c_void_p, C.c_char_p, C.c_int]
        self.lib.sea_g2p_phonemize.restype = C.c_void_p
        self.lib.sea_g2p_last_error.argtypes = []
        self.lib.sea_g2p_last_error.restype = C.c_char_p
        self.handle = self.lib.sea_g2p_open(str(root / dictionary["name"]).encode("utf-8"))
        if not self.handle:
            raise RuntimeError("SEA-G2P dictionary open failed")
    def __enter__(self):
        return self
    def __exit__(self, *_):
        self.lib.sea_g2p_close(self.handle)
        self.handle = None
    def phonemize(self, text):
        raw = text.encode("utf-8", "strict")
        if not self.handle or not raw or len(raw) > 8192 or b"\0" in raw:
            raise ValueError("invalid native text")
        ptr = self.lib.sea_g2p_phonemize(self.handle, raw, 0)
        if not ptr:
            raise RuntimeError("SEA-G2P phonemize failed")
        try:
            result = C.string_at(ptr).decode("utf-8", "strict")
            if not result.strip() or len(result.encode("utf-8")) > 32768:
                raise RuntimeError("invalid native phoneme output")
            return result
        finally:
            self.lib.sea_g2p_string_free(ptr)

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: sea_native.py provision|phonemize|version ASSET_DIR")
    op, root = sys.argv[1], Path(sys.argv[2])
    if op == "provision":
        provision(root)
    elif op in ("phonemize", "version"):
        with SEA(root) as engine:
            if op == "version":
                sys.stdout.write(engine.version)
            else:
                text = sys.stdin.buffer.read(8193).decode("utf-8", "strict")
                sys.stdout.buffer.write(engine.phonemize(text).encode("utf-8"))
    else:
        raise SystemExit("unknown operation")

if __name__ == "__main__":
    main()
