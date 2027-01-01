from __future__ import annotations

import contextlib
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import package  # noqa: E402 - load release tooling


class PackageTests(unittest.TestCase):
    def test_npm_tarball_has_the_plugin_runtime_and_working_document_links(self):
        npm = shutil.which("npm.cmd" if sys.platform == "win32" else "npm")
        if not npm:
            self.skipTest("tarball check requires npm")
        with contextlib.redirect_stdout(io.StringIO()):
            version, files, _ = package.validate(None)
        with tempfile.TemporaryDirectory() as temporary:
            subprocess.run(
                [
                    npm,
                    "pack",
                    "--offline",
                    "--ignore-scripts",
                    "--silent",
                    "--pack-destination",
                    temporary,
                ],
                cwd=ROOT,
                check=True,
                stdout=subprocess.PIPE,
                timeout=60,
            )
            with tarfile.open(Path(temporary) / f"hooman-{version}.tgz") as archive:
                packed = {}
                for member in archive:
                    if member.isfile():
                        stream = archive.extractfile(member)
                        self.assertIsNotNone(stream)
                        packed[member.name.removeprefix("package/")] = stream.read()
        # The ZIP substitutes the installation guide for the repository README.
        files["README.md"] = (ROOT / "README.md").read_bytes()
        for name, expected in files.items():
            self.assertEqual(packed[name], expected, name)
        self.assertFalse(any(name.startswith("chatgpt/") for name in packed))
        package.validate_links(packed)

    def test_a_skill_has_one_name_and_one_usable_catalogue_description(self):
        for header in (
            "name: hooman\nname: hooman\ndescription: Route requests.",
            "name:hooman\ndescription: Route requests.",
            "name: hooman\ndescription:Route requests.",
            "name: hooman\ndescription:   ",
            "name: hooman\ndescription: # comment only",
            "name: hooman\ndescription: >-\n  Not a catalogue entry.",
            "name: hooman\ndescription: |\n  Hidden from the provider.",
            "name: hooman\ndescription: One\ndescription: Two",
            "name: hooman\ndescription: " + "x" * 1025,
        ):
            files = {
                "hooman/LICENSE": b"MIT",
                "hooman/SKILL.md": f"---\n{header}\n---\nInstructions".encode(),
            }
            with self.subTest(header=header[:50]), self.assertRaises(ValueError):
                package.validate_skill("hooman", files, b"MIT")

    def test_tag_mismatch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "must match"):
            package.validate("v9.9.9")

    def test_thinking_archive_matches_a_scoped_install_from_the_plugin(self):
        with contextlib.redirect_stdout(io.StringIO()):
            validated = package.validate(None)
        version, *_ = validated
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package.build(root, *validated)
            plugin = root / "plugin"
            with zipfile.ZipFile(root / f"hooman-{version}-plugin.zip") as archive:
                archive.extractall(plugin)
            install = subprocess.run(
                [
                    "node",
                    str(plugin / "cli/hooman.mjs"),
                    "install",
                    "--host",
                    "codex",
                    "--skill",
                    "hooman-thinking",
                ],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(install.returncode, 0, install.stderr)
            installed = root / ".agents/skills"
            self.assertEqual(
                {path.name for path in installed.iterdir()},
                {"hooman", "hooman-thinking"},
            )
            with zipfile.ZipFile(root / f"hooman-thinking-{version}.zip") as archive:
                self.assertEqual(
                    set(archive.namelist()),
                    {"hooman-thinking/SKILL.md", "hooman-thinking/LICENSE"},
                )
                for name in archive.namelist():
                    source = (ROOT / "skills" / name).read_bytes()
                    self.assertEqual(archive.read(name), source)
                    self.assertEqual((installed / name).read_bytes(), source)

    def test_archives_are_reproducible_and_helpers_work_after_extraction(self):
        with contextlib.redirect_stdout(io.StringIO()):
            validated = package.validate(None)
        version, files, chatgpt = validated
        self.assertFalse(
            any("__pycache__" in name or name.endswith(".pyc") for name in files)
        )
        with tempfile.TemporaryDirectory() as temporary:
            first, second = Path(temporary) / "first", Path(temporary) / "second"
            package.build(first, *validated)
            package.build(second, *validated)
            for path in first.iterdir():
                self.assertEqual(path.read_bytes(), (second / path.name).read_bytes())
            design = first / f"design-explore-{version}.zip"
            expected = {
                "design-explore/SKILL.md",
                "design-explore/LICENSE",
                "design-explore/agents/openai.yaml",
            }
            self.assertEqual(set(chatgpt), expected)
            self.assertFalse(any("design-explore/" in name for name in files))
            with zipfile.ZipFile(design) as archive:
                self.assertEqual(set(archive.namelist()), expected)
                for name in expected:
                    source = ROOT / "chatgpt" / name
                    self.assertEqual(archive.read(name), source.read_bytes())
                metadata = archive.read("design-explore/agents/openai.yaml")
                self.assertIn(b"$design-explore", metadata)
            self.assertEqual(
                set((first / "SHA256SUMS").read_text(encoding="ascii").splitlines()),
                {
                    f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
                    for p in first.glob("*.zip")
                },
            )
            for name, prefix in (
                (f"human-writing-{version}.zip", "human-writing"),
                (f"hooman-{version}-plugin.zip", "skills/human-writing"),
            ):
                with self.subTest(archive=name):
                    extracted = Path(temporary) / name.removesuffix(".zip")
                    with zipfile.ZipFile(first / name) as archive:
                        inventory = set(archive.namelist())
                        if prefix == "human-writing":
                            self.assertEqual(
                                inventory, set(package.standalone_files(files, prefix))
                            )
                            self.assertTrue(
                                all(n.startswith("human-writing/") for n in inventory)
                            )
                        else:
                            self.assertEqual(inventory, set(files))
                            roles = {
                                item.split("/")[1]
                                for item in inventory
                                if item.startswith("skills/")
                                and item.endswith("/SKILL.md")
                            }
                            self.assertEqual(roles, package.SKILLS)
                        archive.extractall(extracted)
                    if prefix.startswith("skills/"):
                        self.check_mcp_launcher(extracted)
                    skill = extracted / prefix
                    check = subprocess.run(
                        [
                            sys.executable,
                            str(skill / "scripts/check.py"),
                            "--text",
                            "Invoices can be exported.",
                            "--json",
                        ],
                        cwd=temporary,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        check=False,
                    )
                    self.assertEqual(check.returncode, 0, check.stderr)
                    self.assertTrue(json.loads(check.stdout)["passed"])
                    compared = subprocess.run(
                        [
                            sys.executable,
                            str(skill / "scripts/compare.py"),
                            str(skill / "README.md"),
                            str(skill / "README.md"),
                            "--json",
                        ],
                        cwd=temporary,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        check=False,
                    )
                    self.assertEqual(compared.returncode, 0, compared.stderr)
                    self.assertTrue(json.loads(compared.stdout)["passed"])
                    prompt = subprocess.run(
                        [
                            sys.executable,
                            str(skill / "scripts/cleanse.py"),
                            str(skill / "README.md"),
                            "--writer",
                            "openai",
                            "--prompt-only",
                        ],
                        cwd=temporary,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        check=False,
                    )
                    self.assertEqual(prompt.returncode, 0, prompt.stderr)
                    self.assertIn('"draft":', prompt.stdout)
                    self.assertEqual(prompt.stderr, "")

    def check_mcp_launcher(self, extracted):
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "hooman-test", "version": "1"},
            },
        }
        listing = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
        notification = {"jsonrpc": "2.0", "method": "notifications/initialized"}
        meta = {
            "io.modelcontextprotocol/protocolVersion": "2026-07-28",
            "io.modelcontextprotocol/clientCapabilities": {},
        }
        discovery = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "server/discover",
            "params": {"_meta": meta},
        }
        call = {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "_meta": meta,
                "name": "check_contrast",
                "arguments": {"foreground": "#000", "background": "#fff"},
            },
        }
        requests = (request, notification, listing, discovery, call)
        messages = "".join(json.dumps(item) + "\n" for item in requests)
        manifest = json.loads(
            (extracted / ".claude-plugin/plugin.json").read_text("utf-8")
        )
        server = manifest["mcpServers"]["hooman-contrast"]
        args = [
            arg.replace("${CLAUDE_PLUGIN_ROOT}", str(extracted))
            for arg in server["args"]
        ]
        result = subprocess.run(
            [server["command"], *args],
            input=messages,
            capture_output=True,
            cwd=extracted.parent,
            text=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        responses = {m["id"]: m for m in map(json.loads, result.stdout.splitlines())}
        self.assertIn("tools", responses[1]["result"]["capabilities"])
        self.assertTrue(responses[2]["result"]["tools"])
        self.assertIn("2026-07-28", responses[3]["result"]["supportedVersions"])
        self.assertEqual(responses[4]["result"]["structuredContent"]["ratio"], 21)

    def test_original_checkout_cli_paths_resolve_resources_from_another_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            for command, args in (
                ("check", ["--text", "Imports run daily.", "--json"]),
                (
                    "compare",
                    [str(ROOT / "README.md"), str(ROOT / "README.md"), "--json"],
                ),
                (
                    "cleanse",
                    [str(ROOT / "README.md"), "--writer", "openai", "--prompt-only"],
                ),
            ):
                with self.subTest(command=command):
                    result = subprocess.run(
                        [
                            sys.executable,
                            str(ROOT / "human-writing/scripts" / f"{command}.py"),
                            *args,
                        ],
                        cwd=temporary,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    if command == "cleanse":
                        self.assertIn('"draft":', result.stdout)
                    else:
                        self.assertTrue(json.loads(result.stdout)["passed"])


if __name__ == "__main__":
    unittest.main()
