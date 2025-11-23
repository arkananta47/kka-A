import math
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress

console = Console()

class MancalaBoard:
    def __init__(self, board=None):
        if board:
            self.board = board[:]
        else:
            self.board = [4]*6 + [0] + [4]*6 + [0]

    # 🪶 Fungsi ubah angka jadi layout 2x2 biji
    def stones_visual(self, count):
        if count == 0:
            return " " * 3 + "[dim]-[/]"
        symbol = "⚪"
        if count <= 2:
            return " ".join([symbol] * count)
        elif count <= 4:
            top = " ".join([symbol] * min(2, count))
            bottom = " ".join([symbol] * max(0, count - 2))
            return f"{top}\n{bottom}"
        elif count <= 6:
            top = " ".join([symbol] * 3)
            bottom = " ".join([symbol] * (count - 3))
            return f"{top}\n{bottom}"
        else:
            # Kalau terlalu banyak, tampilkan angka biar rapi
            return f"{symbol}x{count}"

    def print_board(self):
        console.clear()

        # Buat grid dengan jarak antar lubang
        table = Table.grid(expand=True, padding=(1, 3))
        for _ in range(7):
            table.add_column(justify="center")

        # AI baris atas (kiri ke kanan terbalik)
        ai_row = [f"[bold red]{self.stones_visual(self.board[i])}[/]" for i in range(12, 6, -1)]
        player_row = [f"[bold yellow]{self.stones_visual(self.board[i])}[/]" for i in range(0, 6)]

        table.add_row(*ai_row)
        table.add_row(*player_row)

        store_panel = Panel.fit(
            f"[red bold]AI Store[/]: {self.stones_visual(self.board[13])}\n"
            f"[green bold]Your Store[/]: {self.stones_visual(self.board[6])}",
            border_style="bright_cyan",
            title="🏠 STORE",
            padding=(1, 3)
        )

        console.print(Panel(table, title="🎮 CONGKLAK AI v5 — Realistic Layout", border_style="magenta"))
        console.print(store_panel)

    def move(self, pit, animate=False, player_name=""):
        b = self.board
        stones = b[pit]
        if stones == 0:
            return False, False

        b[pit] = 0
        i = pit
        while stones > 0:
            i = (i + 1) % 14
            if pit <= 5 and i == 13: continue
            if pit >= 7 and i == 6: continue
            b[i] += 1
            stones -= 1

            if animate:
                console.clear()
                console.print(Panel(f"🎮 {player_name} Menyebarkan Batu...", border_style="magenta"))
                self.print_board()
                console.print(f"[cyan]💎 Batu tersisa: {stones}[/]")
                time.sleep(0.5)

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

        return extra_turn, True

    def is_game_over(self):
        if sum(self.board[0:6]) == 0 or sum(self.board[7:13]) == 0:
            self.collect_remaining()
            return True
        return False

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
        diff = (ai_store - player_store) * 3 + (ai_side - player_side) * 0.3
        return diff


# ==============================
# Alpha–Beta Pruning
# ==============================
def alphabeta(board, depth, alpha, beta, maximizing_player):
    if depth == 0 or board.is_game_over():
        return board.evaluate(), -1

    best_move = -1
    if maximizing_player:
        max_eval = -math.inf
        for pit in range(7, 13):
            if board.board[pit] == 0: continue
            new_board = MancalaBoard(board.board[:])
            extra_turn, valid = new_board.move(pit)
            if not valid: continue
            eval_score, _ = alphabeta(
                new_board,
                depth - (0 if extra_turn else 1),
                alpha, beta,
                True if extra_turn else False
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
            new_board = MancalaBoard(board.board[:])
            extra_turn, valid = new_board.move(pit)
            if not valid: continue
            eval_score, _ = alphabeta(
                new_board,
                depth - (0 if extra_turn else 1),
                alpha, beta,
                False if extra_turn else True
            )
            if eval_score < min_eval:
                min_eval, best_move = eval_score, pit
            beta = min(beta, eval_score)
            if beta <= alpha: break
        return min_eval, best_move


# ==============================
# Gameplay
# ==============================
def player_vs_ai():
    console.print(Panel("🎮 [bold magenta]Welcome to Congklak AI v5 – Realistic Layout[/] 🎮", style="bright_yellow"))
    depth = int(console.input("[bold cyan]Pilih level AI (4=Easy, 6=Medium, 8=Hard): [/bold cyan]"))
    game = MancalaBoard()
    game.print_board()

    while True:
        if game.is_game_over(): break

        # Player turn
        while True:
            if game.is_game_over(): break
            move = console.input("[yellow bold]Pilih lubangmu (1-6): [/] ")
            if not move.isdigit(): continue
            move = int(move)
            pit_index = move - 1
            if move < 1 or move > 6 or game.board[pit_index] == 0:
                console.print("[red]❌ Lubang tidak valid. Pilih lagi.[/]")
                continue
            extra, _ = game.move(pit_index, animate=True, player_name="PLAYER")
            game.print_board()
            if not extra: break
            console.print("[green]✨ Kamu dapat giliran lagi![/]")

        if game.is_game_over(): break

        # AI turn
        while True:
            if game.is_game_over(): break
            console.print("[bold cyan]🤖 AI sedang berpikir...[/]")

            with Progress() as progress:
                task = progress.add_task("[cyan]Menganalisis langkah terbaik...[/]", total=100)
                for i in range(100):
                    time.sleep(0.02)
                    progress.update(task, advance=1)

            _, ai_move = alphabeta(game, depth, -math.inf, math.inf, True)
            ai_human_index = 13 - ai_move
            console.print(f"[bold red]AI memilih lubang {ai_human_index}![/]")

            extra, _ = game.move(ai_move, animate=True, player_name="AI 🤖")
            game.print_board()
            if not extra: break
            console.print("[bold red]🤖 AI mendapat extra turn![/]")

    ai_score, player_score = game.board[13], game.board[6]
    console.print(Panel(
        f"[bold yellow]Your score:[/] {player_score} | [bold red]AI score:[/] {ai_score}",
        title="🏁 GAME OVER 🏁",
        border_style="bright_green"
    ))
    if ai_score > player_score:
        console.print("[red bold]🤖 AI WINS![/]")
    elif ai_score < player_score:
        console.print("[green bold]🎉 YOU WIN![/]")
    else:
        console.print("[cyan bold]🤝 DRAW![/]")


if __name__ == "__main__":
    player_vs_ai()
