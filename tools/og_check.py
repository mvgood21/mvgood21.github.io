#!/usr/bin/env python3
"""Are the committed share images what tools/og.py would draw today? Read-only for the repository.

  python tools/og_check.py        # exit 1 if an image is stale or missing (about 1 minute, needs Pillow)

build.py --check never redraws images (it is standard library only and runs before every commit), so a page can
pass it with a share image that still shows the old screenshot (2026-12-16: the Trimbox article images said 10
car models after the page said 11). This copies the working tree's tracked files to a temporary folder, runs og.py there and
compares every file og.py wrote with the one in the working tree. Run it after changing a screenshot, an icon,
data/apps.json or a title; to fix a stale image, run tools/og.py and commit the files listed here.

Images under assets/og/ that og.py no longer writes are listed as "unused" and do not fail the check.
"""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def same(a, b):
    """Byte-equal; an SVG may differ in line endings only (git can check it out with CRLF)."""
    with open(a, "rb") as f, open(b, "rb") as g:
        x, y = f.read(), g.read()
    if a.endswith(".svg"):
        x, y = x.replace(b"\r\n", b"\n"), y.replace(b"\r\n", b"\n")
    return x == y


def stamps(root, files):
    return {f: os.stat(os.path.join(root, f)).st_mtime_ns for f in files if os.path.isfile(os.path.join(root, f))}


def walk(root):
    out = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        out += [os.path.relpath(os.path.join(base, n), root).replace("\\", "/") for n in names]
    return out


def compare(root, drawn, written):
    """written: files og.py wrote in the copy `drawn`. Returns (stale, missing, unused), sorted."""
    missing = sorted(f for f in written if not os.path.isfile(os.path.join(root, f)))
    stale = sorted(f for f in written if f not in missing and not same(os.path.join(root, f), os.path.join(drawn, f)))
    og = os.path.join(root, "assets/og")
    have = ["assets/og/" + n for n in os.listdir(og)] if os.path.isdir(og) else []
    return stale, missing, sorted(set(have) - set(written))


def main():
    tracked = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, check=True).stdout
    tracked = [f for f in tracked.decode("utf-8").split("\0") if f and os.path.isfile(os.path.join(ROOT, f))]
    with tempfile.TemporaryDirectory(prefix="og-check-") as tmp:
        for f in tracked:
            os.makedirs(os.path.dirname(os.path.join(tmp, f)) or tmp, exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, f), os.path.join(tmp, f))
            os.utime(os.path.join(tmp, f), (0, 0))          # every later write is visible in the mtime
        before = stamps(tmp, tracked)
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, "tools/og.py"], cwd=tmp, env=env, capture_output=True)
        if r.returncode:
            sys.exit("og.py failed:\n" + (r.stdout + r.stderr).decode("utf-8", "replace")[-2000:])
        after = stamps(tmp, walk(tmp))
        written = [f for f, t in after.items() if before.get(f) != t]
        stale, missing, unused = compare(ROOT, tmp, written)
    for label, files in (("stale", stale), ("missing", missing), ("unused", unused)):
        for f in files:
            print(f"{label}: {f}")
    print(f"{len(written)} images drawn: {len(stale)} stale, {len(missing)} missing, {len(unused)} unused")
    sys.exit(1 if stale or missing else 0)


if __name__ == "__main__":
    main()
