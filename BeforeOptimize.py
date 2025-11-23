import math
import time

class Mancala:
    def __init__(self):
        self.board = [4]*6 + [0] + [4]*6 + [0]

    def clone(self):
        new_game = Mancala()
        new_game.board = self.board[:]
        return new_game

    def valid_moves(self, player):
        """Mengembalikan semua lubang yang bisa dimainkan."""
        if player == 0:
            return [i for i in range(0, 6) if self.board[i] > 0]
        else:
            return [i for i in range(7, 13) if self.board[i] > 0]

    def apply_move(self, player, pit):
        """Menjalankan satu langkah permainan."""
        new_board = self.clone()
        stones = new_board.board[pit]
        new_board.board[pit] = 0
        index = pit

        while stones > 0:
            index = (index + 1) % 14
            if (player == 0 and index == 13) or (player == 1 and index == 6):
                continue
            new_board.board[index] += 1
            stones -= 1

        if player == 0 and 0 <= index < 6 and new_board.board[index] == 1:
            opposite = 12 - index
            new_board.board[6] += new_board.board[opposite] + 1
            new_board.board[index] = 0
            new_board.board[opposite] = 0
        elif player == 1 and 7 <= index < 13 and new_board.board[index] == 1:
            opposite = 12 - index
            new_board.board[13] += new_board.board[opposite] + 1
            new_board.board[index] = 0
            new_board.board[opposite] = 0

        extra_turn = (index == 6 and player == 0) or (index == 13 and player == 1)
        return new_board, extra_turn

    def game_over(self):
        """Cek apakah salah satu sisi kosong (game selesai)."""
        left_empty = all(self.board[i] == 0 for i in range(0, 6))
        right_empty = all(self.board[i] == 0 for i in range(7, 13))
        return left_empty or right_empty

    def collect_remaining(self):
        """Kumpulkan sisa batu ke store masing-masing."""
        if all(self.board[i] == 0 for i in range(0, 6)):
            for i in range(7, 13):
                self.board[13] += self.board[i]
                self.board[i] = 0
        elif all(self.board[i] == 0 for i in range(7, 13)):
            for i in range(0, 6):
                self.board[6] += self.board[i]
                self.board[i] = 0

    def score(self):
        return self.board[6], self.board[13]


# Heuristic
def evaluate(board, player):
    """Menghitung skor posisi board dari sudut pandang 'player'."""
    my_store = board.board[6] if player == 0 else board.board[13]
    opp_store = board.board[13] if player == 0 else board.board[6]
    my_side = sum(board.board[0:6]) if player == 0 else sum(board.board[7:13])
    opp_side = sum(board.board[7:13]) if player == 0 else sum(board.board[0:6])

    store_diff = my_store - opp_store

    side_diff = my_side - opp_side

    mobility = len(board.valid_moves(player)) - len(board.valid_moves(1 - player))

    my_empty = sum(1 for i in (range(0,6) if player==0 else range(7,13)) if board.board[i] == 0)
    capture_potential = 6 - my_empty

    tempo = my_side / (my_side + opp_side + 1)

    total_stones = my_side + opp_side
    endgame_factor = 1.0 + (1 - total_stones / 48.0) * 1.5

    if my_side == 0 and opp_side > 0:
        empty_side_penalty = -opp_side
    elif opp_side == 0 and my_side > 0:
        empty_side_penalty = +my_side
    else:
        empty_side_penalty = 0

    extra_turns = 0
    pits = range(0, 6) if player == 0 else range(7, 13)
    for i in pits:
        if board.board[i] > 0:
            if (i + board.board[i]) % 14 == (6 if player == 0 else 13):
                extra_turns += 1

    value = (
        endgame_factor * store_diff +
        0.3 * side_diff +
        0.2 * mobility +
        0.1 * capture_potential +
        0.05 * tempo +
        empty_side_penalty +
        0.4 * extra_turns
    )

    return value


# Minimax
def minimax(board, depth, maximizing, player):
    if depth == 0 or board.game_over():
        return evaluate(board, player), None

    valid = board.valid_moves(player if maximizing else 1 - player)
    if not valid:
        return evaluate(board, player), None

    best_move = None

    if maximizing:
        best_value = -math.inf
        for move in valid:
            new_board, extra = board.apply_move(player, move)
            next_max = extra or not maximizing
            val, _ = minimax(new_board, depth - 1, next_max, player)
            if val > best_value:
                best_value = val
                best_move = move
        return best_value, best_move
    else:
        best_value = math.inf
        for move in valid:
            new_board, extra = board.apply_move(1 - player, move)
            next_max = not extra and maximizing
            val, _ = minimax(new_board, depth - 1, next_max, player)
            if val < best_value:
                best_value = val
                best_move = move
        return best_value, best_move


# Alpha-Beta
def alphabeta(board, depth, alpha, beta, maximizing, player):
    if depth == 0 or board.game_over():
        return evaluate(board, player), None

    valid = board.valid_moves(player if maximizing else 1 - player)
    if not valid:
        return evaluate(board, player), None

    best_move = None

    if maximizing:
        best_value = -math.inf
        for move in valid:
            new_board, extra = board.apply_move(player, move)
            next_max = extra or not maximizing
            val, _ = alphabeta(new_board, depth - 1, alpha, beta, next_max, player)
            if val > best_value:
                best_value = val
                best_move = move
            alpha = max(alpha, val)
            if beta <= alpha:
                break
        return best_value, best_move
    else:
        best_value = math.inf
        for move in valid:
            new_board, extra = board.apply_move(1 - player, move)
            next_max = not extra and maximizing
            val, _ = alphabeta(new_board, depth - 1, alpha, beta, next_max, player)
            if val < best_value:
                best_value = val
                best_move = move
            beta = min(beta, val)
            if beta <= alpha:
                break
        return best_value, best_move


# Game
depth_minimax = 6
depth_alphabeta = 8
game = Mancala()
current = 0

while not game.game_over():
    print("\nBoard:", game.board)
    if current == 0:
        print("🤖 Player 0 (Minimax) thinking...")
        _, move = minimax(game, depth_minimax, True, 0)
    else:
        print("🤖 Player 1 (Alpha-Beta) thinking...")
        _, move = alphabeta(game, depth_alphabeta, -math.inf, math.inf, True, 1)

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
print("Winner:", "Minimax" if p0 > p1 else "Alpha–Beta" if p1 > p0 else "Draw")
