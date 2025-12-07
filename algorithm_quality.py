import time
import matplotlib.pyplot as plt
import numpy as np
from src.game import Game
from src.minimax import Minimax_Al
from src.utils import Stone

def run_health_check():
    # Setup Game
    config = {'board_size': 9, 'rule': 'chinese', 'enable_self_destruct': False, 'black_stone': 'b', 'white_stone': 'w'}
    game = Game(config)
    
    # Chúng ta sẽ so sánh L2 và L3 (L1 quá đơn giản, không cắt tỉa nhiều)
    ai_L2 = Minimax_Al(depth=2)
    ai_L3 = Minimax_Al(depth=3) 
    
    # Data Storage
    moves_idx = []
    pruning_L2, pruning_L3 = [], []
    nps_L2, nps_L3 = [], []
    
    print(f"{'Move':<5} | {'Depth':<6} | {'Nodes':<10} | {'Pruned':<10} | {'Time(s)':<10} | {'NPS':<10}")
    print("-" * 70)

    current_stone = Stone.BLACK
    MAX_MOVES = 15
    
    for i in range(1, MAX_MOVES + 1):
        moves_idx.append(i)
        
        start = time.time()
        move_2 = ai_L2.get_best_move(game, current_stone)
        t2 = time.time() - start
        if t2 == 0: t2 = 0.001
        
        p2 = ai_L2.pruning_count
        nps2 = ai_L2.nodes_visited / t2
        
        print(f"... Benchmarking L3 (Move {i})...")
        start = time.time()
        move_3 = ai_L3.get_best_move(game, current_stone)
        t3 = time.time() - start
        if t3 == 0: t3 = 0.001
        
        p3 = ai_L3.pruning_count
        nps3 = ai_L3.nodes_visited / t3
        
        pruning_L2.append(p2); nps_L2.append(nps2)
        pruning_L3.append(p3); nps_L3.append(nps3)
        
        print(f"{i:<5} | {'L2':<6} | {ai_L2.nodes_visited:<10} | {p2:<10} | {t2:<10.4f} | {int(nps2):<10}")
        print(f"{i:<5} | {'L3':<6} | {ai_L3.nodes_visited:<10} | {p3:<10} | {t3:<10.4f} | {int(nps3):<10}")
        print("-" * 70)

        chosen = move_3 if move_3 else move_2
        if chosen:
            if current_stone == Stone.BLACK: game.place_black(*chosen)
            else: game.place_white(*chosen)
            current_stone = Stone.WHITE if current_stone == Stone.BLACK else Stone.BLACK
        else:
            break

    plot_health_charts(moves_idx, pruning_L2, pruning_L3, nps_L2, nps_L3)

def plot_health_charts(moves, p2, p3, nps2, nps3):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    width = 0.35
    x = np.arange(len(moves))
    
    ax1.bar(x - width/2, p2, width, label='L=2 Pruned Branches', color='#88c999')
    ax1.bar(x + width/2, p3, width, label='L=3 Pruned Branches', color='#ff9999')
    
    ax1.set_title('Alpha-Beta Pruning Efficiency', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Move Number', fontsize=12)
    ax1.set_ylabel('Number of Pruned Branches (Log Scale)', fontsize=12)
    ax1.set_yscale('log') # Dùng Log vì L3 cắt tỉa gấp ngàn lần L2
    ax1.set_xticks(x)
    ax1.set_xticklabels(moves)
    ax1.grid(True, axis='y', linestyle='--', alpha=0.5)
    ax1.legend()
    
    ax2.plot(moves, nps2, marker='s', label='L=2 Speed', linewidth=2, color='#3498db')
    ax2.plot(moves, nps3, marker='^', label='L=3 Speed', linewidth=2, color='#e74c3c')
    
    ax2.set_title('Processing Speed', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Move Number', fontsize=12)
    ax2.set_ylabel('Nodes Per Second (NPS)', fontsize=12)
    ax2.grid(True, linestyle='--', alpha=0.5)
    ax2.legend()
    
    # Add annotations
    avg_nps2 = sum(nps2)/len(nps2)
    ax2.axhline(y=avg_nps2, color='#3498db', linestyle=':', label=f'Avg L2: {int(avg_nps2)}')
    
    plt.tight_layout()
    plt.savefig('test_result/algorithmic_quality.png')
    print("\nData Chart created: 'algorithmic_quality.png'")
    plt.show()

if __name__ == "__main__":
    run_health_check()