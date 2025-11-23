import math
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

class MancalaBoard:
    def __init__(self, board=None):
        if board:
            self.board = board[:]
        else:
            self.board = [4]*6 + [0] + [4]*6 + [0]

    def move(self, pit, player=0):
        b = self.board[:]
        stones = b[pit]
        if stones == 0:
            return None, False

        b[pit] = 0
        i = pit
        while stones > 0:
            i = (i + 1) % 14
            if pit <= 5 and i == 13: continue
            if pit >= 7 and i == 6: continue
            b[i] += 1
            stones -= 1

        extra_turn = False
        if pit <= 5:
            if i == 6: extra_turn = True
            elif 0 <= i <= 5 and b[i] == 1 and b[12 - i] > 0:
                b[6] += b[i] + b[12 - i]
                b[i] = b[12 - i] = 0
        else:
            if i == 13: extra_turn = True
            elif 7 <= i <= 12 and b[i] == 1 and b[12 - i] > 0:
                b[13] += b[i] + b[12 - i]
                b[i] = b[12 - i] = 0

        return MancalaBoard(b), extra_turn

    def is_game_over(self):
        return sum(self.board[0:6]) == 0 or sum(self.board[7:13]) == 0

    def collect_remaining(self):
        self.board[6] += sum(self.board[0:6])
        self.board[13] += sum(self.board[7:13])
        for i in range(0, 6): self.board[i] = 0
        for i in range(7, 13): self.board[i] = 0

    def evaluate(self):
        ai_store = self.board[13]
        player_store = self.board[6]
        ai_side = sum(self.board[7:13])
        player_side = sum(self.board[0:6])
        return (ai_store - player_store) * 3 + (ai_side - player_side) * 0.3

# Alpha-Beta
def alphabeta(board, depth, alpha, beta, maximizing_player):
    if depth == 0 or board.is_game_over():
        return board.evaluate(), -1

    best_move = -1
    if maximizing_player:
        max_eval = -math.inf
        for pit in range(7, 13):
            if board.board[pit] == 0: continue
            new_board, extra = board.move(pit)
            if not new_board: continue
            eval_score, _ = alphabeta(
                new_board, depth - (0 if extra else 1),
                alpha, beta, True if extra else False
            )
            if eval_score > max_eval:
                max_eval, best_move = eval_score, pit
            alpha = max(alpha, eval_score)
            if beta <= alpha: break
        return max_eval, best_move
    else:
        min_eval = math.inf
        for pit in range(0, 6):
            if board.board[pit] == 0: continue
            new_board, extra = board.move(pit)
            if not new_board: continue
            eval_score, _ = alphabeta(
                new_board, depth - (0 if extra else 1),
                alpha, beta, False if extra else True
            )
            if eval_score < min_eval:
                min_eval, best_move = eval_score, pit
            beta = min(beta, eval_score)
            if beta <= alpha: break
        return min_eval, best_move


def counter_training():
    console.print(Panel("🧠 [bold magenta]Congklak Counter AI v2 – Training Mode[/]\n"
                        "Main melawan AI sambil melihat saran langkah terbaik dari analis strategis.",
                        border_style="bright_yellow"))
    depth = int(console.input("[bold cyan]Masukkan kedalaman analisis AI (4=Easy, 6=Medium, 8=Hard): [/bold cyan]"))
    game = MancalaBoard()
    current = 0 

    while not game.is_game_over():
        console.print(Panel(f"[white]Board:[/] {game.board}", border_style="cyan"))

        if current == 0:
            results = []
            for pit in range(0, 6):
                if game.board[pit] == 0: continue
                new_board, extra = game.move(pit)
                if not new_board: continue
                ai_eval, _ = alphabeta(new_board, depth, -math.inf, math.inf, True)
                results.append((pit+1, ai_eval))

            if results:
                best_move = sorted(results, key=lambda x: x[1])[0]
                console.print(Panel(
                    f"🎯 [green]Saran langkah terbaikmu:[/] Lubang [yellow]{best_move[0]}[/] "
                    f"(Nilai heuristik AI jika kamu main itu: {best_move[1]:.2f})",
                    border_style="bright_green"
                ))

            move = console.input("[yellow bold]Pilih lubangmu (1–6): [/] ")
            if not move.isdigit(): continue
            move = int(move)
            pit_index = move - 1
            if move < 1 or move > 6 or game.board[pit_index] == 0:
                console.print("[red]❌ Lubang tidak valid. Pilih lagi.[/]")
                continue
            new_board, extra = game.move(pit_index)
            game = new_board
            if not extra:
                current = 1

        else:
            console.print("[bold cyan]🤖 AI berpikir...[/]")
            _, ai_move = alphabeta(game, depth, -math.inf, math.inf, True)
            console.print(f"[bold red]AI memilih lubang {13 - ai_move}![/]")
            new_board, extra = game.move(ai_move)
            game = new_board
            if not extra:
                current = 0

    game.collect_remaining()
    ai_score, player_score = game.board[13], game.board[6]
    console.print(Panel(
        f"[yellow]Skor Kamu:[/] {player_score} | [red]Skor AI:[/] {ai_score}",
        title="🏁 GAME OVER 🏁", border_style="bright_green"
    ))
    if ai_score > player_score:
        console.print("[red bold]🤖 AI Menang![/]")
    elif ai_score < player_score:
        console.print("[green bold]🎉 Kamu Menang![/]")
    else:
        console.print("[cyan bold]🤝 Seri![/]")


if __name__ == "__main__":
    counter_training()
