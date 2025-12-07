import time
import matplotlib.pyplot as plt
import numpy as np
from src.game import Game
from src.minimax import Minimax_Al
from src.utils import Stone

def run_full_analysis():
    config = {
        'board_size': 9,
        'rule': 'chinese',
        'enable_self_destruct': False,
        'black_stone': 'b',
        'white_stone': 'w'
    }
    game = Game(config)
    
    ai_L1 = Minimax_Al(depth=1)
    ai_L2 = Minimax_Al(depth=2)
    ai_L3 = Minimax_Al(depth=3) 
    
    moves_idx = []
    times_L1, times_L2, times_L3 = [], [], []
    nodes_L1, nodes_L2, nodes_L3 = [], [], []
    
    print(f"{'Move':<5} | {'L1 Move':<10} {'L2 Move':<10} {'L3 Move':<10} | {'Decision Diff?'}")
    print("-" * 70)

    current_stone = Stone.BLACK
    
    MAX_MOVES = 15
    
    for i in range(1, MAX_MOVES + 1):
        moves_idx.append(i)
        
        start = time.time()
        move_1 = ai_L1.get_best_move(game, current_stone)
        t1 = time.time() - start
        n1 = ai_L1.nodes_visited
        
        start = time.time()
        move_2 = ai_L2.get_best_move(game, current_stone)
        t2 = time.time() - start
        n2 = ai_L2.nodes_visited
        
        print(f"...Running L3 for step {i}...")
        start = time.time()
        move_3 = ai_L3.get_best_move(game, current_stone)
        t3 = time.time() - start
        n3 = ai_L3.nodes_visited
        
        times_L1.append(t1); nodes_L1.append(n1)
        times_L2.append(t2); nodes_L2.append(n2)
        times_L3.append(t3); nodes_L3.append(n3)
        
        m1_s = str(move_1) if move_1 else "Pass"
        m2_s = str(move_2) if move_2 else "Pass"
        m3_s = str(move_3) if move_3 else "Pass"
        
        diff = ""
        if move_1 == move_2 == move_3:
            diff = "CONSENSUS"
        elif move_2 == move_3 and move_1 != move_2:
            diff = "L1 SUBOPTIMAL & L2 FASTER THAN L3 ON A CONSENSUS MOVE"
        elif move_1 == move_2 and move_3 != move_2:
            diff = "L3 INSIGHT"
        else:
            diff = "DIVERGENCE"

        print(f"{i:<5} | {m1_s:<10} {m2_s:<10} {m3_s:<10} | {t1:<6.4f}s {t2:<6.4f}s {t3:<6.4f}s | {diff}")

        chosen = move_3 if move_3 else (move_2 if move_2 else move_1)
        if chosen:
            if current_stone == Stone.BLACK: game.place_black(*chosen)
            else: game.place_white(*chosen)
            current_stone = Stone.WHITE if current_stone == Stone.BLACK else Stone.BLACK
        else:
            break

    plot_charts(moves_idx, times_L1, times_L2, times_L3, nodes_L1, nodes_L2, nodes_L3)

def plot_charts(moves, t1, t2, t3, n1, n2, n3):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1.plot(moves, t1, marker='o', label='L=1')
    ax1.plot(moves, t2, marker='s', label='L=2')
    ax1.plot(moves, t3, marker='^', label='L=3', color='red', linestyle='--')
    ax1.set_title('Execution Time (Seconds)')
    ax1.set_xlabel('Step')
    ax1.set_ylabel('Second')
    ax1.set_yscale('log')
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    ax2.bar(moves, n3, label='L=3 Nodes', color='#ff9999')
    ax2.bar(moves, n2, label='L=2 Nodes', color='#66b3ff')
    
    ax2.set_title('Computational Cost (Nodes Visited)')
    ax2.set_xlabel('Step')
    ax2.set_ylabel('Number of nodes')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('test_result/performance_comparison.png')
    print("\nData chart created: 'performance_comparison.png'")
    plt.show()

if __name__ == "__main__":
    run_full_analysis()