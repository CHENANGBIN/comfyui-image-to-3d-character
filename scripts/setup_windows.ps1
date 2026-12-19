<#
.SYNOPSIS
  Windows one-click setup for the Image-to-3D Character Pipeline
  (ComfyUI + 7 pinned custom nodes + Blender 5.0 + 16 public models, no HF_TOKEN needed).
  Mirrors ImageTo3D_Character_Colab_L4.ipynb.
.NOTE
  Untested end-to-end on a high-VRAM local Windows GPU; use Colab L4 if VRAM < 16 GB.
#>

param(
    [string]$InstallRoot = (Split-Path -Parent $PSScriptRoot),
    [ValidateSet("all", "chibi")]
    [string]$Profile = "all",
    [string]$TorchIndexUrl = "https://download.pytorch.org/whl/cu126",
    [switch]$SkipModels
)

$ErrorActionPreference = "Stop"
$RepoRoot   = Split-Path -Parent $PSScriptRoot
$ComfyDir   = Join-Path $InstallRoot "ComfyUI"
$NodesDir   = Join-Path $ComfyDir "custom_nodes"
$ModelsDir  = Join-Path $ComfyDir "models"
$BlenderDir = Join-Path $InstallRoot "blender"
$VenvDir    = Join-Path $ComfyDir ".venv"
$VenvPy     = Join-Path $VenvDir "Scripts\python.exe"

function Require-Cmd($name, $hint) {
    if (-not (Get-Command $name -ErrorAction SilentlyContinue)) {
        throw "Missing required tool '$name'. $hint"
    }
}

Write-Host "=== [1/6] Checking prerequisites ===" -ForegroundColor Cyan
Require-Cmd "git"    "Install Git for Windows: https://git-scm.com/download/win"
Require-Cmd "python" "Install Python 3.11 or 3.12 (add to PATH): https://www.python.org/downloads/"
if (Get-Command "nvidia-smi" -ErrorAction SilentlyContinue) {
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
} else {
    Write-Warning "nvidia-smi not found. An NVIDIA GPU (16 GB+ VRAM recommended) is required."
}
Write-Host "Install root: $InstallRoot"

Write-Host "`n=== [2/6] Installing ComfyUI & Python venv ===" -ForegroundColor Cyan
if (-not (Test-Path $ComfyDir)) {
    git clone --depth 1 https://github.com/Comfy-Org/ComfyUI.git $ComfyDir
    if ($LASTEXITCODE -ne 0) { throw "git clone ComfyUI failed." }
}
if (-not (Test-Path $VenvPy)) {
    python -m venv $VenvDir
    if ($LASTEXITCODE -ne 0) { throw "Failed to create venv." }
}
& $VenvPy -m pip install --upgrade pip -q
& $VenvPy -m pip install torch torchvision torchaudio --index-url $TorchIndexUrl
if ($LASTEXITCODE -ne 0) { throw "PyTorch CUDA install failed." }

# Install ComfyUI requirements without overwriting CUDA PyTorch
$reqFiltered = Join-Path $env:TEMP "comfy_req_notorch.txt"
Get-Content (Join-Path $ComfyDir "requirements.txt") |
    Where-Object { $_ -notmatch '^\s*(torch|torchvision|torchaudio)\b' } |
    Set-Content -Path $reqFiltered -Encoding UTF8
& $VenvPy -m pip install -r $reqFiltered
if ($LASTEXITCODE -ne 0) { throw "ComfyUI requirements install failed." }

Write-Host "`n=== [3/6] Installing portable Blender 5.0.0 (Windows x64) ===" -ForegroundColor Cyan
$BlenderExe = Join-Path $BlenderDir "blender.exe"
if (-not (Test-Path $BlenderExe)) {
    $blenderZip = Join-Path $env:TEMP "blender-5.0.0-windows-x64.zip"
    $blenderUrl = "https://download.blender.org/release/Blender5.0/blender-5.0.0-windows-x64.zip"
    Write-Host "Downloading Blender 5.0.0..."
    if (Get-Command "aria2c" -ErrorAction SilentlyContinue) {
        aria2c --console-log-level=warn -c -x 16 -s 16 -k 1M -d $env:TEMP -o "blender-5.0.0-windows-x64.zip" $blenderUrl
    } else {
        curl.exe -L -C - -o $blenderZip $blenderUrl
    }
    if ($LASTEXITCODE -ne 0) { throw "Blender download failed." }

    $extractTmp = Join-Path $env:TEMP "blender_extract_tmp"
    if (Test-Path $extractTmp) { Remove-Item -Recurse -Force $extractTmp }
    Expand-Archive -Path $blenderZip -DestinationPath $extractTmp -Force
    $inner = Get-ChildItem $extractTmp -Directory | Select-Object -First 1
    if (Test-Path $BlenderDir) { Remove-Item -Recurse -Force $BlenderDir }
    Move-Item -Path $inner.FullName -Destination $BlenderDir
    Remove-Item -Recurse -Force $extractTmp -ErrorAction SilentlyContinue
    Remove-Item -Force $blenderZip -ErrorAction SilentlyContinue
}
& $BlenderExe --version | Select-Object -First 1

Write-Host "`n=== [4/6] Installing 7 pinned custom nodes ===" -ForegroundColor Cyan
$nodeRepos = @(
    @{ Folder = "Aero-Ex-ComfyUI-Hi3D";                 Repo = "https://github.com/Aero-Ex/Aero-Ex-ComfyUI-Hi3D.git";                         Sha = "227d18f4fb8938e73ef5f4675a3656aa8d337f76" },
    @{ Folder = "LODTailor-The-Mesh-Trimmer-ComfyuiNode"; Repo = "https://github.com/Mstafa-awad/LODTailor-The-Mesh-Trimmer-ComfyuiNode.git";   Sha = "3d25b7d4aa382fa5dac210eb5d8d0eadc4a4f183" },
    @{ Folder = "LODTailor-Bake-Forger";                  Repo = "https://github.com/Mstafa-awad/LODTailor-Bake-Forger.git";                    Sha = "f13589c22558e3ca49dfa87dce709233eb3cc86b" },
    @{ Folder = "WTiVo-FastMergeByDistance";              Repo = "https://github.com/Mstafa-awad/WTiVo-FastMergeByDistance.git";                Sha = "5392949165ceed1e74448b1949d6e0dc9b34dd92" },
    @{ Folder = "ComfyUI-Memory-Cleaner";                 Repo = "https://github.com/Mstafa-awad/ComfyUI-Memory-Cleaner.git";                   Sha = "3357282290278c96ffa0da180d43bc5eac5f2286" },
    @{ Folder = "comfyui_ultratex_modular";               Repo = "https://github.com/Mstafa-awad/UltraTex-ComfyUI-nodes.git";                   Sha = "4dea3ff0c61e0ec0aa82808ffe2299f14089db92" },
    @{ Folder = "ComfyUI-GGUF";                           Repo = "https://github.com/city96/ComfyUI-GGUF.git";                                  Sha = "4dfc025e4be06ba9c210bd1189546f7af67f445d" }
)
foreach ($n in $nodeRepos) {
    $dst = Join-Path $NodesDir $n.Folder
    if (-not (Test-Path $dst)) {
        git clone --quiet $n.Repo $dst
        if ($LASTEXITCODE -ne 0) { throw "Clone failed: $($n.Folder)" }
    }
    git -C $dst fetch --quiet origin
    git -C $dst checkout --quiet --force $n.Sha
    if ($LASTEXITCODE -ne 0) { throw "Checkout failed: $($n.Folder)" }
    Write-Host ("  OK {0} @ {1}" -f $n.Folder, $n.Sha.Substring(0, 7))
}

$utxReq = Join-Path $NodesDir "comfyui_ultratex_modular\requirements.txt"
if (Test-Path $utxReq) {
    & $VenvPy -m pip install -r $utxReq
    if ($LASTEXITCODE -ne 0) { throw "UltraTex requirements install failed." }
}
& $VenvPy -m pip install "gguf>=0.13" modelscope
if ($LASTEXITCODE -ne 0) { throw "gguf/modelscope install failed." }
# Note: Unlike Linux/Colab, Windows uses native OpenGL — do NOT patch moderngl to backend='egl'.

$modelLabel = if ($Profile -eq "chibi") { "14 chibi" } else { "16 required" }
Write-Host "`n=== [5/6] Downloading $modelLabel models (no HF_TOKEN needed) ===" -ForegroundColor Cyan
if ($SkipModels) {
    Write-Host "  Skipped (-SkipModels specified)."
} else {
    $hfModels = @(
        # Hi3D FP16 sculpting
        @("checkpoints",         "hi3d_v1.safetensors",                   "https://huggingface.co/Aero-Ex/ComfyUI-Hi3D/resolve/10e577aabc5c3c748f56b1fcc91178f581039312/checkpoints/hi3d_v1.safetensors"),
        @("clip_vision",         "dinov2-large.safetensors",              "https://huggingface.co/Aero-Ex/ComfyUI-Hi3D/resolve/10e577aabc5c3c748f56b1fcc91178f581039312/clip_vision/dinov2-large.safetensors"),
        @("clip_vision",         "clip-vit-large-patch14.safetensors",    "https://huggingface.co/Aero-Ex/ComfyUI-Hi3D/resolve/10e577aabc5c3c748f56b1fcc91178f581039312/clip_vision/clip-vit-large-patch14.safetensors"),
        @("background_removal",  "birefnet.safetensors",                  "https://huggingface.co/Comfy-Org/BiRefNet/resolve/884af709e9b795d89dafbf97f29c8d6a2386f5c6/background_removal/birefnet.safetensors"),
        # TRELLIS.2 / Pixal3D / MoGe
        @("diffusion_models",    "trellis_2_int8_convrot.safetensors",    "https://huggingface.co/Comfy-Org/TRELLIS.2/resolve/430a9d09b2416687018c8fe8edced2ad4858a439/diffusion_models/trellis_2_int8_convrot.safetensors"),
        @("vae",                 "trellis_2_shape_vae_bf16.safetensors",  "https://huggingface.co/Comfy-Org/TRELLIS.2/resolve/430a9d09b2416687018c8fe8edced2ad4858a439/vae/trellis_2_shape_vae_bf16.safetensors"),
        @("clip_vision",         "dino_v3_L_naf_fp32.safetensors",        "https://huggingface.co/Comfy-Org/Pixal3D/resolve/f37641be376725d324c56626007cc477f1249a69/clip_vision/dino_v3_L_naf_fp32.safetensors"),
        # UltraTex / FLUX.2 Klein 9B (Q8_0 default + Q4_0 fallback)
        @("diffusion_models",    "flux-2-klein-base-9b-Q8_0.gguf",        "https://huggingface.co/unsloth/FLUX.2-klein-base-9B-GGUF/resolve/main/flux-2-klein-base-9b-Q8_0.gguf"),
        @("diffusion_models",    "flux-2-klein-base-9b-Q4_0.gguf",        "https://huggingface.co/unsloth/FLUX.2-klein-base-9B-GGUF/resolve/main/flux-2-klein-base-9b-Q4_0.gguf"),
        @("text_encoders",       "Qwen3-8B-Q4_K_M.gguf",                  "https://huggingface.co/unsloth/Qwen3-8B-GGUF/resolve/main/Qwen3-8B-Q4_K_M.gguf"),
        @("vae",                 "flux2-vae.safetensors",                 "https://huggingface.co/Comfy-Org/flux2-dev/resolve/main/split_files/vae/flux2-vae.safetensors")
    )
    if ($Profile -eq "all") {
        $hfModels += @(
            @("diffusion_models",    "pixal3d_int8_convrot.safetensors",    "https://huggingface.co/Comfy-Org/Pixal3D/resolve/f37641be376725d324c56626007cc477f1249a69/diffusion_models/pixal3d_int8_convrot.safetensors"),
            @("geometry_estimation", "moge_2_vitl_normal_fp16.safetensors", "https://huggingface.co/Comfy-Org/MoGe/resolve/1484985258ba7ef45c314144fcf0e90924ffbf44/geometry_estimation/moge_2_vitl_normal_fp16.safetensors")
        )
    }
    $hasAria2 = [bool](Get-Command "aria2c" -ErrorAction SilentlyContinue)
    foreach ($m in $hfModels) {
        $dir = Join-Path $ModelsDir $m[0]
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        $out = Join-Path $dir $m[1]
        if ((Test-Path $out) -and -not (Test-Path "$out.aria2")) {
            Write-Host "  [Skip exists] $($m[1])"
            continue
        }
        Write-Host "  [Downloading] $($m[1]) ..."
        if ($hasAria2) {
            aria2c --console-log-level=warn -c -x 16 -s 16 -k 1M -d $dir -o $m[1] $m[2]
        } else {
            curl.exe -L -C - -o $out $m[2]
        }
        if ($LASTEXITCODE -ne 0) { throw "Download failed: $($m[1])" }
    }

    # UltraTex LoRAs & decoder from ModelScope
    $msPy = @"
import os, shutil
from modelscope.hub.file_download import model_file_download
models_dir = r"$ModelsDir"
cache_dir = os.path.join(models_dir, ".modelscope_cache")
items = [
    ("loras",    "ultratex_flux2.safetensors",    "flux2/lora/dit_lora.safetensors"),
    ("loras",    "ultratex_flux2_mr.safetensors", "flux2_mr/lora/dit_lora.safetensors"),
    ("ultratex", "ultratex_flux2_decoder.pt",     "flux2/decoder.pt"),
]
for subdir, fname, ms_path in items:
    tdir = os.path.join(models_dir, subdir)
    os.makedirs(tdir, exist_ok=True)
    tpath = os.path.join(tdir, fname)
    if os.path.isfile(tpath):
        print(f"  [Skip exists] {fname}")
        continue
    print(f"  [ModelScope] {fname} ...")
    dl = None
    for domain in (None, "https://www.modelscope.ai"):
        try:
            if domain:
                os.environ["MODELSCOPE_DOMAIN"] = domain
            dl = model_file_download(model_id="Yibo-Zhang/UltraTex", file_path=ms_path, cache_dir=cache_dir)
            break
        except Exception as e:
            print(f"    Retry next mirror ({e})")
    if not dl:
        raise RuntimeError(f"ModelScope download failed: {fname}")
    shutil.copyfile(dl, tpath)
"@
    & $VenvPy -c $msPy
    if ($LASTEXITCODE -ne 0) { throw "ModelScope downloads failed." }
}

Write-Host "`n=== [6/6] Copying workflows into ComfyUI sidebar ===" -ForegroundColor Cyan
$wfDst = Join-Path $ComfyDir "user\default\workflows\ImageTo3D"
if (Test-Path (Join-Path $RepoRoot "workflows")) {
    New-Item -ItemType Directory -Force -Path $wfDst | Out-Null
    Copy-Item -Recurse -Force (Join-Path $RepoRoot "workflows\*") $wfDst
    Write-Host "  OK workflows copied to $wfDst"
}

Write-Host "`n================================================================" -ForegroundColor Green
Write-Host "  Setup complete! Double-click scripts\run_windows.bat to start." -ForegroundColor Green
Write-Host "  IMPORTANT: In Step03_Tex.json / Step02_Tex_PixarQ.json (node 324), change Blender path to:" -ForegroundColor Yellow
Write-Host "    $BlenderExe" -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Green
