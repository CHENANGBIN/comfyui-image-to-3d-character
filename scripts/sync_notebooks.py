"""Keep the two Colab files standalone while sharing the tested asset installer."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "# BEGIN scripts/setup_assets.py\n"
END = "# END scripts/setup_assets.py\n"


def sync(notebook):
    code = notebook["cells"][2]["source"]
    start, end = code.index(START), code.index(END)
    shared = (ROOT / "scripts/setup_assets.py").read_text(encoding="utf-8")
    code[start + 1:end] = shared.splitlines(keepends=True)


if __name__ == "__main__":
    for path in ROOT.glob("ImageTo3D_*_Colab_L4.ipynb"):
        notebook = json.loads(path.read_text(encoding="utf-8"))
        sync(notebook)
        path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
