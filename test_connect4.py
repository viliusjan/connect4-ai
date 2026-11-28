"""Small checks for the Flask app. Run: python test_connect4.py"""
import os

os.environ.setdefault("SECRET_KEY", "test-only-key")
from connect4 import app  # noqa: E402

EMPTY = [[0] * 7 for _ in range(6)]


def play_full_game(client):
    client.post("/new_game")
    for _ in range(21):  # at most 21 human moves on a 6x7 board
        board = client.get("/get_game_state").get_json()["board"]
        col = next(c for c in range(7) if board[0][c] == 0)
        result = client.post("/make_move", json={"column": col}).get_json()
        if "winner" in result:
            return result
    raise AssertionError("game did not end")


def test_full_game_ends():
    result = play_full_game(app.test_client())
    assert result["winner"] in (0, 1, 2), result


def test_tampered_cookie_starts_fresh_game():
    client = app.test_client()
    play_full_game(client)
    client.set_cookie("session", "tampered.value.here")
    state = client.get("/get_game_state").get_json()
    assert state["board"] == EMPTY and state["game_active"], state


def test_invalid_board_in_session_is_rejected():
    client = app.test_client()
    with client.session_transaction() as sess:
        sess["game"] = {"board": [[9] * 7] * 6, "current_player": 1, "move_count": 0,
                        "game_start_time": 0.0, "game_ended": False}
    assert client.get("/get_game_state").get_json()["board"] == EMPTY


def test_bad_column_is_refused():
    client = app.test_client()
    client.post("/new_game")
    for bad in ("3", 7, -1, None):
        assert "error" in client.post("/make_move", json={"column": bad}).get_json()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
