## Artificial Intelligence Final Project: Go Game (9x9)
This repository contains the source code and resources for the Task 2: Adversarial Search component of the Artificial Intelligence Final Project. It features a complete implementation of the board game Go on a 9x9 grid, played between a human user and an intelligent computer agent.

## Project Description
The project demonstrates the application of fundamental AI concepts in game theory and adversarial search. The core of the AI agent is built upon the Minimax algorithm optimized with Alpha-Beta Pruning.
Key features include:
    - Adversarial Search: Implementation of Minimax with a configurable search depth (default L=2) to balance decision quality and computational performance.
    - Heuristic Evaluation: A custom heuristic function that evaluates board states based on material advantage (territory + captured stones) and tactical positioning (liberties and influence).
    - Game Rules: Full compliance with standard Go rules, including complex scenarios such as Ko and Suicide moves.
    - Graphical User Interface (GUI): A polished, user-friendly interface built with pygame, featuring a "Cultivation" theme, sound effects, and move visualization.
    - Performance Analysis: Scripts to measure and visualize the efficiency of the algorithm across different search depths.

## Download resource
    pip install pygame numpy PyYAML

## How to Run 
    python main.py

