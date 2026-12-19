"""Offline checks. Run with python -m unittest discover -s tests -v."""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import setup_assets as assets
import setup_windows as windows
from sync_notebooks import sync


class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "测试 path"
        self.root.mkdir()

    def test_blender_preserves_existing_directory(self):
        existing = self.root / "blender"
        existing.mkdir()
        marker = existing / "keep.txt"
        marker.write_bytes(b"mine")
        with self.assertRaisesRegex(RuntimeError, "Preserving"):
            windows.install_blender(self.root)
        self.assertEqual(marker.read_bytes(), b"mine")

    def test_bad_download_and_cache_repair(self):
        path = self.root / "test.gguf"
        part = path.with_suffix(".gguf.part")
        path.write_bytes(b"original")
        checksum = hashlib.sha256(b"correct").hexdigest()
        with patch.object(subprocess, "run", side_effect=lambda *a, **k: part.write_bytes(b"bad")):
            with self.assertRaisesRegex(RuntimeError, "SHA-256"):
                assets.download(path, checksum, "unused")
        self.assertFalse(part.exists())
        self.assertEqual(path.read_bytes(), b"original")
        with patch.object(subprocess, "run", side_effect=lambda *a, **k: part.write_bytes(b"correct")) as run:
            assets.download(path, checksum, "unused")
            assets.download(path, checksum, "unused")
            run.assert_called_once()
        self.assertEqual(path.read_bytes(), b"correct")
        self.assertEqual(next(self.root.glob("*.bak")).read_bytes(), b"original")

    def test_profiles(self):
        self.assertEqual(len(assets.NODES), 7)
        self.assertEqual(len({row[0] for row in assets.MODELS}), 16)
        for _, sha, url, _ in assets.MODELS:
            self.assertRegex(sha, "^[0-9a-f]{64}$")
            self.assertRegex(url, r"/resolve/[0-9a-f]{40}/")
        for profile, q4, count in [("all", True, 16), ("chibi", True, 14), ("chibi", False, 13)]:
            with patch.object(assets, "download") as download:
                assets.install_models(self.root, profile, q4)
                paths = [c.args[0].name for c in download.call_args_list]
                self.assertEqual(len(paths), count)
                self.assertEqual(any("Q4_0" in p for p in paths), q4)
                self.assertEqual(any("moge_" in p for p in paths), profile == "all")

    def test_custom_directory_launch(self):
        comfy = self.root / "ComfyUI"
        python = comfy / ".venv/Scripts/python.exe"
        python.parent.mkdir(parents=True)
        python.touch()
        (comfy / "main.py").touch()
        config = self.root / "location"
        config.write_text(str(self.root), encoding="utf-8")
        with patch.object(windows, "LOCATION", config), patch.object(subprocess, "call") as call:
            windows.launch(None)
            call.assert_called_once_with([str(python), "main.py", "--auto-launch"], cwd=comfy)

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_powershell_arguments(self):
        # Use a recorder in place of the installer, without installing any packages.
        script = self.root / "setup_windows.ps1"
        shutil.copyfile(ROOT / "scripts" / script.name, script)
        script.with_suffix(".py").write_text(
            "import json, sys\nprint(json.dumps(sys.argv[1:]))\n", encoding="utf-8")
        for shell in ("powershell.exe", "pwsh.exe"):
            if shutil.which(shell):
                with self.subTest(shell=shell):
                    result = subprocess.check_output([
                        shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
                        "-InstallRoot", str(self.root), "-Profile", "chibi", "-SkipModels"])
                    self.assertEqual(json.loads(result), ["--root", str(self.root), "--profile",
                        "chibi", "--torch-index", "https://download.pytorch.org/whl/cu128", "--skip-models"])


class WorkflowTests(unittest.TestCase):
    def test_standalone_notebooks(self):
        paths = list(ROOT.glob("ImageTo3D_*_Colab_L4.ipynb"))
        self.assertEqual(len(paths), 2)
        for path in paths:
            nb = json.loads(path.read_text(encoding="utf-8"))
            original = copy.deepcopy(nb)
            sync(nb)
            self.assertEqual(nb, original, "Run python scripts/sync_notebooks.py")
            for cell in nb["cells"]:
                if cell["cell_type"] == "code":
                    code = "".join(cell["source"])
                    compile(code, path.name, "exec")
            with patch.object(assets, "install_models") as install:
                exec("".join(nb["cells"][3]["source"]), dict(Path=Path, COMFY_DIR=".", install_models=install))
                if "Chibi" in path.name:
                    install.assert_called_once_with(Path("models"), "chibi", q4=False)
                else:
                    install.assert_called_once_with(Path("models"), "all")

    def test_workflow_downloads_match_installer(self):
        urls = {Path(name).name: url for name, _, url, _ in assets.MODELS}
        checked = 0
        for path in (ROOT / "workflows").rglob("*.json"):
            for node in json.loads(path.read_text(encoding="utf-8"))["nodes"]:
                for model in node.get("properties", {}).get("models", []):
                    self.assertEqual(model["url"], urls[model["name"]])
                    checked += 1
        self.assertGreater(checked, 0)

    def test_workflow_pairs(self):
        paths = list((ROOT / "workflows").glob("**/zh/*.json"))
        self.assertEqual(len(paths), 6)
        for path in paths:
            other = path.parent.parent / "en" / path.name
            docs = [json.loads(p.read_text(encoding="utf-8")) for p in (path, other)]
            self.assertEqual(docs[0]["links"], docs[1]["links"])
            settings = []
            for doc in docs:
                nodes = {n["id"]: n for n in doc["nodes"]}
                for link, source, out, target, slot, _ in doc["links"]:
                    self.assertIn(link, nodes[source]["outputs"][out]["links"])
                    self.assertEqual(link, nodes[target]["inputs"][slot]["link"])
                settings.append({i: (n["type"], n.get("widgets_values")) for i, n in nodes.items()
                                 if n["type"] not in ("Note", "MarkdownNote")})
                if "Tex" in path.name:
                    bake = nodes[341]["widgets_values"]
                    self.assertIs(bake[4], True)    # normal
                    self.assertIs(bake[14], False)  # AO
            self.assertEqual(*settings)
