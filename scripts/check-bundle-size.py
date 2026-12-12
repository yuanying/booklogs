import sys
from pathlib import Path


too_large = []
for article in Path("content/posts").glob("*/*/index.md"):
    for path in article.parent.rglob("*"):
        if path.is_file() and (size := path.stat().st_size) > 5_000_000:
            too_large.append((path, size))

for path, size in sorted(too_large):
    print(f"{path}: {size:,} bytes exceeds the 5 MB bundle file limit", file=sys.stderr)

sys.exit(bool(too_large))
