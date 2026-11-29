from pathlib import Path
path = Path(r"C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v2\resources\theme_qt.py")
text = path.read_text(encoding="utf-8")
old = '''if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate ProtoLink A QSS resources")
    parser.add_argument("--out", default=".", help="output directory")
    args = parser.parse_args()
    for path in write_qss(args.out):
        print(path)
'''
if old not in text:
    raise SystemExit("old CLI block not found")
text = text.replace(old, "", 1)
text = text.rstrip() + '''

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate ProtoLink A v2 QSS resources")
    parser.add_argument("--out", default=".", help="output directory")
    args = parser.parse_args()
    for path in write_qss(args.out):
        print(path)
'''
path.write_text(text, encoding="utf-8")
print(path.stat().st_size)
