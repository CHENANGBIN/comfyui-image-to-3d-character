"""Shared by Windows and the standalone Colab notebooks (run sync_notebooks.py after edits)."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import uuid


COMFY = ("https://github.com/Comfy-Org/ComfyUI.git", "3345662d7ab15b79fad722a618152b8d3d4dc7a7")
NODES = [
    ("Aero-Ex-ComfyUI-Hi3D", "https://github.com/Aero-Ex/Aero-Ex-ComfyUI-Hi3D.git", "227d18f4fb8938e73ef5f4675a3656aa8d337f76"),
    ("LODTailor-The-Mesh-Trimmer-ComfyuiNode", "https://github.com/Mstafa-awad/LODTailor-The-Mesh-Trimmer-ComfyuiNode.git", "3d25b7d4aa382fa5dac210eb5d8d0eadc4a4f183"),
    ("LODTailor-Bake-Forger", "https://github.com/Mstafa-awad/LODTailor-Bake-Forger.git", "f13589c22558e3ca49dfa87dce709233eb3cc86b"),
    ("WTiVo-FastMergeByDistance", "https://github.com/Mstafa-awad/WTiVo-FastMergeByDistance.git", "5392949165ceed1e74448b1949d6e0dc9b34dd92"),
    ("ComfyUI-Memory-Cleaner", "https://github.com/Mstafa-awad/ComfyUI-Memory-Cleaner.git", "3357282290278c96ffa0da180d43bc5eac5f2286"),
    ("comfyui_ultratex_modular", "https://github.com/Mstafa-awad/UltraTex-ComfyUI-nodes.git", "4dea3ff0c61e0ec0aa82808ffe2299f14089db92"),
    ("ComfyUI-GGUF", "https://github.com/city96/ComfyUI-GGUF.git", "4dfc025e4be06ba9c210bd1189546f7af67f445d"),
]


def checkout(directory, url, commit):
    directory = Path(directory)
    if not directory.exists():
        subprocess.run(["git", "init", "-q", str(directory)], check=True)
        subprocess.run(["git", "-C", str(directory), "remote", "add", "origin", url], check=True)
    if not (directory / ".git").exists():
        raise RuntimeError(f"Expected a Git checkout at {directory}. Use a fresh install directory.")
    git = ["git", "-C", str(directory)]
    origin = subprocess.check_output(git + ["remote", "get-url", "origin"], text=True).strip()
    if origin.removesuffix(".git").lower() != url.removesuffix(".git").lower():
        raise RuntimeError(f"Unexpected Git origin in {directory}. Use a fresh install directory.")
    head = subprocess.run(git + ["rev-parse", "--verify", "--quiet", "HEAD"], capture_output=True, text=True)
    if head.stdout.strip() != commit:
        if subprocess.check_output(git + ["status", "--porcelain", "--untracked-files=no"]):
            raise RuntimeError(f"Save local changes in {directory} before changing versions.")
        subprocess.run(git + ["fetch", "--quiet", "--depth=1", "origin", commit], check=True)
        subprocess.run(git + ["checkout", "--quiet", "--detach", commit], check=True)
    print(f"  {directory.name} @ {commit[:12]}")


# Destination relative to ComfyUI/models, SHA-256, immutable URL, download group.
MODELS = [
    ("checkpoints/hi3d_v1.safetensors",
     "4ab3accc886a8e1ffc799c07d111aa08e1b91b21579730a7e56e4ea626644bfb",
     "https://huggingface.co/Aero-Ex/ComfyUI-Hi3D/resolve/10e577aabc5c3c748f56b1fcc91178f581039312/checkpoints/hi3d_v1.safetensors", "base"),
    ("clip_vision/dinov2-large.safetensors",
     "399fba97a95f22c36834418bc69373364a99af3a1153da1c0fb31db567c92e23",
     "https://huggingface.co/Aero-Ex/ComfyUI-Hi3D/resolve/10e577aabc5c3c748f56b1fcc91178f581039312/clip_vision/dinov2-large.safetensors", "base"),
    ("clip_vision/clip-vit-large-patch14.safetensors",
     "a2bf730a0c7debf160f7a6b50b3aaf3703e7e88ac73de7a314903141db026dcb",
     "https://huggingface.co/Aero-Ex/ComfyUI-Hi3D/resolve/10e577aabc5c3c748f56b1fcc91178f581039312/clip_vision/clip-vit-large-patch14.safetensors", "base"),
    ("background_removal/birefnet.safetensors",
     "9ab37426bf4de0567af6b5d21b16151357149139362e6e8992021b8ce356a154",
     "https://huggingface.co/Comfy-Org/BiRefNet/resolve/884af709e9b795d89dafbf97f29c8d6a2386f5c6/background_removal/birefnet.safetensors", "base"),
    ("diffusion_models/trellis_2_int8_convrot.safetensors",
     "d01952ad137213f6a868f86b6b877026276f84af5eec23069217475a0bad3a31",
     "https://huggingface.co/Comfy-Org/TRELLIS.2/resolve/430a9d09b2416687018c8fe8edced2ad4858a439/diffusion_models/trellis_2_int8_convrot.safetensors", "base"),
    ("vae/trellis_2_shape_vae_bf16.safetensors",
     "de0cb4949a76c59ee5c091a995a69bcc8c51d5aeda939f0c641a50d2a72341f4",
     "https://huggingface.co/Comfy-Org/TRELLIS.2/resolve/430a9d09b2416687018c8fe8edced2ad4858a439/vae/trellis_2_shape_vae_bf16.safetensors", "base"),
    ("clip_vision/dino_v3_L_naf_fp32.safetensors",
     "4ad2ec4e0879a5b5b04cd97325cc37da954a7b6edca5170b86510f17f2b2290f",
     "https://huggingface.co/Comfy-Org/Pixal3D/resolve/f37641be376725d324c56626007cc477f1249a69/clip_vision/dino_v3_L_naf_fp32.safetensors", "base"),
    ("diffusion_models/flux-2-klein-base-9b-Q8_0.gguf",
     "0f625ee27883d25379e897ea7b4328ec13376455bf6c2159f3aef7a801c88f10",
     "https://huggingface.co/unsloth/FLUX.2-klein-base-9B-GGUF/resolve/62ede6c5d20015b63112603ae59b556ca75f5bc9/flux-2-klein-base-9b-Q8_0.gguf", "base"),
    ("diffusion_models/flux-2-klein-base-9b-Q4_0.gguf",
     "02d4c2b55b5a6d4aca65eafd0f0eabe8c1e3837391042b6879be04eb99c7e116",
     "https://huggingface.co/unsloth/FLUX.2-klein-base-9B-GGUF/resolve/62ede6c5d20015b63112603ae59b556ca75f5bc9/flux-2-klein-base-9b-Q4_0.gguf", "q4"),
    ("text_encoders/Qwen3-8B-Q4_K_M.gguf",
     "120307ba529eb2439d6c430d94104dabd578497bc7bfe7e322b5d9933b449bd4",
     "https://huggingface.co/unsloth/Qwen3-8B-GGUF/resolve/a6adef130ffb23ddaf1a62fec9dced968c9bc482/Qwen3-8B-Q4_K_M.gguf", "base"),
    ("vae/flux2-vae.safetensors",
     "d64f3a68e1cc4f9f4e29b6e0da38a0204fe9a49f2d4053f0ec1fa1ca02f9c4b5",
     "https://huggingface.co/Comfy-Org/flux2-dev/resolve/9630c1b4b6e690497ae0c19bb6b1b35d4ebedcb7/split_files/vae/flux2-vae.safetensors", "base"),
    ("diffusion_models/pixal3d_int8_convrot.safetensors",
     "4621eac3b715484f79303c7152af641fe0b2b14f4d0e3d394fd6922d00f955ec",
     "https://huggingface.co/Comfy-Org/Pixal3D/resolve/f37641be376725d324c56626007cc477f1249a69/diffusion_models/pixal3d_int8_convrot.safetensors", "realistic"),
    ("geometry_estimation/moge_2_vitl_normal_fp16.safetensors",
     "cb1a692d03235671e959e81360d7b4d9f44aefadb1f852d6ca6aa17799d5e31f",
     "https://huggingface.co/Comfy-Org/MoGe/resolve/1484985258ba7ef45c314144fcf0e90924ffbf44/geometry_estimation/moge_2_vitl_normal_fp16.safetensors", "realistic"),
    ("loras/ultratex_flux2.safetensors",
     "3b1915177a81bc2ab43f501355bf39113df0128e6cbc6fedf8b8621d5e06a01c",
     "https://www.modelscope.ai/models/Yibo-Zhang/UltraTex/resolve/526614b481738d367f91889e531b6e30545fdf59/flux2/lora/dit_lora.safetensors", "base"),
    ("loras/ultratex_flux2_mr.safetensors",
     "13e94f5a30a789b1e3e76d8c96cbba5f52fb2f68411e56377f382e145da23fc1",
     "https://www.modelscope.ai/models/Yibo-Zhang/UltraTex/resolve/a9c9bbdd0c299f4015198672c87c6ea870e8b213/flux2_mr/lora/dit_lora.safetensors", "base"),
    ("ultratex/ultratex_flux2_decoder.pt",
     "981dc4c52481687c6da4e6211617615a2b2bcc33456e1953ee6c5478aa00025b",
     "https://www.modelscope.ai/models/Yibo-Zhang/UltraTex/resolve/13bfe2d6bab5325141203902a3cd671b7faacfcb/flux2/decoder.pt", "base"),
]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def download(target, expected, url):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_file() and digest(target) == expected:
        print(f"  Verified {target.name}")
        return
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise RuntimeError(f"Unexpected download destination: {target}")
    part = target.with_name(target.name + ".part")
    if part.is_symlink():
        raise RuntimeError(f"Unexpected download symlink: {part}")
    print(f"  Downloading {target.name}", flush=True)
    if shutil.which("aria2c"):
        cmd = ["aria2c", "--console-log-level=warn", "--auto-file-renaming=false",
               "-c", "-x", "16", "-s", "16", "-k", "1M", "-d", str(part.parent), "-o", part.name]
    else:
        cmd = ["curl", "--fail", "--location", "--retry", "3", "-C", "-", "-o", str(part)]
    if not part.is_file() or digest(part) != expected:
        subprocess.run(cmd + [url], check=True)
        if digest(part) != expected:
            part.unlink()
            raise RuntimeError(f"SHA-256 mismatch for {target.name}. Retry setup.")
    if target.exists():
        backup = target.with_name(f"{target.name}.{uuid.uuid4().hex}.bak")
        target.rename(backup)
        print(f"  Previous file preserved at {backup}")
    part.replace(target)


def install_models(directory, profile, q4=True):
    for name, checksum, url, group in MODELS:
        if group == "realistic" and profile == "chibi":
            continue
        if group == "q4" and not q4:
            continue
        download(Path(directory) / name, checksum, url)
