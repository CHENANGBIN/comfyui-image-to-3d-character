"""Windows installer. The PowerShell entry point passes paths as separate arguments."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from setup_assets import COMFY, NODES, checkout, download, install_models


REPO = Path(__file__).resolve().parents[1]
LOCATION = REPO / "scripts" / ".install-root"
BLENDER = "blender-5.0.0-windows-x64"


def install_blender(root):
    destination = root / "blender"
    exe = destination / "blender.exe"
    if exe.is_file():
        return exe
    if destination.exists() or destination.is_symlink():
        raise RuntimeError(f"Preserving existing {destination} without blender.exe. Choose another -InstallRoot.")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        archive = Path(tmp) / (BLENDER + ".zip")
        download(archive, "14d491b6e491c35950b89bac8caa4ab7115596cc056775f427806d3ea2eac698",
                 f"https://download.blender.org/release/Blender5.0/{archive.name}")
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        extracted = Path(tmp) / BLENDER
        if not (extracted / "blender.exe").is_file():
            raise RuntimeError("Unexpected Blender archive structure.")
        extracted.rename(destination)
    return exe


def launch(root):
    if root is None:
        root = Path(LOCATION.read_text(encoding="utf-8").strip()) if LOCATION.is_file() else REPO
    comfy = root / "ComfyUI"
    python = comfy / ".venv/Scripts/python.exe"
    if not python.is_file() or not (comfy / "main.py").is_file():
        raise RuntimeError(f"ComfyUI missing at {comfy}. Run setup_windows.bat first.")
    return subprocess.call([str(python), "main.py", "--auto-launch"], cwd=comfy)


def install(root, profile, torch_index, skip_models):
    if sys.version_info[:2] not in ((3, 11), (3, 12)):
        raise RuntimeError("Use Python 3.11 or 3.12 for Windows setup.")
    for tool in ("git", "aria2c" if shutil.which("aria2c") else "curl"):
        if not shutil.which(tool):
            raise RuntimeError(f"Install {tool} and add it to PATH.")
    if shutil.which("nvidia-smi"):
        subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
    root.mkdir(parents=True, exist_ok=True)
    print(f"Installing in {root}", flush=True)
    blender = install_blender(root)
    subprocess.run([str(blender), "--version"], check=True)

    comfy = root / "ComfyUI"
    checkout(comfy, *COMFY)
    nodes = comfy / "custom_nodes"
    for folder, url, commit in NODES:
        checkout(nodes / folder, url, commit)

    venv = comfy / ".venv"
    python = venv / "Scripts/python.exe"
    if not python.is_file():
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    pip = [str(python), "-m", "pip"]
    subprocess.run(pip + ["install", "--upgrade", "pip"], check=True)
    torch = ["torch==2.8.0", "torchvision==0.23.0", "torchaudio==2.8.0"]
    subprocess.run(pip + ["install", *torch, "--index-url", torch_index], check=True)
    subprocess.run(pip + ["install", *torch, "triton-windows==3.4.0.post21",
                          "-r", str(comfy / "requirements.txt"),
                          "-r", str(nodes / "comfyui_ultratex_modular/requirements.txt"),
                          "-r", str(nodes / "ComfyUI-GGUF/requirements.txt")], check=True)
    subprocess.run(pip + ["check"], check=True)
    subprocess.run([str(python), "-c", "import torch, triton, gguf, moderngl"], check=True)

    if not skip_models:
        install_models(comfy / "models", profile)
    workflows = comfy / "user/default/workflows/ImageTo3D"
    shutil.copytree(REPO / "workflows", workflows, dirs_exist_ok=True)
    LOCATION.write_text(str(root), encoding="utf-8")
    print("Setup complete. Run scripts/run_windows.bat to start.")
    print(f"Set node 324 in Step03_Tex.json / Step02_Tex_PixarQ.json to {blender}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path)
    parser.add_argument("--profile", choices=["all", "chibi"], default="all")
    parser.add_argument("--torch-index", default="https://download.pytorch.org/whl/cu128")
    parser.add_argument("--skip-models", action="store_true")
    parser.add_argument("--launch", action="store_true")
    args = parser.parse_args()
    try:
        if args.launch:
            sys.exit(launch(args.root.resolve() if args.root else None))
        install((args.root or REPO).resolve(), args.profile, args.torch_index, args.skip_models)
    except (OSError, RuntimeError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        sys.exit(f"[Error] {error}")
