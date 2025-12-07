import random
from src.utils import Stone
import numpy as np

class Minimax_Al:
    def __init__(self, depth=2):
        self.depth = depth
        self.my_stone = None
        self.nodes_visited = 0
        self.pruning_count = 0

    def get_best_move(self, game, current_stone):
        self.my_stone = current_stone
        best_score = float('-inf')
        best_move = None
        self.nodes_visited = 0
        self.pruning_count = 0
        alpha = float('-inf')
        
        valid_moves = self.get_valid_moves(game)
        
        if not valid_moves:
            return None

        random.shuffle(valid_moves)

        for move in valid_moves:
            sim_game = game.copy()
            try:
                if current_stone == Stone.BLACK:
                    sim_game.place_black(move[0], move[1])
                else:
                    sim_game.place_white(move[0], move[1])
                
                score = self.minimax(sim_game, self.depth - 1, alpha, float('inf'), False)

                if score > best_score:
                    best_score = score
                    best_move = move
                
                alpha = max(alpha, score)
                
            except Exception:
                continue
        
        return best_move
    
    def minimax(self, game, depth, alpha, beta, is_maximizing):
        self.nodes_visited += 1
        
        if depth == 0 or game.is_over():
            return self.heuristic(game)

        valid_moves = self.get_valid_moves(game)
        if not valid_moves:
            return self.heuristic(game)  
        
        current_turn = self.my_stone if is_maximizing else (1 if self.my_stone == 2 else 2)

        if is_maximizing:
            max_eval = float('-inf')
            for move in valid_moves:
                sim_game = game.copy()
                try:
                    if current_turn == Stone.BLACK: sim_game.place_black(move[0], move[1])
                    else: sim_game.place_white(move[0], move[1])
                    
                    eval = self.minimax(sim_game, depth - 1, alpha, beta, False)
                    max_eval = max(max_eval, eval)
                    alpha = max(alpha, eval)
                    if beta <= alpha: 
                        self.pruning_count += 1
                        break 
                except: continue
            return max_eval
        else:
            min_eval = float('inf')
            for move in valid_moves:
                sim_game = game.copy()
                try:
                    if current_turn == Stone.BLACK: sim_game.place_black(move[0], move[1])
                    else: sim_game.place_white(move[0], move[1])
                    
                    eval = self.minimax(sim_game, depth - 1, alpha, beta, True)
                    min_eval = min(min_eval, eval)
                    beta = min(beta, eval)
                    if beta <= alpha: 
                        self.pruning_count += 1
                        break 
                except: continue
            return min_eval

    def heuristic(self, game):
        my_stones = 0
        opp_stones = 0
        
        aggression_score = 0 

        size = game.board_size
        for y in range(size):
            for x in range(size):
                stone = game.board[y, x]
                if stone == self.my_stone:
                    my_stones += 1
                elif stone != Stone.EMPTY:
                    opp_stones += 1
                    liberties = len(game.board.get_liberty_coords(y, x))
                    if liberties <= 2: 
                        aggression_score += (3 - liberties) * 2 

        score = (my_stones - opp_stones) * 10 + aggression_score
        return score

    def get_valid_moves(self, game):
        stones_count = np.count_nonzero(game.board != Stone.EMPTY)
        if stones_count == 0:
            center = game.board_size // 2
            return [(center, center)]

        valid_moves = set()
        size = game.board_size
        for y in range(size):
            for x in range(size):
                if game.board[y, x] != Stone.EMPTY:
                    neighbors = [
                        (y-1, x), (y+1, x), (y, x-1), (y, x+1),
                        (y-1, x-1), (y-1, x+1), (y+1, x-1), (y+1, x+1)
                    ]
                    
                    for ny, nx in neighbors:
                        if 0 <= ny < size and 0 <= nx < size:
                            if game.board[ny, nx] == Stone.EMPTY:
                                valid_moves.add((ny, nx))
        
        if len(valid_moves) == 0:
            for y in range(size):
                for x in range(size):
                    if game.board[y, x] == Stone.EMPTY:
                        return [(y, x)]

        return list(valid_moves)