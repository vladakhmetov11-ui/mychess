"""Simple console chess. Enter moves like: e2e4. Type 'quit' to exit.
Supports: legal move checking, check/checkmate/stalemate, castling, auto-queen promotion.
(No en passant, no draw-by-repetition, for simplicity.)
"""

START = [
    "rnbqkbnr",
    "pppppppp",
    "........",
    "........",
    "........",
    "........",
    "PPPPPPPP",
    "RNBQKBNR",
]

KNIGHT = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
KING = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
ROOK = [(-1, 0), (1, 0), (0, -1), (0, 1)]
BISHOP = [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def inside(r, c):
    return 0 <= r < 8 and 0 <= c < 8


def is_white(p):
    return p.isupper()


def pseudo_moves(board, r, c, attacks_only=False):
    """Moves ignoring check. With attacks_only, returns squares the piece attacks."""
    p = board[r][c]
    white = is_white(p)
    kind = p.lower()
    out = []

    def enemy(x):
        return x != "." and is_white(x) != white

    if kind == "p":
        d = -1 if white else 1
        start = 6 if white else 1
        for dc in (-1, 1):
            nr, nc = r + d, c + dc
            if inside(nr, nc) and (attacks_only or enemy(board[nr][nc])):
                out.append((nr, nc))
        if not attacks_only:
            if inside(r + d, c) and board[r + d][c] == ".":
                out.append((r + d, c))
                if r == start and board[r + 2 * d][c] == ".":
                    out.append((r + 2 * d, c))
    elif kind in ("n", "k"):
        for dr, dc in (KNIGHT if kind == "n" else KING):
            nr, nc = r + dr, c + dc
            if inside(nr, nc) and (board[nr][nc] == "." or enemy(board[nr][nc])):
                out.append((nr, nc))
    else:
        dirs = ROOK if kind == "r" else BISHOP if kind == "b" else ROOK + BISHOP
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            while inside(nr, nc):
                if board[nr][nc] == ".":
                    out.append((nr, nc))
                else:
                    if enemy(board[nr][nc]):
                        out.append((nr, nc))
                    break
                nr += dr
                nc += dc
    return out


def attacked(board, r, c, by_white):
    for rr in range(8):
        for cc in range(8):
            p = board[rr][cc]
            if p != "." and is_white(p) == by_white:
                if (r, c) in pseudo_moves(board, rr, cc, attacks_only=True):
                    return True
    return False


def find_king(board, white):
    target = "K" if white else "k"
    for r in range(8):
        for c in range(8):
            if board[r][c] == target:
                return r, c


def in_check(board, white):
    kr, kc = find_king(board, white)
    return attacked(board, kr, kc, not white)


def apply_move(board, fr, fc, tr, tc):
    b = [row[:] for row in board]
    p = b[fr][fc]
    b[fr][fc] = "."
    b[tr][tc] = p
    if p in "Pp" and tr in (0, 7):  # auto-queen
        b[tr][tc] = "Q" if p == "P" else "q"
    if p in "Kk" and abs(tc - fc) == 2:  # castling: move the rook too
        if tc == 6:
            b[tr][5], b[tr][7] = b[tr][7], "."
        else:
            b[tr][3], b[tr][0] = b[tr][0], "."
    return b


def legal_moves(board, white, castle):
    moves = []
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p == "." or is_white(p) != white:
                continue
            for tr, tc in pseudo_moves(board, r, c):
                if not in_check(apply_move(board, r, c, tr, tc), white):
                    moves.append((r, c, tr, tc))
    # castling
    row = 7 if white else 0
    king = "K" if white else "k"
    rook = "R" if white else "r"
    if board[row][4] == king and not in_check(board, white):
        ks, qs = ("K", "Q") if white else ("k", "q")
        if (ks in castle and board[row][7] == rook
                and board[row][5] == "." and board[row][6] == "."
                and not attacked(board, row, 5, not white)
                and not attacked(board, row, 6, not white)):
            moves.append((row, 4, row, 6))
        if (qs in castle and board[row][0] == rook
                and all(board[row][x] == "." for x in (1, 2, 3))
                and not attacked(board, row, 3, not white)
                and not attacked(board, row, 2, not white)):
            moves.append((row, 4, row, 2))
    return moves


def update_castle(castle, fr, fc, tr, tc):
    squares = {(7, 4): "KQ", (7, 7): "K", (7, 0): "Q", (0, 4): "kq", (0, 7): "k", (0, 0): "q"}
    for sq in ((fr, fc), (tr, tc)):
        for ch in squares.get(sq, ""):
            castle.discard(ch)


def show(board):
    print()
    for r in range(8):
        print(8 - r, " ".join(board[r]))
    print("  a b c d e f g h\n")


def parse(text):
    text = text.strip().lower()
    if len(text) != 4:
        return None
    try:
        fc, fr, tc, tr = ord(text[0]) - 97, 8 - int(text[1]), ord(text[2]) - 97, 8 - int(text[3])
    except ValueError:
        return None
    if not (inside(fr, fc) and inside(tr, tc)):
        return None
    return fr, fc, tr, tc


def main():
    board = [list(row) for row in START]
    castle = set("KQkq")
    white = True
    while True:
        show(board)
        moves = legal_moves(board, white, castle)
        side = "White" if white else "Black"
        if not moves:
            if in_check(board, white):
                print(f"Checkmate! {'Black' if white else 'White'} wins.")
            else:
                print("Stalemate - draw.")
            return
        if in_check(board, white):
            print("Check!")
        text = input(f"{side} to move: ")
        if text.strip().lower() in ("quit", "exit", "q"):
            return
        mv = parse(text)
        if mv is None or mv not in moves:
            print("Illegal move or bad format (use e.g. e2e4).")
            continue
        board = apply_move(board, *mv)
        update_castle(castle, *mv)
        white = not white


if __name__ == "__main__":
    main()
