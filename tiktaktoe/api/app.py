from __future__ import annotations

import json
from typing import List, Literal, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field, ValidationError, validator

from tiktaktoe.heuristics.base import HeuristicLoadError, HeuristicSpec
from tiktaktoe.heuristics.registry import HeuristicRegistry
from tiktaktoe.runner import GameRunner, PlayerDefinition

app = FastAPI(title="Tic-Tac-Toe Minimax Arena", version="0.1.0")


class MoveOutput(BaseModel):
    turn: int
    player: str
    symbol: Literal["X", "O"]
    move: dict
    board_after_move: List[List[str]]
    score: float
    duration_ms: float


class HeuristicPayload(BaseModel):
    language: str = Field(default="python", examples=["python"])
    function_name: str = Field(default="evaluate")


class PlayerPayload(BaseModel):
    name: str = Field(default="Player")
    symbol: Optional[Literal["X", "O"]] = None
    depth: int = Field(default=3, ge=1, le=9)
    heuristic: HeuristicPayload

    @validator("symbol", always=True)
    def validate_symbol(cls, value, values):
        return value


class PlayRequest(BaseModel):
    board_size: int = Field(default=3, ge=3, le=7)
    player1: PlayerPayload
    player2: PlayerPayload

    @validator("board_size")
    def board_size_must_be_odd(cls, value: int) -> int:
        if value not in {3, 5, 7}:
            raise ValueError("board_size must be one of 3, 5, or 7.")
        return value


class PlayResponse(BaseModel):
    winner: Optional[str]
    winner_symbol: Optional[str]
    draw: bool
    board_size: int
    steps: List[MoveOutput]


@app.get("/healthz")
def health() -> dict:
    return {"status": "ok"}


async def _read_code(upload: UploadFile, label: str) -> str:
    content = await upload.read()
    if not content:
        raise HTTPException(status_code=400, detail=f"{label} file is empty.")
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"{label} must be UTF-8 encoded.") from exc


@app.post("/api/v1/play", response_model=PlayResponse)
async def play_game(
    payload: str = Form(..., description="JSON payload describing board_size and player metadata"),
    player1_code: UploadFile = File(...),
    player2_code: UploadFile = File(...),
    player1_depth: Optional[int] = Form(
        None, description="Override for player1 minimax depth", ge=1, le=9
    ),
    player2_depth: Optional[int] = Form(
        None, description="Override for player2 minimax depth", ge=1, le=9
    ),
) -> PlayResponse:
    try:
        parsed_payload = PlayRequest.parse_raw(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=json.loads(exc.json())) from exc

    if player1_depth is not None:
        parsed_payload.player1.depth = player1_depth
    if player2_depth is not None:
        parsed_payload.player2.depth = player2_depth

    p1_symbol = parsed_payload.player1.symbol or "X"
    p2_symbol = parsed_payload.player2.symbol or ("O" if p1_symbol == "X" else "X")

    if p1_symbol == p2_symbol:
        raise HTTPException(status_code=400, detail="Player symbols must be distinct.")

    player1_code_str = await _read_code(player1_code, "player1_code")
    player2_code_str = await _read_code(player2_code, "player2_code")

    try:
        player1_fn = HeuristicRegistry.load(
            HeuristicSpec(
                language=parsed_payload.player1.heuristic.language,
                function_name=parsed_payload.player1.heuristic.function_name,
                code=player1_code_str,
                name=parsed_payload.player1.name,
            )
        )
        player2_fn = HeuristicRegistry.load(
            HeuristicSpec(
                language=parsed_payload.player2.heuristic.language,
                function_name=parsed_payload.player2.heuristic.function_name,
                code=player2_code_str,
                name=parsed_payload.player2.name,
            )
        )
    except HeuristicLoadError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    runner = GameRunner(board_size=parsed_payload.board_size)
    result = runner.run(
        PlayerDefinition(
            name=parsed_payload.player1.name,
            symbol=p1_symbol,
            evaluator=player1_fn,
            depth=parsed_payload.player1.depth,
        ),
        PlayerDefinition(
            name=parsed_payload.player2.name,
            symbol=p2_symbol,
            evaluator=player2_fn,
            depth=parsed_payload.player2.depth,
        ),
    )

    steps = [
        MoveOutput(
            turn=step.turn,
            player=step.player,
            symbol=step.symbol,  # type: ignore[arg-type]
            move=step.move,
            board_after_move=step.board_after_move,
            score=step.score,
            duration_ms=step.duration_ms,
        )
        for step in result.steps
    ]

    return PlayResponse(
        winner=result.winner,
        winner_symbol=result.winner_symbol,
        draw=result.draw,
        board_size=parsed_payload.board_size,
        steps=steps,
    )


def create_app() -> FastAPI:
    return app
