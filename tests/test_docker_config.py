import pathlib
import shutil
import subprocess

import pytest


ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_docker_files_contract():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    compose = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    dockerignore = (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
    assert "python:3.15-slim" in dockerfile
    assert "main.py" in dockerfile
    assert "mongo:6.0" in compose
    assert "healthcheck:" in compose
    assert "condition: service_healthy" in compose
    assert ".env" in dockerignore
    assert "build/" in dockerignore
    assert (ROOT / "Gourmet.spec").exists()


def test_compose_config_is_valid():
    if not shutil.which("docker"):
        pytest.skip("docker CLI не установлен")
    result = subprocess.run(
        ["docker", "compose", "config", "--quiet"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
