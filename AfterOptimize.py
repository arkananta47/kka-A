import math, time

# ---------- 🎯 Board Class ----------
class Mancala:
    def __init__(self):
        self.board = [4]*6 + [0] + [4]*6 + [0]

    def clone(self):
        g = Mancala()
        g.board = self.board[:]
        return g

    def valid_moves(self, player):
        return [i for i in (range(0,6) if player==0 else range(7,13)) if self.board[i] > 0]

    def apply_move(self, player, pit):
        new_board = self.clone()
        stones = new_board.board[pit]
        new_board.board[pit] = 0
        index = pit
        while stones > 0:
            index = (index + 1) % 14
            if (player==0 and index==13) or (player==1 and index==6):
                continue
            new_board.board[index] += 1
            stones -= 1

        # Capture
        if player==0 and 0 <= index < 6 and new_board.board[index]==1:
            opp = 12 - index
            new_board.board[6] += new_board.board[opp] + 1
            new_board.board[index] = new_board.board[opp] = 0
        elif player==1 and 7 <= index < 13 and new_board.board[index]==1:
            opp = 12 - index
            new_board.board[13] += new_board.board[opp] + 1
            new_board.board[index] = new_board.board[opp] = 0

        extra = (index == (6 if player==0 else 13))
        return new_board, extra

    def game_over(self):
        return all(self.board[i]==0 for i in range(0,6)) or all(self.board[i]==0 for i in range(7,13))

    def collect_remaining(self):
        if all(self.board[i]==0 for i in range(0,6)):
            for i in range(7,13):
                self.board[13] += self.board[i]
                self.board[i] = 0
        elif all(self.board[i]==0 for i in range(7,13)):
            for i in range(0,6):
                self.board[6] += self.board[i]
                self.board[i] = 0

    def score(self):
        return self.board[6], self.board[13]


# ---------- 🧮 Heuristic ----------
def evaluate(board, player):
    my_store = board.board[6] if player==0 else board.board[13]
    opp_store = board.board[13] if player==0 else board.board[6]
    my_side = sum(board.board[0:6]) if player==0 else sum(board.board[7:13])
    opp_side = sum(board.board[7:13]) if player==0 else sum(board.board[0:6])
    store_diff = my_store - opp_store
    side_diff = my_side - opp_side
    mobility = len(board.valid_moves(player)) - len(board.valid_moves(1-player))
    total_stones = my_side + opp_side
    endgame_factor = 1.0 + (1 - total_stones / 48.0) * 1.2
    return endgame_factor * (store_diff + 0.3*side_diff + 0.2*mobility)


# ---------- ⏱️ Iterative Deepening Alpha-Beta ----------
def alpha_beta_timed(board, player, max_time=2.0, max_depth=10):
    start = time.time()
    best_move = None
    best_value = -math.inf

    # cache evaluasi awal buat move ordering
    moves = board.valid_moves(player)
    moves.sort(key=lambda m: -evaluate(board.apply_move(player, m)[0], player))

    for depth in range(1, max_depth + 1):
        if time.time() - start > max_time:
            break
        val, move = alphabeta(board, depth, -math.inf, math.inf, True, player, start, max_time)
        if time.time() - start > max_time:
            break
        if val > best_value:
            best_value, best_move = val, move
    return best_value, best_move


def alphabeta(board, depth, alpha, beta, maximizing, player, start, limit):
    if time.time() - start > limit:
        return evaluate(board, player), None
    if depth == 0 or board.game_over():
        return evaluate(board, player), None

    valid = board.valid_moves(player if maximizing else 1-player)
    if not valid:
        return evaluate(board, player), None

    best_move = None
    if maximizing:
        value = -math.inf
        for m in valid:
            new_board, extra = board.apply_move(player, m)
            val, _ = alphabeta(new_board, depth-1, alpha, beta, extra or not maximizing, player, start, limit)
            if val > value:
                value, best_move = val, m
            alpha = max(alpha, value)
            if beta <= alpha or time.time() - start > limit:
                break
        return value, best_move
    else:
        value = math.inf
        for m in valid:
            new_board, extra = board.apply_move(1-player, m)
            val, _ = alphabeta(new_board, depth-1, alpha, beta, not extra and maximizing, player, start, limit)
            if val < value:
                value, best_move = val, m
            beta = min(beta, value)
            if beta <= alpha or time.time() - start > limit:
                break
        return value, best_move


# ---------- ♟️ Minimax (time-limited) ----------
def minimax_timed(board, player, max_time=2.0, max_depth=8):
    start = time.time()
    best_move = None
    best_val = -math.inf

    for depth in range(1, max_depth + 1):
        if time.time() - start > max_time:
            break
        val, move = minimax(board, depth, True, player, start, max_time)
        if time.time() - start > max_time:
            break
        if val > best_val:
            best_val, best_move = val, move
    return best_val, best_move


def minimax(board, depth, maximizing, player, start, limit):
    if time.time() - start > limit:
        return evaluate(board, player), None
    if depth == 0 or board.game_over():
        return evaluate(board, player), None

    valid = board.valid_moves(player if maximizing else 1-player)
    if not valid:
        return evaluate(board, player), None

    best_move = None
    if maximizing:
        best_val = -math.inf
        for move in valid:
            new_board, extra = board.apply_move(player, move)
            val, _ = minimax(new_board, depth-1, extra or not maximizing, player, start, limit)
            if val > best_val:
                best_val, best_move = val, move
        return best_val, best_move
    else:
        best_val = math.inf
        for move in valid:
            new_board, extra = board.apply_move(1-player, move)
            val, _ = minimax(new_board, depth-1, not extra and maximizing, player, start, limit)
            if val < best_val:
                best_val, best_move = val, move
        return best_val, best_move


# ---------- 🎮 Main Simulation ----------
TIME_LIMIT = 1  # detik per giliran
DEPTH_MINIMAX = 9
DEPTH_ALPHABETA = 10

game = Mancala()
current = 0

while not game.game_over():
    print("\nBoard:", game.board)
    if current == 0:
        print("🤖 Player 0 (Minimax) thinking...")
        _, move = minimax_timed(game, 0, TIME_LIMIT, DEPTH_MINIMAX)
    else:
        print("🤖 Player 1 (Alpha–Beta) thinking...")
        _, move = alpha_beta_timed(game, 1, TIME_LIMIT, DEPTH_ALPHABETA)

    if move is None:
        break
    print(f"Player {current} plays pit {move}")
    game, extra = game.apply_move(current, move)
    if not extra:
        current = 1 - current

game.collect_remaining()
p0, p1 = game.score()
print("\nFinal Board:", game.board)
print(f"Final Score → P0: {p0} | P1: {p1}")
print("🏁 Winner:", "Minimax" if p0 > p1 else "Alpha–Beta" if p1 > p0 else "Draw")
