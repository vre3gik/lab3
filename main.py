import logging
import tkinter as tk
from tkinter import messagebox, ttk

from game import Game, MoveError

MIN_WIDTH, MIN_HEIGHT = 400, 420
RULES = (
    "X ходит первым. Игроки по очереди выбирают свободную клетку.\n\n"
    "Три своих знака в строке, столбце или диагонали дают победу.\n\n"
    "Если поле заполнено, а победителя нет, объявляется ничья."
)


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.game = Game()
        self.status = tk.StringVar(root)

        root.title("Крестики-нолики")
        root.minsize(MIN_WIDTH, MIN_HEIGHT)
        root.geometry("560x590")
        root.report_callback_exception = self.report_error
        self.create_menu()

        frame = ttk.Frame(root, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(
            frame, textvariable=self.status, anchor="center",
            font=("Segoe UI", 14, "bold"),
        ).pack(fill="x", pady=(0, 12))

        board = ttk.Frame(frame)
        board.pack(expand=True, fill="both")
        for i in range(3):
            board.rowconfigure(i, weight=1, uniform="board")
            board.columnconfigure(i, weight=1, uniform="board")

        self.cells = []
        for i in range(9):
            row, column = divmod(i, 3)
            button = tk.Button(
                board, font=("Segoe UI", 26, "bold"), background="#ffffff",
                disabledforeground="#17243b", command=lambda i=i: self.move(i),
            )
            button.grid(row=row, column=column, sticky="nsew", padx=3, pady=3)
            self.cells.append(button)

        ttk.Button(frame, text="Новая партия", command=self.new_game).pack(
            pady=(12, 0),
        )
        root.bind("<Control-n>", lambda event: self.new_game())
        root.bind("<F1>", lambda event: self.show_rules())
        self.refresh()

    def create_menu(self) -> None:
        menu = tk.Menu(self.root)
        game_menu = tk.Menu(menu, tearoff=False)
        game_menu.add_command(label="Новая партия", accelerator="Ctrl+N",
                              command=self.new_game)
        game_menu.add_separator()
        game_menu.add_command(label="Выход", command=self.root.destroy)
        menu.add_cascade(label="Игра", menu=game_menu)
        view = tk.Menu(menu, tearoff=False)
        view.add_command(label="Размер окна…", command=self.resize_dialog)
        menu.add_cascade(label="Вид", menu=view)
        help_menu = tk.Menu(menu, tearoff=False)
        help_menu.add_command(label="Правила", accelerator="F1",
                              command=self.show_rules)
        menu.add_cascade(label="Справка", menu=help_menu)
        self.root.configure(menu=menu)

    def new_game(self) -> None:
        self.game = Game()
        self.refresh()

    def move(self, cell: int) -> None:
        try:
            self.game.play(cell)
        except MoveError as error:
            if not self.game.finished:
                self.status.set(f"{error} Ход игрока {self.game.turn}")
            return
        self.refresh()

    def refresh(self) -> None:
        state = "disabled" if self.game.finished else "normal"
        for i, button in enumerate(self.cells):
            mark = self.game.board[i]
            color = "#d3efd9" if i in self.game.winning_line else "#fff"
            button.configure(
                text=mark, state=state,
                foreground="#174ea6" if mark == "X" else "#9c3226",
                background=color,
            )

        if self.game.winner:
            self.status.set(f"Игрок {self.game.winner} победил!")
        elif self.game.finished:
            self.status.set("Ничья")
        else:
            self.status.set(f"Ход игрока {self.game.turn}")

    def resize_dialog(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Размер окна")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        frame = ttk.Frame(dialog, padding=16)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)

        max_w = self.root.winfo_screenwidth()
        max_h = self.root.winfo_screenheight()
        ttk.Label(
            frame,
            text=f"От {MIN_WIDTH} × {MIN_HEIGHT} до {max_w} × {max_h} пикс.",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        width = tk.StringVar(dialog, str(self.root.winfo_width()))
        height = tk.StringVar(dialog, str(self.root.winfo_height()))
        for row, (label, var) in enumerate(
                (("Ширина (пикс.)", width), ("Высота (пикс.)", height)), start=1,
        ):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w")
            entry = ttk.Entry(frame, textvariable=var, width=12)
            entry.grid(row=row, column=1, padx=(12, 0), pady=4, sticky="ew")
            if row == 1:
                first_entry = entry

        feedback = tk.StringVar(dialog)
        ttk.Label(
            frame, textvariable=feedback, foreground="#a02222", wraplength=290,
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(5, 8))

        def apply() -> None:
            try:
                w, h = int(width.get()), int(height.get())
            except ValueError:
                feedback.set("Введите целые числа.")
                return
            if not (MIN_WIDTH <= w <= max_w and MIN_HEIGHT <= h <= max_h):
                feedback.set("Размеры должны быть в указанном диапазоне.")
                return
            try:
                self.root.geometry(f"{w}x{h}")
            except tk.TclError:
                feedback.set("Не удалось изменить размер окна.")
                return
            dialog.destroy()

        ttk.Button(frame, text="Применить", command=apply).grid(
            row=4, column=0, sticky="ew", padx=(0, 8),
        )
        ttk.Button(frame, text="Отмена", command=dialog.destroy).grid(
            row=4, column=1, sticky="ew",
        )
        dialog.bind("<Return>", lambda event: apply())
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        dialog.wait_visibility()
        dialog.grab_set()
        first_entry.focus_set()
        first_entry.select_range(0, "end")

    def show_rules(self) -> None:
        messagebox.showinfo("Правила игры", RULES, parent=self.root)

    def report_error(self, kind, value, trace) -> None:
        logging.error("Ошибка приложения", exc_info=(kind, value, trace))
        messagebox.showerror(
            "Ошибка", "Не удалось выполнить действие.", parent=self.root,
        )


def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
