from src.board import Board
from src.utils import Stone, make_2d_array
from src.group import Group, GroupManager
from src.exceptions import (
    SelfDestructException, KoException, InvalidInputException)

class Game(object):
    '''
    Manage the high level gameplay of Go
    '''
    def __init__(self, config):

        # 2D board
        self.board = Board(config)

        # dimension of the square board
        self.board_size = config['board_size']

        # group manager instance
        self.gm = GroupManager(self.board,
                               enable_self_destruct=config['enable_self_destruct'])
        
        # count the number of consecutive passes
        self.count_pass = 0

    def place_black(self, y, x):
        '''
        Place a black stone at coordinate (y, x)
        '''
        self._place_stone(Stone.BLACK, y, x)

    def place_white(self, y, x):
        '''
        Place a white stone at coordinate (y, x)
        '''
        self._place_stone(Stone.WHITE, y, x)

    def pass_turn(self):
        '''
        Pass this turn
        '''
        self.count_pass += 1

    def is_over(self):
        '''
        Check if the game is over (only if there are two consecutive passes)
        '''
        return self.count_pass >= 2
    
    def is_within_bounds(self, y, x):
        '''
        Check if the given coordinate is within the range of the board
        '''
        return self.board.is_within_bounds(y, x)

    def _place_stone(self, stone, y, x):
        '''
        Place a stone at (y, x), then resolve interactions due to the move.
        Throw an exception if self-destruct or ko rules are violated
        '''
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
        '''
        Return the number of captured black stones
        '''
        return self.gm._num_captured_stones[Stone.BLACK]

    @property
    def num_white_captured(self):
        '''
        Return the number of captured white stones
        '''
        return self.gm._num_captured_stones[Stone.WHITE]

    def render_board(self):
        '''
        Render the board
        '''
        self.board._render()

    def get_scores(self):
        '''
        Return the score of black and white.
        Scoring is counted based on territorial rules, with no interpolation of dead/alive groups.
        An area is a territory for a player if any area within that territory can only reach
        stones of of that player.
        '''
        scores = {Stone.BLACK: 0,
                  Stone.WHITE: 0
                 }
        traversed = make_2d_array(self.board_size, self.board_size,
                                  default=lambda: False)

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
                        if stone != this_stone:
                            is_neutral = True                
                    if not traversed[ly][lx]:
                        if this_stone == Stone.EMPTY:
                            count += 1
                            search.append((ly, lx))
                    traversed[ly][lx] = True

            if is_neutral:
                return 0, Stone.EMPTY
            return count, stone

        for y in range(self.board_size):
            for x in range(self.board_size):
                if not traversed[y][x] and self.board[y, x] == Stone.EMPTY:
                    score, stone = traverse(y, x)
                    if stone is not None and stone != Stone.EMPTY:
                        scores[stone] += score

        scores[Stone.BLACK] -= self.num_black_captured
        scores[Stone.WHITE] -= self.num_white_captured
        return scores