# connect4-ai

Play Connect 4 against a computer that looks five moves ahead.

Minimax search with alpha-beta pruning, written in Python. Flask serves it to your browser.

The 2025 code is mine. The 2026 changes (security fixes, tests, measurement, page design, README, demo GIF and CI) were made with Claude Code; each is its own commit.

<p align="center">
  <img src="docs/demo.gif" width="576" alt="One game in the browser. The player drops red discs, the computer answers with yellow, and the computer wins with four yellow discs in a row.">
</p>

The computer's median move takes 0.093 s, measured on 30 positions with an Intel Core Ultra 5 125H.

[What it searches](#what-it-searches) · [Run it](#run-it) · [Limits](#limits)

## What it searches

After each of your moves, the computer searches five moves ahead, its own and yours in turn. It stops at that depth, so it cannot see further. A win or a loss scores about ±1000. Any other position gets a small score. The computer gains points for its pieces in the centre column and for its own horizontal twos and threes with room to complete. It loses more for your horizontal threes.

Alpha-beta pruning skips branches that cannot change the result. In the measurement below it chose the same move as plain minimax in every position while searching about 10 times fewer positions.

| 30 positions, depth 5, Intel Core Ultra 5 125H | Median | Max |
|---|---:|---:|
| Time per move, alpha-beta | 0.093 s | 0.246 s |
| Positions per move, alpha-beta | 1,806 | 3,760 |
| Time per move, plain minimax | 1.578 s | 1.911 s |
| Positions per move, plain minimax | 18,299 | 19,607 |

Source: [`logs/measure.txt`](logs/measure.txt), produced by `python measure.py`. The positions come from seeded random play, with the computer to move.

## Run it

```bash
git clone https://github.com/viliusjan/connect4-ai
cd connect4-ai
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python connect4.py
```

Then open http://localhost:8000.

- `SECRET_KEY` signs the session cookie. If it is not set, a random key is used, and games reset when the server restarts.
- Each browser gets its own game. The board and the win/loss count are stored in that browser's session cookie as plain JSON.
- `python test_connect4.py` plays a full game. It also checks that a tampered cookie or an invalid board starts a new game.
- Tested with Python 3.12.16, Flask 3.1.3 and NumPy 2.5.5 on Windows 11.

## Limits

- The search depth is fixed at 5. There is no iterative deepening and no opening book.
- The position score looks only at the centre column and at horizontal rows. It ignores vertical and diagonal threats until they end the game inside the search.
- It has not been tested against another Connect 4 engine.
- It is a local development server (`app.run`), not a production deployment.

## License

MIT, see [LICENSE](LICENSE).
