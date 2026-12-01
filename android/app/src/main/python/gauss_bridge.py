"""Bridge between the Android WebView and the exact Python engine."""

from __future__ import annotations

import json
import traceback
from typing import Any

from gauss_studio.engine import (
    GOAL_LABELS,
    PRESETS,
    MatrixError,
    analyze,
    hint,
    operation_result,
    read_board,
    read_operation,
    solve,
)


def _board(payload: dict[str, Any]):
    board, augmented = read_board(payload["matrix"], int(payload.get("augmented", 1)))
    goal = payload.get("goal", "echelon")
    rows = len(board)
    cols = len(board[0])
    if goal == "inverse" and (augmented != rows or cols != 2 * rows):
        raise MatrixError(
            "В режиме обратной матрицы нужна матрица [A | I]: квадратная A и единичная I справа."
        )
    if goal == "equation" and (cols - augmented != rows or augmented < 1):
        raise MatrixError("Для уравнения A·X = B нужна квадратная A и хотя бы один столбец B.")
    return board, augmented, goal


def _handle(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    if path == "/api/health":
        return {"status": "ok", "version": "apk"}
    if path == "/api/presets":
        return {"presets": PRESETS, "goals": GOAL_LABELS}

    board, augmented, goal = _board(payload)
    if path == "/api/analyze":
        return analyze(board, augmented, goal)
    if path == "/api/hint":
        result = hint(board, augmented, goal)
        result["analysis"] = analyze(board, augmented, goal)
        return result
    if path == "/api/solve":
        return solve(board, augmented, goal)
    if path == "/api/operation":
        if len(board) < 2:
            raise MatrixError("Для преобразований строк нужно хотя бы две строки.")
        op = read_operation(
            payload["op"],
            int(payload.get("source", 0)),
            int(payload.get("target", 1)),
            payload.get("factor", "1"),
            len(board),
        )
        return operation_result(board, augmented, goal, op)
    raise MatrixError(f"Неизвестный запрос: {path}")


def handle(path: str, payload_json: str = "{}") -> str:
    """Called from Java. Returns an envelope so JS can map errors to HTTP codes."""
    try:
        payload = json.loads(payload_json or "{}")
        if not isinstance(payload, dict):
            raise MatrixError("Некорректный запрос.")
        return json.dumps({"ok": True, "data": _handle(path, payload)}, ensure_ascii=False)
    except MatrixError as exc:
        return json.dumps({"ok": False, "detail": str(exc)}, ensure_ascii=False)
    except Exception as exc:  # noqa: BLE001 - this is the outer WebView boundary
        traceback.print_exc()
        return json.dumps({"ok": False, "detail": f"Ошибка движка: {exc}"}, ensure_ascii=False)
