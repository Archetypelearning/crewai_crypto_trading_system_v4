from __future__ import annotations

import importlib.util
import os
import platform
import shutil
import socket
import sys
from pathlib import Path

from crypto_trader.config.settings import get_settings


def _port_open(host: str, port: int) -> bool:
    s = socket.socket()
    s.settimeout(0.5)
    try:
        s.connect((host, port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def run_setup_checks() -> dict:
    settings = get_settings()
    root = Path.cwd()
    checks = []

    checks.append(
        {
            "name": "Python",
            "status": "OK" if sys.version_info[:2] >= (3, 10) and sys.version_info[:2] < (3, 14) else "ERROR",
            "detail": f"Python {platform.python_version()}",
        }
    )
    checks.append(
        {
            "name": ".env",
            "status": "OK" if (root / ".env").exists() else "WARNING",
            "detail": "Found .env" if (root / ".env").exists() else "No .env file found; defaults will be used",
        }
    )
    checks.append(
        {
            "name": "Streamlit",
            "status": "OK" if importlib.util.find_spec("streamlit") else "ERROR",
            "detail": "streamlit import available" if importlib.util.find_spec("streamlit") else "streamlit missing",
        }
    )
    ollama_cli = shutil.which("ollama")
    checks.append(
        {
            "name": "Ollama CLI",
            "status": "OK" if ollama_cli else "WARNING",
            "detail": ollama_cli or "ollama executable not found in PATH",
        }
    )
    checks.append(
        {
            "name": "Ollama Server",
            "status": "OK" if _port_open("127.0.0.1", 11434) else "WARNING",
            "detail": "localhost:11434 reachable" if _port_open("127.0.0.1", 11434) else "localhost:11434 not reachable",
        }
    )
    checks.append(
        {
            "name": "pyproject.toml",
            "status": "OK" if (root / "pyproject.toml").exists() else "WARNING",
            "detail": "Packaging file present" if (root / "pyproject.toml").exists() else "No pyproject.toml found",
        }
    )
    checks.append(
        {
            "name": "Binance Toggle",
            "status": "OK" if not settings.binance_enabled or (settings.binance_api_key and settings.binance_api_secret) else "WARNING",
            "detail": "Enabled with keys" if settings.binance_enabled and settings.binance_api_key and settings.binance_api_secret else ("Disabled by config" if not settings.binance_enabled else "Enabled but keys missing"),
        }
    )

    overall = "OK" if all(c["status"] == "OK" for c in checks) else "WARNING"
    return {
        "agent": "Setup & Environment Agent",
        "status": overall,
        "checks": checks,
        "summary": "Validated Python, package availability, env file, Ollama reachability, packaging, and Binance toggle state.",
    }
