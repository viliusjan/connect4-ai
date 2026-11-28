"""Measure time and positions searched per AI move, with and without alpha-beta pruning.

Run: python measure.py > logs/measure.txt
Positions come from random legal play (fixed seed), always with the AI to move.
"""
import math
import platform
import random
import statistics
import time

from connect4 import Connect4, Connect4AI

N_POSITIONS = 30
SEED = 1


class PlainMinimax(Connect4AI):
    """Same search and evaluation, but never prunes (the `break` lines removed)."""

    def alpha_beta(self, game, depth, alpha, beta, is_maximizing):
        self.nodes_evaluated += 1
        winner = game.check_winner()
        if winner == 2:
            return 1000 + depth
        elif winner == 1:
            return -1000 - depth
        elif game.is_board_full() or depth == 0:
            return self.evaluate_position(game)
        moves = sorted(game.get_valid_moves(), key=lambda x: abs(x - 3))
        best = -math.inf if is_maximizing else math.inf
        for col in moves:
            game.make_move(col, 2 if is_maximizing else 1)
            score = self.alpha_beta(game, depth - 1, alpha, beta, not is_maximizing)
            game.undo_move(col)
            best = max(best, score) if is_maximizing else min(best, score)
        return best


def random_positions(n, rng):
    positions = []
    while len(positions) < n:
        game = Connect4()
        plies = rng.choice(range(1, 20, 2))  # odd: the human has just moved, AI to move
        for i in range(plies):
            game.make_move(rng.choice(game.get_valid_moves()), 1 if i % 2 == 0 else 2)
            if game.check_winner() or game.is_board_full():
                break
        else:
            positions.append(game)
    return positions


def run(ai_class, positions):
    times, nodes, moves = [], [], []
    for game in positions:
        move, seconds, count = ai_class(depth=5).get_best_move(game)
        times.append(seconds)
        nodes.append(count)
        moves.append(move)
    return times, nodes, moves


def row(name, values, fmt):
    return f"{name:<34} median {fmt(statistics.median(values)):>10}   max {fmt(max(values)):>10}"


if __name__ == "__main__":
    positions = random_positions(N_POSITIONS, random.Random(SEED))
    print(f"# {N_POSITIONS} positions from random play (seed {SEED}), AI to move, depth 5")
    print(f"# CPU: {platform.processor()} | Python {platform.python_version()} | {platform.platform()}")
    start = time.time()
    t_ab, n_ab, m_ab = run(Connect4AI, positions)
    t_mm, n_mm, m_mm = run(PlainMinimax, positions)
    assert m_ab == m_mm, "pruning changed the chosen move"
    print(row("alpha-beta: time per move (s)", t_ab, lambda v: f"{v:.3f}"))
    print(row("alpha-beta: positions per move", n_ab, lambda v: f"{v:,.0f}"))
    print(row("plain minimax: time per move (s)", t_mm, lambda v: f"{v:.3f}"))
    print(row("plain minimax: positions per move", n_mm, lambda v: f"{v:,.0f}"))
    print(f"# same move chosen in all {N_POSITIONS} positions; total {time.time() - start:.0f} s")
