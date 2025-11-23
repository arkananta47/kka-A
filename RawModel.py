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
        """Lubang yang masih punya batu."""
        return [i for i in (range(0,6) if player==0 else range(7,13)) if self.board[i] > 0]

    def apply_move(self, player, pit):
        """Main satu langkah."""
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
            new_board.board[index] = new_board.board[opposite] = 0
        elif player == 1 and 7 <= index < 13 and new_board.board[index] == 1:
            opposite = 12 - index
            new_board.board[13] += new_board.board[opposite] + 1
            new_board.board[index] = new_board.board[opposite] = 0

        extra_turn = (index == 6 and player == 0) or (index == 13 and player == 1)
        return new_board, extra_turn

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

# Heuristic
def evaluate(board, player):
    """Evaluasi sederhana: selisih store + selisih batu sisi sendiri."""
    my_store = board.board[6] if player == 0 else board.board[13]
    opp_store = board.board[13] if player == 0 else board.board[6]
    my_side = sum(board.board[0:6]) if player == 0 else sum(board.board[7:13])
    opp_side = sum(board.board[7:13]) if player == 0 else sum(board.board[0:6])
    return (my_store - opp_store) + 0.2 * (my_side - opp_side)

# Minimax
def minimax(board, depth, maximizing, player):
    if depth == 0 or board.game_over():
        return evaluate(board, player), None

    valid_moves = board.valid_moves(player if maximizing else 1 - player)
    if not valid_moves:
        return evaluate(board, player), None

    best_move = None

    if maximizing:
        best_val = -math.inf
        for move in valid_moves:
            new_board, extra = board.apply_move(player, move)
            val, _ = minimax(new_board, depth - 1, extra or not maximizing, player)
            if val > best_val:
                best_val, best_move = val, move
        return best_val, best_move
    else:
        best_val = math.inf
        for move in valid_moves:
            new_board, extra = board.apply_move(1 - player, move)
            val, _ = minimax(new_board, depth - 1, not extra and maximizing, player)
            if val < best_val:
                best_val, best_move = val, move
        return best_val, best_move

# Alpha-Beta
def alphabeta(board, depth, alpha, beta, maximizing, player):
    if depth == 0 or board.game_over():
        return evaluate(board, player), None

    valid_moves = board.valid_moves(player if maximizing else 1 - player)
    if not valid_moves:
        return evaluate(board, player), None

    best_move = None

    if maximizing:
        best_val = -math.inf
        for move in valid_moves:
            new_board, extra = board.apply_move(player, move)
            val, _ = alphabeta(new_board, depth - 1, alpha, beta, extra or not maximizing, player)
            if val > best_val:
                best_val, best_move = val, move
            alpha = max(alpha, val)
            if beta <= alpha:
                break
        return best_val, best_move
    else:
        best_val = math.inf
        for move in valid_moves:
            new_board, extra = board.apply_move(1 - player, move)
            val, _ = alphabeta(new_board, depth - 1, alpha, beta, not extra and maximizing, player)
            if val < best_val:
                best_val, best_move = val, move
            beta = min(beta, val)
            if beta <= alpha:
                break
        return best_val, best_move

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
        print("🤖 Player 1 (Alpha–Beta) thinking...")
        _, move = alphabeta(game, depth_alphabeta, -math.inf, math.inf, True, 1)

    if move is None:
        break

    print(f"Player {current} memilih lubang {move}")
    game, extra = game.apply_move(current, move)
    if not extra:
        current = 1 - current

game.collect_remaining()
p0, p1 = game.score()
print("\nFinal Board:", game.board)
print(f"Final Score → P0: {p0} | P1: {p1}")
print("Winner:", "Minimax" if p0 > p1 else "Alpha–Beta" if p1 > p0 else "Draw")
