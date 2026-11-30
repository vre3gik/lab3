import unittest

from game import Game, MoveError


class GameTests(unittest.TestCase):
    def play(self, *cells: int) -> Game:
        game = Game()
        for cell in cells:
            game.play(cell)
        return game

    def test_turn_order(self):
        game = self.play(0, 4)
        self.assertEqual((game.board[0], game.board[4], game.turn),
                         ("X", "O", "X"))

    def test_winning_lines(self):
        cases = (
            (0, 3, 1, 4, 2), (3, 0, 4, 1, 5), (6, 0, 7, 1, 8),
            (0, 1, 3, 2, 6), (1, 0, 4, 2, 7), (2, 0, 5, 1, 8),
            (0, 1, 4, 2, 8), (2, 0, 4, 1, 6),
        )
        for sequence in cases:
            with self.subTest(sequence=sequence):
                game = self.play(*sequence)
                self.assertEqual(game.winning_line, sequence[::2])
                self.assertEqual(game.winner, "X")
                self.assertTrue(game.finished)

    def test_o_can_win(self):
        game = self.play(0, 3, 1, 4, 8, 5)
        self.assertEqual(game.winner, "O")

    def test_draw(self):
        game = self.play(0, 1, 2, 4, 3, 5, 7, 6, 8)
        self.assertTrue(game.finished)
        self.assertEqual(game.winner, "")

    def test_win_on_last_move_has_priority_over_draw(self):
        game = self.play(0, 1, 2, 3, 4, 5, 7, 6, 8)
        self.assertEqual(game.moves, 9)
        self.assertEqual(game.winner, "X")

    def test_occupied_cell_preserves_state(self):
        game = self.play(4)
        with self.assertRaisesRegex(MoveError, "Клетка занята"):
            game.play(4)
        self.assertEqual((game.board[4], game.turn, game.moves), ("X", "O", 1))

    def test_invalid_index_preserves_state(self):
        game = Game()
        for cell in (-1, 9, "1", True):
            with self.subTest(cell=cell), self.assertRaises(MoveError):
                game.play(cell)
        self.assertEqual(
            (game.moves, game.turn, game.board), (0, "X", [""] * 9),
        )

    def test_move_after_finish_is_rejected(self):
        for game in (self.play(0, 3, 1, 4, 2),
                     self.play(0, 1, 2, 4, 3, 5, 7, 6, 8)):
            board = game.board.copy()
            with self.assertRaisesRegex(MoveError, "Партия уже завершена"):
                game.play(8)
            self.assertEqual(game.board, board)

    def test_new_instance_starts_an_independent_game(self):
        old = self.play(0)
        new = Game()
        self.assertEqual((new.board, new.turn), ([""] * 9, "X"))
        self.assertEqual(old.board[0], "X")


if __name__ == "__main__":
    unittest.main()
