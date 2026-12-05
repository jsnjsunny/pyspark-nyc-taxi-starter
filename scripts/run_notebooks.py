"""Run every lesson notebook and save the charts into the notebook file.

From the project folder:

    python scripts/run_notebooks.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    try:
        import nbformat
        from nbclient import NotebookClient
    except ImportError:
        print("Install the notebook tools first: python -m pip install -r requirements-dev.txt")
        print("请先安装笔记本工具：python -m pip install -r requirements-dev.txt")
        sys.exit(1)

    paths = sorted((ROOT / "notebooks").glob("[0-9]*.ipynb"))
    if not paths:
        print("No lesson notebooks found in notebooks/.")
        print("在 notebooks/ 里没有找到课程笔记本。")
        sys.exit(1)

    for path in paths:
        print(f"Running {path.name} ...", flush=True)
        notebook = nbformat.read(path, as_version=4)
        client = NotebookClient(
            notebook,
            timeout=900,
            kernel_name="python3",
            resources={"metadata": {"path": str(ROOT)}},
        )
        client.execute()
        nbformat.write(notebook, path)
        print(f"Saved {path.name}", flush=True)

    print("All lessons ran. / 全部课程已跑完。")


if __name__ == "__main__":
    main()
