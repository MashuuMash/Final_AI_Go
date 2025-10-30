import yaml
from src.game import Game
from src.pygameUI import PygameUI

if __name__ == '__main__':

    config = None
    with open('config.yaml', 'r') as f:
        try:
            config = yaml.safe_load(f)
        except yaml.YAMLError as e:
            print(f'Error: {e}')

    if config is not None:
        game_logic = Game(config) 
        game_ui_instance = PygameUI(game_logic) 
        game_ui_instance.run()