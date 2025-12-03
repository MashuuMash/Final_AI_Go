from src.board import Board
from src.utils import Stone, make_2d_array
from src.group import Group, GroupManager
import copy
from src.exceptions import (
    SelfDestructException, KoException, InvalidInputException)

class Game(object):
    def __init__(self, config):
        self.board = Board(config)
        self.board_size = config['board_size']
        self.rule = config.get('rule', 'chinese') 
        
        self.gm = GroupManager(self.board, enable_self_destruct=config['enable_self_destruct'])
        self.count_pass = 0
        self.history = []

    def place_black(self, y, x):
        self.place_stone(Stone.BLACK, y, x)

    def place_white(self, y, x):
        self.place_stone(Stone.WHITE, y, x)

    def pass_turn(self):
        self.count_pass += 1

    def is_over(self):
        return self.count_pass >= 2
    
    def is_within_bounds(self, y, x):
        return self.board.is_within_bounds(y, x)

    def place_stone(self, stone, y, x):
        if self.board[y, x] != Stone.EMPTY:
            raise InvalidInputException("Invalid Move: Position occupied")

        self.save_state()

        if stone == Stone.EMPTY:
            return
        self.board.place_stone(stone, y, x)

        try:
            self.gm.resolve_board(y, x)
        except SelfDestructException as e:
            self.board.remove_stone(y, x)
            raise e
        except KoException as e:
            self.board.remove_stone(y, x)
            raise e
            
        self.count_pass = 0
        self.gm.update_state()

    @property
    def num_black_captured(self):
        return self.gm._num_captured_stones[Stone.BLACK]

    @property
    def num_white_captured(self):
        return self.gm._num_captured_stones[Stone.WHITE]

    def render_board(self):
        self.board._render()

    def get_scores(self):
        scores = {Stone.BLACK: 0, Stone.WHITE: 0}
        traversed = make_2d_array(self.board_size, self.board_size, default=lambda: False)

        def traverse(y, x):
            traversed[y][x] = True
            search = [(y, x)]
            stone = None
            count = 1
            is_neutral = False
            while search:
                y, x = search.pop()
                for ly, lx in self.board.get_liberty_coords(y, x):
                    this_stone = self.board[ly, lx]
                    if this_stone != Stone.EMPTY:
                        stone = stone or this_stone
                        if stone != this_stone: is_neutral = True                
                    if not traversed[ly][lx]:
                        if this_stone == Stone.EMPTY:
                            count += 1
                            search.append((ly, lx))
                    traversed[ly][lx] = True
            if is_neutral: return 0, Stone.EMPTY
            return count, stone

        for y in range(self.board_size):
            for x in range(self.board_size):
                if not traversed[y][x] and self.board[y, x] == Stone.EMPTY:
                    score, stone = traverse(y, x)
                    if stone is not None and stone != Stone.EMPTY:
                        scores[stone] += score

        if self.rule == 'chinese':
            import numpy as np
            scores[Stone.BLACK] += np.sum(self.board == Stone.BLACK)
            scores[Stone.WHITE] += np.sum(self.board == Stone.WHITE)
        else:
            scores[Stone.BLACK] -= self.num_black_captured
            scores[Stone.WHITE] -= self.num_white_captured
            
        return scores
    
    def save_state(self):
        current_history = self.history
        self.history = [] 
        state_copy = copy.deepcopy(self)

        self.history = current_history
        self.history.append(state_copy)

    def undo(self):
        if len(self.history) > 0:
            prev_state = self.history.pop()
            self.board = prev_state.board
            self.gm = prev_state.gm
            self.count_pass = prev_state.count_pass
            self.gm.board = self.board 
            return True
        return False
    
    def copy(self):
        return copy.deepcopy(self)