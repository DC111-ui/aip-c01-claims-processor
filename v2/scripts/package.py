"""Build the two code zips into v2/build/.

    lambda.zip  handlers.py + claims_poc + claims_v2 + a current boto3 (for the bedrock-agentcore
                and Cognito clients), for the python3.13 arm64 Lambda runtime
    agent.zip   main.py + the agents + claims_poc + claims_v2 + dependencies built for
                linux aarch64 / CPython 3.13 (AgentCore Runtime direct code deployment)

Each zip name carries a content hash, so a code change gives CloudFormation a new S3 key.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "v2" / "build"
PACKAGES = ("claims_poc", "claims_v2", "claims_v3")


def pip_install(target: Path, args: list[str]) -> None:
    """uv evaluates environment markers for the target platform (pip --platform does not, so it
    pulls in Windows-only dependencies such as pywin32 when run on Windows)."""
    uv = shutil.which("uv")
    if not uv:
        sys.exit("uv is required to build linux aarch64 dependencies: https://docs.astral.sh/uv/")
    subprocess.run([uv, "pip", "install", "--quiet", "--target", str(target),
                    "--python-platform", "aarch64-manylinux_2_28", "--python-version", "3.13",
                    "--only-binary", ":all:", *args], check=True)


def copy_packages(dest: Path) -> None:
    for pkg in PACKAGES:
        shutil.copytree(ROOT / pkg, dest / pkg, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def zip_dir(src: Path, name: str) -> Path:
    files = sorted(p for p in src.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    digest = hashlib.sha256()
    for p in files:
        digest.update(str(p.relative_to(src)).encode())
        digest.update(p.read_bytes())
    out = BUILD / f"{name}-{digest.hexdigest()[:12]}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info = zipfile.ZipInfo(str(p.relative_to(src)).replace("\\", "/"), date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, p.read_bytes())
    return out


def build_lambda() -> Path:
    stage = BUILD / "lambda"
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    for f in ("handlers.py", "review_page.py"):
        shutil.copy(ROOT / "v2" / "lambdas" / f, stage / f)
    copy_packages(stage)
    pip_install(stage, ["boto3>=1.40"])
    return zip_dir(stage, "lambda")


def build_agent() -> Path:
    stage = BUILD / "agent"
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    for f in ("main.py", "claims_agents.py", "schemas.py"):
        shutil.copy(ROOT / "v2" / "agent" / f, stage / f)
    copy_packages(stage)
    pip_install(stage, ["-r", str(ROOT / "v2" / "agent" / "requirements.txt")])
    return zip_dir(stage, "agent")


if __name__ == "__main__":
    BUILD.mkdir(parents=True, exist_ok=True)
    for old in BUILD.glob("*.zip"):
        old.unlink()
    lam, agent = build_lambda(), build_agent()
    for z in (lam, agent):
        print(f"{z.name} {z.stat().st_size / 1e6:.1f} MB")
