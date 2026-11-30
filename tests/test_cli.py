from __future__ import annotations

import runpy
import sys

import uvicorn


def test_cli_normal_launch(monkeypatch):
    calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def fake_run(*args: object, **kwargs: object) -> None:
        calls.append((args, kwargs))

    monkeypatch.setattr(uvicorn, "run", fake_run)
    monkeypatch.setattr(sys, "argv", ["gauss-studio", "--host", "0.0.0.0", "--port", "9000"])

    runpy.run_module("gauss_studio.__main__", run_name="__main__")

    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args
    assert kwargs == {"host": "0.0.0.0", "port": 9000}


def test_cli_reload_launch(monkeypatch):
    calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def fake_run(*args: object, **kwargs: object) -> None:
        calls.append((args, kwargs))

    monkeypatch.setattr(uvicorn, "run", fake_run)
    monkeypatch.setattr(
        sys,
        "argv",
        ["gauss-studio", "--host", "127.0.0.1", "--port", "8123", "--reload"],
    )

    runpy.run_module("gauss_studio.__main__", run_name="__main__")

    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args == ("gauss_studio.app:app",)
    assert kwargs == {
        "host": "127.0.0.1",
        "port": 8123,
        "reload": True,
        "reload_dirs": ["src"],
    }
