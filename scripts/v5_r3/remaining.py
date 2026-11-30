"""Read-only compact snapshot of unfinished case queues."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
for directory in sorted((ROOT/'experiments/v5_r3/matrix').iterdir()):
    if not (directory/'status.json').exists():
        rows=sorted(directory.glob('*/result.json'),key=lambda p:p.stat().st_mtime)
        print(directory.name,len(rows),rows[-1].parent.name if rows else 'not started')
