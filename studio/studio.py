"""Small, opt-in bootstrap for a creative workspace. Run 'python studio.py --help'."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import venv

ROOT = Path(__file__).resolve().parent
STATE = ROOT / ".local"
RECIPES = ROOT / "recipes"
ITEMS = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
INDEX = {row["id"]: row for row in ITEMS}
NODE = ("web", "canvas", "hyper", "remotion", "meshy")
PYTHON = ("video", "blender-mcp", "demucs", "manim", "manimgl", "rea", "rembg", "comfy")
PROFILES = NODE + PYTHON


def run(*args, cwd=ROOT, capture=False):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", PYTHONDONTWRITEBYTECODE="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
               HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", DO_NOT_TRACK="1",
               HYPERFRAMES_NO_TELEMETRY="1", BLENDER_MCP_SAFE_MODE="1",
               DISABLE_TELEMETRY="true", OMP_NUM_THREADS="2")
    result = subprocess.run(args, env=env, cwd=cwd, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def validate():
    expected = {str(i) for i in range(1, 60)} | {"classic", "sfx", "design", "tyrano"}
    if len(INDEX) != len(ITEMS) or set(INDEX) != expected:
        raise ValueError("Missing or duplicate catalog ID")
    for key, item in INDEX.items():
        if not (re.fullmatch(r"[a-z0-9]+", key)
                and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", item["repo"])
                and not set(item["repo"].split("/")) & {".", ".."}
                and re.fullmatch("[0-9a-f]{40}", item["commit"])
                and item["profile"] in (*PROFILES, None)):
            raise ValueError(f"Invalid catalog entry {key}")
    for name in set(NODE) - {"meshy"}:
        load = lambda f: json.loads((RECIPES / name / f).read_text(encoding="utf-8"))
        deps = load("package.json")["dependencies"]
        lock = load("package-lock.json")["packages"]
        if deps != lock[""]["dependencies"]:
            raise ValueError(f"{name} lock mismatch")
        for mod in lock.values():
            url = mod.get("resolved")
            if url and url != "file:../../refs/36" and not (
                    url.startswith("https://registry.npmjs.org/") and mod.get("integrity")):
                raise ValueError(f"Review package origin in {name}")
    for name in PYTHON:
        for dep in (RECIPES / (name + ".txt")).read_text().splitlines():
            if not re.fullmatch(r"[A-Za-z0-9._-]+==[A-Za-z0-9._+-]+", dep):
                raise ValueError(f"Review dependency in {name}")


def checkout(key):
    item = INDEX[key]
    dest = STATE / "refs" / key
    url = f"https://github.com/{item['repo']}.git"
    rev = item["commit"]
    dest.parent.mkdir(parents=True, exist_ok=True)

    def verify(path):
        if (path.is_symlink() or not (path / ".git").is_dir()
                or run("git", "rev-parse", "HEAD", cwd=path, capture=True) != rev
                or run("git", "remote", "get-url", "origin", cwd=path, capture=True) != url
                or run("git", "status", "--porcelain", "--untracked-files=all", cwd=path, capture=True)):
            raise RuntimeError(f"Not a clean pinned checkout. Preserve and move aside {path}")

    if dest.exists():
        verify(dest)
        return dest
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        repo = Path(temp) / "src"
        run("git", "init", "--quiet", repo)
        run("git", "remote", "add", "origin", url, cwd=repo)
        run("git", "fetch", "--depth=1", "--no-tags", "--no-recurse-submodules",
            "origin", rev, cwd=repo)
        run("git", "-c", "advice.detachedHead=false", "checkout", "--detach", rev, cwd=repo)
        verify(repo)
        repo.rename(dest)
    return dest


def python_exe(folder):
    return folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def setup(name):
    directory = STATE / "packages" / name
    if name in NODE:
        node, npm = shutil.which("node"), shutil.which("npm.cmd" if os.name == "nt" else "npm")
        if not node or not npm or int(run(node, "-p", "process.versions.node.split('.')[0]",
                                          capture=True)) < 22:
            raise RuntimeError("Node.js 22+ and npm required")
        if name == "web":
            checkout("36")
        source = checkout("28") if name == "meshy" else RECIPES / name
        directory.parent.mkdir(parents=True, exist_ok=True)
        if directory.exists():
            raise RuntimeError(f"Preserving existing {directory}. Run test or move it aside.")
        with tempfile.TemporaryDirectory(dir=STATE) as scratch:
            build = Path(scratch) / name
            build.mkdir()
            for filename in ("package.json", "package-lock.json"):
                shutil.copy2(source / filename, build / filename)
            if name == "meshy":
                for path in ("tests", "src"):
                    shutil.copytree(source / path, build / path)
                shutil.copy2(source / "tsconfig.json", build)
            run(npm, "ci", "--install-links", "--ignore-scripts", "--no-fund", "--no-audit", cwd=build)
            if name == "meshy":
                run(node, "node_modules/typescript/bin/tsc", cwd=build)
            build.rename(directory)
    else:
        if name in ("rea", "comfy"):
            checkout({"rea": "22", "comfy": "6"}[name])
        if directory.exists():
            raise RuntimeError(f"Preserving existing {directory}. Run test or move it aside.")
        venv.create(directory, with_pip=True)
        py = python_exe(directory)
        requirements = (RECIPES / (name + ".txt")).read_text().splitlines()
        cpu = [spec for spec in requirements if spec.endswith("+cpu")]
        if cpu:
            run(py, "-m", "pip", "install", "--only-binary=:all:", "--no-deps",
                "--index-url", "https://download.pytorch.org/whl/cpu", *cpu)
        mode = "--prefer-binary" if name in ("manim", "manimgl") else "--only-binary=:all:"
        run(py, "-m", "pip", "install", mode, *requirements)
        run(py, "-m", "pip", "check")
    test(name)


def test(name):
    folder = STATE / "packages" / name
    if not folder.is_dir():
        raise RuntimeError(f"Run setup {name} first")
    if name in NODE:
        if name == "meshy":
            run("node", "--test", "tests/api-surface.test.mjs", cwd=folder)
        elif name == "hyper":
            run("node", "node_modules/hyperframes/bin/hyperframes.mjs",
                "lint", ROOT / "examples/pulse", cwd=folder)
        else:
            run("node", "--input-type=module", "-e", {
                "web": "import {BoxGeometry} from 'three'; if(new BoxGeometry().attributes.position.count!==24) process.exit(1)",
                "canvas": """import {build} from 'esbuild';
                    const result = await build({stdin:{contents:
                        "import {Vector2} from '@motion-canvas/core';import {Rect} from '@motion-canvas/2d';console.log(new Vector2(3,4).magnitude,Rect)",
                        resolveDir: process.cwd()},bundle:true,write:false,loader:{'.css':'empty'}});
                    if (!result.outputFiles[0].contents.length) process.exit(1);""",
                "remotion": "import {interpolate} from 'remotion'; if(interpolate(5,[0,10],[0,1])!==0.5) process.exit(1)"
            }[name], cwd=folder)
    else:
        py = python_exe(folder)
        run(py, "-m", "pip", "check")
        if name in ("blender-mcp", "demucs", "video"):
            run(py, ROOT / "tests" / ("check_" + name + ".py"))
        elif name in ("comfy", "rea"):
            run(py, "-c", "import torch, comfy.cli_args" if name == "comfy" else "import rea_video",
                cwd=STATE / "refs" / ("6" if name == "comfy" else "22"))
        else:
            run(py, "-c", f"from importlib.metadata import version; print(version('{name}'))")
    print("PASS", name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("check")
    commands.add_parser("list")
    commands.add_parser("game")
    commands.add_parser("index")
    commands.add_parser("fetch").add_argument("ids", nargs="+", choices=INDEX)
    for action in ("setup", "test"):
        commands.add_parser(action).add_argument("profile", choices=PROFILES)
    args = parser.parse_args()
    validate()
    if args.action in ("game", "setup", "fetch", "test") and STATE.is_symlink():
        raise RuntimeError("Use a project-local directory for .local")
    if args.action == "fetch":
        for key in args.ids:
            print(checkout(key))
    elif args.action == "list":
        for row in ITEMS:
            print(row["id"], row["name"], row["field"], row["profile"] or "-", row["purpose"])
    elif args.action == "index":
        print(markdown(), end="")
    elif args.action == "game":
        make_game()
    elif args.action == "check":
        if (ROOT / "CATALOG.md").read_text(encoding="utf-8") != markdown():
            raise ValueError("Regenerate CATALOG.md with the index command")
        print("PASS catalog", len(INDEX), "entries and", len(PROFILES), "profiles")
        for tool in ("git", "node", "npm", "ffmpeg", "ffprobe", "blender", "godot"):
            print(tool, shutil.which(tool) or "not found")
        print("Optional commands are checked for presence only.")
    else:
        (setup if args.action == "setup" else test)(args.profile)


def make_game():
    source = checkout("tyrano")
    target = STATE / "game"
    if target.exists():
        raise RuntimeError(f"Preserving {target}. Move it aside before rebuilding.")
    with tempfile.TemporaryDirectory(dir=STATE) as temp:
        build = Path(temp) / "game"
        shutil.copytree(source / "tyrano", build / "tyrano")
        for name in ("index.html", "LICENCE.txt"):
            shutil.copy2(source / name, build)
        shutil.copytree(source / "data/system", build / "data/system")
        for name in ("scenario", "bgimage", "others"):
            (build / "data" / name).mkdir()
        for name in ("make.ks", "tyrano.ks"):
            shutil.copy2(source / "data/scenario" / name, build / "data/scenario")
        shutil.copy2(ROOT / "examples/first.ks", build / "data/scenario")
        build.rename(target)
    print(target, "prepared. Serve only this directory on loopback.")


def markdown():
    lines = ["# 制作ツールの取得元", "",
             "番号付き59件と関連4件。各リンクは対象のコミットを指す。取得と導入は別の操作。"
             "導入欄が空の項目も `python studio.py fetch ID` で参照用に取得できる。"
             "ライセンスは確認の入口であり、使用する素材・モデル・サービスの条件は個別に確認する。",
             "", "| ID | 配布元 | 分野と用途 | 導入 | 利用条件のメモ |",
             "|---|---|---|---|---|"]
    for row in ITEMS:
        link = f"https://github.com/{row['repo']}/tree/{row['commit']}"
        profile = row["profile"] or ""
        lines.append(f"| {row['id']} | [{row['name']}]({link}) | {row['field']} · {row['purpose']} | {profile} | {row['license']} |")
    lines.extend(["", "## 追加確認した11件", ""])
    lines.extend(f"- **{r['name']}**　{r['note']}" for r in ITEMS if r["note"])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Studio: {exc}")
