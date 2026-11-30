# NOTE this file was written by an AI (Claude), not me. it's just a dev helper for copying
# files to the pico and is not part of the game or the code submission
# usage: uv run python tools/deploy.py [--dry-run] [--all] [--mpy]
# --mpy compiles .py files (except main.py) with mpy-cross and copies the .mpy instead, then removes
# the old .py from the pico because micropython loads the .py if both exist. needs mpy-cross on PATH

import fnmatch
import os
import shutil
import subprocess
import sys

# folders and files that live on the pico
DEVICE = ["main.py", "configs/", "drivers/", "engine/", "fonts/", "game/", "graphics/", "hardware/"]
EXCLUDE = [
    "*__pycache__*",
    "fonts/*/maps/*",
    "fonts/spleen/ezFBfont_spleen_5x8_ascii_08.py",
    "fonts/spleen/ezFBfont_spleen_8x16_ascii_14.py",
]
CHUNK = 15
# rp2350 native code arch, needed for drivers that use @micropython.native/viper
MPY_ARCH = "armv7emsp"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build", "mpy")


def on_device(path):
    if not any(path == d or path.startswith(d) for d in DEVICE):
        return False
    return not any(fnmatch.fnmatch(path, e) for e in EXCLUDE)


def git_files(all_files):
    if all_files:
        out = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
        return [l for l in out.splitlines() if l], []
    out = subprocess.run(
        ["git", "status", "--porcelain", "-uall"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    files, deleted = [], []
    for line in out.splitlines():
        status, path = line[:2], line[3:]
        if " -> " in path:
            path = path.split(" -> ")[1]
        path = path.strip('"')
        if "D" in status:
            deleted.append(path)
        else:
            files.append(path)
    return files, deleted


def mpremote(args):
    return subprocess.run(
        [sys.executable, "-m", "mpremote", *args], cwd=ROOT, stdin=subprocess.DEVNULL
    ).returncode


def compile_mpy(f, mpy_cross):
    out = os.path.join(BUILD, f[:-3] + ".mpy")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    r = subprocess.run(
        [mpy_cross, "-march=" + MPY_ARCH, "-o", out, f], cwd=ROOT, capture_output=True, text=True
    )
    if r.returncode != 0:
        sys.exit("mpy-cross failed on " + f + "\n" + r.stderr)
    return out


def main():
    all_files = "--all" in sys.argv
    dry = "--dry-run" in sys.argv
    use_mpy = "--mpy" in sys.argv
    files, deleted = git_files(all_files)
    files = sorted(f for f in files if on_device(f) and os.path.isfile(os.path.join(ROOT, f)))
    deleted = [f for f in deleted if on_device(f)]

    mpy_cross = None
    if use_mpy:
        mpy_cross = shutil.which("mpy-cross")
        if mpy_cross is None:
            sys.exit("mpy-cross not found on PATH (uv tool install mpy-cross)")

    # (local source, path on pico, stale .py to remove from the pico after copying)
    copies = []
    for f in files:
        if use_mpy and f.endswith(".py") and f != "main.py":
            dest = f[:-3] + ".mpy"
            src = compile_mpy(f, mpy_cross) if not dry else f
            copies.append((src, dest, f))
        else:
            copies.append((f, f, None))

    if not copies:
        print("nothing to copy")
    for src, dest, stale in copies:
        print("copy", dest, "(compiled)" if stale else "", flush=True)
    for f in deleted:
        print("deleted locally, still on pico:", f, flush=True)
    if dry or not copies:
        return

    # mpremote mkdir fails if the dir exists, so make them all in one go and ignore that
    dirs = set()
    for _, f, _ in copies:
        parts = f.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            dirs.add("/".join(parts[:i]))
    if dirs:
        code = "import os\nfor d in %r:\n    try:\n        os.mkdir(d)\n    except OSError:\n        pass\n" % sorted(dirs, key=lambda d: d.count("/"))
        if mpremote(["exec", code]) != 0:
            sys.exit("failed to make dirs, is the pico plugged in?")

    for i in range(0, len(copies), CHUNK):
        args = []
        for src, dest, _ in copies[i : i + CHUNK]:
            args += ["cp", src, ":" + dest, "+"]
        if mpremote(args[:-1]) != 0:
            sys.exit("copy failed")
    print("copied", len(copies), "files")

    stale = [s for _, _, s in copies if s is not None]
    if stale:
        code = "import os\nfor f in %r:\n    try:\n        os.remove(f)\n    except OSError:\n        pass\n" % stale
        if mpremote(["exec", code]) != 0:
            sys.exit("failed to remove old .py files from the pico")
        print("removed", len(stale), "old .py files from the pico")


main()
