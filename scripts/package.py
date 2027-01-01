#!/usr/bin/env python3
"""Validate and package the Hooman plugin and standalone skills."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import posixpath
import re
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
SKILLS = {
    "hooman",
    "hooman-accessibility",
    "hooman-comments",
    "hooman-mobile",
    "hooman-thinking",
    "hooman-ui",
    "hooman-visual",
    "human-writing",
}
STANDALONE_SKILLS = ("human-writing", "hooman-thinking")
RUNTIME_DIRECTORIES = (
    "skills",
    "cli",
    "rules",
    ".agents/plugins",
    ".claude-plugin",
    ".codex-plugin",
    ".cline-plugin",
    ".cursor-plugin",
    ".kimi-plugin",
    ".omp-plugin",
    ".qoder-plugin",
)
RUNTIME_SUFFIXES = {
    ".js",
    ".json",
    ".md",
    ".mdc",
    ".mjs",
    ".py",
    ".txt",
    ".yaml",
    ".yml",
}
IDENTITY_FIELDS = (
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_json(relative: str) -> dict:
    value = json.loads((ROOT / relative).read_text(encoding="utf-8"))
    require(isinstance(value, dict), f"Expected an object: {relative}")
    return value


def source_files() -> dict[str, bytes]:
    files = {}
    for name in (
        "LICENSE",
        "THIRD_PARTY_NOTICES.md",
        "VERSION",
        "package.json",
        "plugin.json",
    ):
        path = ROOT / name
        require(
            path.is_file() and not path.is_symlink(), f"Missing release file: {name}"
        )
        files[name] = path.read_bytes()
    guide = ROOT / "docs" / "installation.md"
    require(guide.is_file() and not guide.is_symlink(), "Missing installation guide")
    files["README.md"] = guide.read_bytes()
    for directory in RUNTIME_DIRECTORIES:
        folder = ROOT / directory
        require(
            folder.is_dir() and not folder.is_symlink(),
            f"Missing runtime directory: {directory}",
        )
        for path in sorted(folder.rglob("*")):
            if "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            name = path.relative_to(ROOT).as_posix()
            require(
                not path.is_symlink(),
                f"Release source must not contain symlinks: {name}",
            )
            if not path.is_file():
                continue
            require(
                not any(part.startswith(".") for part in path.relative_to(folder).parts)
                and (
                    path.suffix in RUNTIME_SUFFIXES or path.name.startswith("LICENSE")
                ),
                f"Unexpected runtime resource: {name}",
            )
            data = path.read_bytes()
            if path.suffix == ".py":
                ast.parse(data.decode("utf-8"), filename=name, feature_version=(3, 12))
            files[name] = data
    return files


def validate_links(files: dict[str, bytes]) -> None:
    for name, content in files.items():
        if not name.endswith(".md"):
            continue
        for target in re.findall(r"\]\(([^\s)]+)\)", content.decode("utf-8")):
            if "://" in target or target.startswith(("#", "mailto:")):
                continue
            dest = posixpath.normpath(
                posixpath.join(posixpath.dirname(name), target.partition("#")[0])
            )
            require(dest in files, f"Broken archive link in {name}: {target}")


def standalone_files(files: dict[str, bytes], skill: str) -> dict[str, bytes]:
    return {
        name.removeprefix("skills/"): content
        for name, content in files.items()
        if name.startswith(f"skills/{skill}/")
    }


def catalogue_field(header: str, key: str, path: str) -> str:
    # The routing evaluator and DeepSeek provider read single-line fields.
    fields = re.findall(rf"^{key}:(.*)$", header, re.MULTILINE)
    require(
        len(fields) == 1 and fields[0].startswith(" "),
        f"Expected one '{key}: value' line in {path}",
    )
    value = fields[0].strip()
    require(
        bool(value.strip("\"'").strip()) and not value.startswith(("|", ">", "#")),
        f"Expected a single-line {key} in {path}",
    )
    return value


def validate_skill(directory: str, files: dict[str, bytes], licence: bytes) -> None:
    skill = directory.split("/")[-1]
    path = f"{directory}/SKILL.md"
    require(path in files, f"Missing {path}")
    require(
        files.get(f"{directory}/LICENSE") == licence,
        f"Missing or inconsistent Hooman licence in {skill}",
    )
    parts = re.split(
        r"^---\n", files[path].decode("utf-8"), maxsplit=2, flags=re.MULTILINE
    )
    require(len(parts) == 3 and parts[0] == "", f"Unclosed frontmatter in {path}")
    require(
        catalogue_field(parts[1], "name", path) == skill,
        f"Skill name must match its directory: {path}",
    )
    require(
        len(catalogue_field(parts[1], "description", path)) <= 1024,
        f"Description exceeds 1,024 characters in {path}",
    )
    require(bool(parts[2].strip()), f"Missing instructions: {path}")
    if skill == "human-writing":
        require(len(parts[2].split()) <= 1500, "Writing skill exceeds 1,500 words")


def chatgpt_files(licence: bytes) -> dict[str, bytes]:
    root = ROOT / "chatgpt"
    skill = root / "design-explore"
    for folder in (root, skill, skill / "agents"):
        require(
            folder.is_dir() and not folder.is_symlink(), f"Invalid directory: {folder}"
        )
    files = {}
    for name in ("SKILL.md", "LICENSE", "agents/openai.yaml"):
        path = skill / name
        require(path.is_file() and not path.is_symlink(), f"Invalid skill file: {path}")
        files[path.relative_to(root).as_posix()] = path.read_bytes()
    validate_skill(skill.name, files, licence)
    validate_links(files)
    return files


def validate(tag: str | None) -> tuple[str, dict[str, bytes], dict[str, bytes]]:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    require(
        re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", version)
        is not None,
        "VERSION must contain a stable semantic version, such as 0.1.0",
    )
    require(tag is None or tag == f"v{version}", f"Tag {tag!r} must match v{version}")
    codex = read_json(".codex-plugin/plugin.json")
    claude = read_json(".claude-plugin/plugin.json")
    cursor = read_json(".cursor-plugin/plugin.json")
    kimi = read_json(".kimi-plugin/plugin.json")
    qoder = read_json(".qoder-plugin/plugin.json")
    for manifest in (codex, claude, cursor, kimi, qoder):
        require(manifest.get("name") == "hooman", "Plugin name must be hooman")
        require(
            manifest.get("version") == version, "Plugin versions must match VERSION"
        )
        require(
            manifest.get("skills") == "./skills/",
            "Source manifests must discover skills/",
        )
    for key in IDENTITY_FIELDS:
        require(codex.get(key) == claude.get(key), f"Manifest metadata differs: {key}")
        require(bool(codex.get(key)), f"Missing manifest metadata: {key}")
    portable = read_json("plugin.json")
    require(portable.get("$schema") == SCHEMA, "Unexpected portable plugin schema")
    require(
        set(portable) == {"$schema", "extensions", *IDENTITY_FIELDS},
        "Keep host-specific plugin fields under extensions",
    )
    require(
        all(portable.get(key) == codex[key] for key in IDENTITY_FIELDS),
        "Portable metadata differs",
    )
    require(
        portable.get("extensions", {}).get("com.openai", {}).get("interface")
        == codex["interface"],
        "Portable plugin interface differs from Codex",
    )
    require(
        claude.get("mcpServers")
        == {
            "hooman-contrast": {
                "command": "node",
                "args": ["${CLAUDE_PLUGIN_ROOT}/cli/contrast.mjs"],
            }
        },
        "Claude must start the packaged contrast helper",
    )
    require(
        read_json("package.json").get("version") == version,
        "Installer version must match VERSION",
    )
    codex_market = read_json(".agents/plugins/marketplace.json")
    claude_market = read_json(".claude-plugin/marketplace.json")
    other_markets = [
        read_json(f".{host}-plugin/marketplace.json") for host in ("cursor", "omp")
    ]
    for market in (codex_market, claude_market, *other_markets):
        require(market.get("name") == "hooman", "Marketplace name must be hooman")
        require(
            len(market.get("plugins", [])) == 1,
            "Expected exactly one marketplace plugin",
        )
        require(
            market["plugins"][0].get("name") == "hooman",
            "Marketplace plugin must be hooman",
        )
    codex_entry = codex_market["plugins"][0]
    require(
        codex_entry.get("source") == {"source": "local", "path": "./"},
        "Codex marketplace must point to the repository root",
    )
    require(
        codex_entry.get("policy")
        == {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
        "Unexpected Codex marketplace policy",
    )
    for market in (claude_market, *other_markets):
        entry = market["plugins"][0]
        require(entry.get("source") == "./", "Marketplace must use the repository root")
        require(
            entry.get("version") == version, "Marketplace version must match VERSION"
        )

    files = source_files()
    require(
        kimi.get("systemPromptPath") == "./.kimi-plugin/hooman.md"
        and bool(files.get(".kimi-plugin/hooman.md", b"").strip()),
        "Missing Kimi routing instructions",
    )
    require(
        cursor.get("rules") == "./rules/"
        and bool(files.get("rules/hooman.mdc", b"").strip()),
        "Missing Cursor routing rule",
    )
    shipped_skills = {
        name.split("/")[1] for name in files if name.startswith("skills/")
    }
    require(
        shipped_skills == SKILLS,
        f"Unexpected skill inventory: {sorted(shipped_skills)}",
    )
    for skill in sorted(SKILLS):
        validate_skill(f"skills/{skill}", files, files["LICENSE"])
        # A scoped installation may contain only the router and one specialist.
        validate_links(standalone_files(files, skill))
    for entry in (
        "cli/contrast.mjs",
        "skills/hooman-accessibility/scripts/contrast.py",
    ):
        require(bool(files.get(entry)), f"Missing contrast helper: {entry}")
    for name in (
        "SKILL.md",
        "README.md",
        "references/patterns.md",
        "references/forms.md",
        "references/exemplars.md",
        "references/fidelity.md",
        "references/checker.md",
        "references/second-pass.md",
        "scripts/check.py",
        "scripts/compare.py",
        "scripts/cleanse.py",
        "prompts/cleanse.txt",
    ):
        require(
            bool(files.get(f"skills/human-writing/{name}")),
            f"Missing or empty skill resource: {name}",
        )
    validate_links(files)
    chatgpt = chatgpt_files(files["LICENSE"])
    print(
        f"Validated version {version}, {len(SKILLS)} plugin skills and the ChatGPT skill."
    )
    return version, files, chatgpt


def write_zip(path: Path, files: dict[str, bytes]) -> None:
    # Stored entries avoid compressor-version differences; this small package needs no compression.
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, contents in sorted(files.items()):
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (
                0o100755 if contents.startswith(b"#!/usr/bin/env node") else 0o100644
            ) << 16
            archive.writestr(entry, contents)
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, f"Corrupt archive: {path.name}")
        require(
            set(archive.namelist()) == set(files),
            f"Archive inventory differs: {path.name}",
        )
        for name, contents in files.items():
            require(
                archive.read(name) == contents, f"Archive changed source bytes: {name}"
            )


def build(
    output: Path, version: str, files: dict[str, bytes], chatgpt: dict[str, bytes]
) -> None:
    output.mkdir(parents=True, exist_ok=True)
    archives = {
        output / f"{skill}-{version}.zip": standalone_files(files, skill)
        for skill in STANDALONE_SKILLS
    }
    archives[output / f"hooman-{version}-plugin.zip"] = files
    archives[output / f"design-explore-{version}.zip"] = chatgpt
    for path, contents in archives.items():
        write_zip(path, contents)
    checksums = "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
        for path in archives
    )
    (output / "SHA256SUMS").write_text(checksums, encoding="ascii", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Validate and compare two temporary builds"
    )
    parser.add_argument("--tag", help="Require an exact release tag matching VERSION")
    args = parser.parse_args()
    validated = validate(args.tag)
    if args.check:
        with tempfile.TemporaryDirectory(prefix="hooman-check-") as temporary:
            first, second = (Path(temporary) / name for name in ("first", "second"))
            build(first, *validated)
            build(second, *validated)
            for path in first.iterdir():
                require(
                    path.read_bytes() == (second / path.name).read_bytes(),
                    f"Build is not reproducible: {path.name}",
                )
        print(
            "All archives preserve source bytes and passed integrity and reproducibility checks."
        )
    else:
        build(ROOT / "dist", *validated)
        print("Built the plugin and standalone ZIPs and dist/SHA256SUMS.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as error:
        print(f"Package validation failed: {error}", file=sys.stderr)
        sys.exit(1)
