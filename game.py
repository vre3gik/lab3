from dataclasses import dataclass, field

WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)


class MoveError(ValueError):
    pass


@dataclass
class Game:
    board: list[str] = field(default_factory=lambda: [""] * 9, init=False)
    turn: str = field(default="X", init=False)
    winner: str = field(default="", init=False)
    winning_line: tuple[int, ...] = field(default=(), init=False)
    moves: int = field(default=0, init=False)

    @property
    def finished(self) -> bool:
        return bool(self.winner) or self.moves == len(self.board)

    def play(self, cell: int) -> None:
        if self.finished:
            raise MoveError("Партия уже завершена.")
        if type(cell) is not int or not 0 <= cell < len(self.board):
            raise MoveError("Такой клетки нет.")
        if self.board[cell]:
            raise MoveError("Клетка занята.")

        self.board[cell] = self.turn
        self.moves += 1
        for line in WIN_LINES:
            if cell in line and all(self.board[i] == self.turn for i in line):
                self.winner = self.turn
                self.winning_line = line
                return

        if not self.finished:
            self.turn = "O" if self.turn == "X" else "X"
