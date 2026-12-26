"""Writes the current hash of each theme file into its ?v= in anvil.yaml, changing nothing else in the file.

    python tools/hashes.py        (tools/assets.py does the same but rewrites the whole file)
"""
import hashlib
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    path = ROOT / "anvil.yaml"
    text = path.read_text(encoding="utf-8")

    def new(m):
        f = ROOT / "theme" / "assets" / m.group(1)
        return m.group(0) if not f.exists() else "_/theme/%s?v=%s" % (m.group(1), hashlib.sha1(f.read_bytes()).hexdigest()[:10])

    out = re.sub(r"_/theme/([\w.\-]+)\?v=\w+", new, text)
    path.write_bytes(out.encode("utf-8"))
    print("anvil.yaml: hashes", "updated" if out != text else "already current")


if __name__ == "__main__":
    main()
