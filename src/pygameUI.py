import pygame
import sys
import threading
from enum import Enum
from src.utils import Stone, get_opposite_stone
from src.exceptions import SelfDestructException, KoException, InvalidInputException
from src.game import Game
from src.minimax import Minimax_Al

class Theme:
    BG_MAIN = (50, 50, 50)
    BG_PANEL = (30, 30, 40) 
    BOARD_BG = (220, 190, 140)
    
    TEXT_PRIMARY = (240, 240, 240)
    TEXT_SECONDARY = (200, 200, 200)
    HIGHLIGHT = (255, 215, 0)
    ERROR = (220, 80, 80)
    
    BUTTON_NORMAL = (70, 70, 80)
    BUTTON_HOVER = (100, 100, 120)
    BUTTON_SELECTED = (70, 130, 180)
    BUTTON_TEXT = (255, 255, 255)
    FONT_NAME = 'Segoe UI'

class GameState(Enum):
    MENU = 1
    SETUP = 2
    PLAYING = 3
    GAME_OVER = 4
    AI_THINKING = 5

class PygameUI:
    def __init__(self, initial_game_config):
        pygame.init()
        self.default_config = initial_game_config
        self.game = None
        self.setup_size = 9
        self.setup_mode = 'pvp'
        self.setup_rule = ''

        self.WINDOW_WIDTH = 1280
        self.WINDOW_HEIGHT = 720
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption("AI Go - Final Project")

        self.init_fonts()
        self.state = GameState.MENU
        self.images = {}

        bg_path = "assets/background2.png"
        bg_raw = pygame.image.load(bg_path).convert()
        self.images['background'] = pygame.transform.scale(bg_raw, (self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        
        pygame.mixer.init()
        bgm_path = "assets/background_music.mp3"
        pygame.mixer.music.load(bgm_path)
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
        
        self.sfx = {}
        self.sfx['black'] = pygame.mixer.Sound("assets/place_black.mp3") 
        self.sfx['white'] = pygame.mixer.Sound("assets/place_white.mp3")

        self.sfx['black'].set_volume(0.8)
        self.sfx['white'].set_volume(0.8)

        self.ai_player = None
        self.notif_text = ""
        self.notif_timer = 0

    def init_fonts(self):
        try:
            self.font_title = pygame.font.SysFont(Theme.FONT_NAME, 60, bold=True)
            self.font_large = pygame.font.SysFont(Theme.FONT_NAME, 32)
            self.font_normal = pygame.font.SysFont(Theme.FONT_NAME, 24)
            self.font_small = pygame.font.SysFont(Theme.FONT_NAME, 18)
        except:
            self.font_title = pygame.font.SysFont('Arial', 60, bold=True)
    
    def init_game_assets(self):
        self.BOARD_DRAW_SIZE = 640 
        self.MARGIN = 35
        self.game_board_y = (self.WINDOW_HEIGHT - self.BOARD_DRAW_SIZE) // 2
        self.game_board_x = 100
        
        self.info_panel_x = self.game_board_x + self.BOARD_DRAW_SIZE + 20
        self.INFO_PANEL_WIDTH = 300

        self.CELL_SIZE = (self.BOARD_DRAW_SIZE - 2 * self.MARGIN) / (self.game.board_size - 1)

        try:
            wood = pygame.transform.scale(pygame.image.load("assets/board.png"), (self.BOARD_DRAW_SIZE, self.BOARD_DRAW_SIZE))
            self.images['board_bg'] = wood
            
            s_size = int(self.CELL_SIZE * 0.95)
            self.images['black'] = pygame.transform.scale(pygame.image.load("assets/black_test.png"), (s_size, s_size))
            self.images['white'] = pygame.transform.scale(pygame.image.load("assets/white_test.png"), (s_size, s_size))
            
            ui_s = 60
            self.images['black_ui'] = pygame.transform.scale(self.images['black'], (ui_s, ui_s))
            self.images['white_ui'] = pygame.transform.scale(self.images['white'], (ui_s, ui_s))
            self.stone_offset = s_size // 2
        except Exception as e:
            print(f"Assets are not loading: {e}")

    def start_game(self):
        conf = self.default_config.copy()
        conf['board_size'] = self.setup_size
        conf['rule'] = self.setup_rule
        self.game = Game(conf)
        self.turn = Stone.BLACK
        self.last_move = None
        self.winner_text = ""
        self.notif_text = ""
        
        self._init_game_assets()
        
        if self.setup_mode == 'pve':
            self.ai_player = Minimax_Al(depth=2)
            self.ai_stone = Stone.WHITE
        else:
            self.ai_player = None

        cx = self.info_panel_x + self.INFO_PANEL_WIDTH // 2
        base_y = self.WINDOW_HEIGHT - 240
        
        self.btn_undo = pygame.Rect(0, 0, 100, 45)
        self.btn_undo.center = (cx - 60, base_y)
        
        self.btn_pass = pygame.Rect(0, 0, 100, 45)
        self.btn_pass.center = (cx + 60, base_y)
        
        self.btn_stop = pygame.Rect(0, 0, 220, 45)
        self.btn_stop.center = (cx, base_y + 60)
        
        self.btn_menu = pygame.Rect(0, 0, 220, 45)
        self.btn_menu.center = (cx, base_y + 120)
        
        self.state = GameState.PLAYING

    def show_notification(self, text):
        self.notif_text = str(text)
        self.notif_timer = 90

    def handle_undo(self):
        try:
            if self.setup_mode == 'pve':
                if len(self.game.history) >= 2:
                    self.game.undo()
                    self.game.undo()
                    self.last_move = "Undo"
                    self.show_notification("Undoing last round...")
                else:
                    self.show_notification("Cannot undo further!")
            else:
                if self.game.undo():
                    self.last_move = "Undo"
                    self.turn = get_opposite_stone(self.turn)
                    self.show_notification("Undo successful")
                else:
                    self.show_notification("Nothing to undo!")
        except Exception as e:
            print(f"Undo Error: {e}")

    def handle_stop(self):
        self.state = GameState.GAME_OVER
        sc = self.game.get_scores()
        b_score = sc[Stone.BLACK]
        w_score = sc[Stone.WHITE]
        self.winner_text = f"B:{b_score} - W:{w_score}"

    def run_ai_move(self):
        move = self.ai_player.get_best_move(self.game, self.ai_stone)
        self.ai_move_result = move 

    def draw_button(self, rect, text, is_selected=False, hover_color=None, disabled=False):
        if disabled:
            s = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            s.fill((60, 60, 60, 200)) 
            self.screen.blit(s, rect.topleft)
            
            txt = self.font_normal.render(text, True, (150, 150, 150))
            self.screen.blit(txt, txt.get_rect(center=rect.center))
            return False

        pos = pygame.mouse.get_pos()
        hover = rect.collidepoint(pos)
        
        if is_selected: color = Theme.BUTTON_SELECTED
        elif hover: color = hover_color or Theme.BUTTON_HOVER
        else: color = Theme.BUTTON_NORMAL
        
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        if hover:
            pygame.draw.rect(self.screen, (220, 220, 220), rect, width=2, border_radius=8)
        
        txt = self.font_normal.render(text, True, Theme.BUTTON_TEXT)
        self.screen.blit(txt, txt.get_rect(center=rect.center))
        return hover and pygame.mouse.get_pressed()[0]

    def draw_text_centered(self, text, font, y, color):
        s = font.render(text, True, color)
        s_shadow = font.render(text, True, (0,0,0))
        self.screen.blit(s_shadow, s_shadow.get_rect(center=(self.WINDOW_WIDTH//2 + 2, y + 2)))
        self.screen.blit(s, s.get_rect(center=(self.WINDOW_WIDTH//2, y)))

    def draw_menu(self):
        if 'background' in self.images:
            self.screen.blit(self.images['background'], (0, 0))
        else:
            self.screen.fill(Theme.BG_MAIN)
            
        self.draw_text_centered("GO GAME", self.font_title, 200, Theme.HIGHLIGHT)
        r = pygame.Rect(0,0,220,60); r.center = (self.WINDOW_WIDTH//2, 350)
        if self.draw_button(r, "START GAME"): 
            self.state = GameState.SETUP
            pygame.time.wait(200)

        q = pygame.Rect(0,0,220,60); q.center = (self.WINDOW_WIDTH//2, 430)
        if self.draw_button(q, "QUIT", hover_color=Theme.ERROR): self.handle_exit_request()

    def draw_setup(self):
        if 'background' in self.images:
            self.screen.blit(self.images['background'], (0, 0))
            overlay = pygame.Surface((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
            overlay.set_alpha(150)
            overlay.fill((0,0,0))
            self.screen.blit(overlay, (0,0))
        else:
            self.screen.fill(Theme.BG_MAIN)
            
        cx = self.WINDOW_WIDTH // 2
        is_pve = (self.setup_mode == 'pve')
        if is_pve:
            self.setup_size = 9
            self.setup_rule = 'chinese'

        self.draw_text_centered("GAME SETUP", self.font_title, 60, Theme.HIGHLIGHT)

        # Size
        self.draw_text_centered("Board Size", self.font_large, 160, Theme.TEXT_SECONDARY)
        sizes = [9, 13, 19]
        for i, s in enumerate(sizes):
            r = pygame.Rect(0, 0, 100, 50)
            r.center = (cx + (i-1)*120, 220)
            if self.draw_button(r, f"{s}x{s}", self.setup_size == s, disabled=is_pve):
                self.setup_size = s

        self.draw_text_centered("Game Mode", self.font_large, 300, Theme.TEXT_SECONDARY)
        modes = [('Player vs Player', 'pvp'), ('Player vs Bot', 'pve')]
        for i, (label, val) in enumerate(modes):
            r = pygame.Rect(0, 0, 220, 50)
            r.center = (cx + (i-0.5)*240, 360)
            if self.draw_button(r, label, self.setup_mode == val):
                self.setup_mode = val

        self.draw_text_centered("Rules", self.font_large, 440, Theme.TEXT_SECONDARY)
        rules = [('Japanese', 'japanese'), ('Chinese', 'chinese')]
        for i, (label, val) in enumerate(rules):
            r = pygame.Rect(0, 0, 180, 50)
            r.center = (cx + (i-0.5)*200, 500)
            should_disable = is_pve or (val == 'japanese')
            
            if self.draw_button(r, label, self.setup_rule == val, disabled=should_disable):
                self.setup_rule = val

        play_btn = pygame.Rect(0, 0, 200, 60)
        play_btn.center = (cx, 620)
        hover = play_btn.collidepoint(pygame.mouse.get_pos())
        color = Theme.HIGHLIGHT if hover else (200, 180, 50)
        pygame.draw.rect(self.screen, color, play_btn, border_radius=30)
        t = self.font_large.render("PLAY NOW", True, (40, 40, 40))
        self.screen.blit(t, t.get_rect(center=play_btn.center))
        
        if hover and pygame.mouse.get_pressed()[0]:
            self.start_game()
            pygame.time.wait(200)

    def draw_playing_screen(self):
        if 'background' in self.images:
            self.screen.blit(self.images['background'], (0, 0))
        else:
            self.screen.fill(Theme.BG_MAIN)
            
        self.draw_board_area()
        
        self.draw_info_panel()

        self.draw_notification()

    def draw_board_area(self):
        dest_pos = (self.game_board_x, self.game_board_y)
        if 'board_bg' in self.images: 
            self.screen.blit(self.images['board_bg'], dest_pos)
        else: 
            r = pygame.Rect(*dest_pos, self.BOARD_DRAW_SIZE, self.BOARD_DRAW_SIZE)
            pygame.draw.rect(self.screen, Theme.BOARD_BG, r)
        
        c = (40,40,40)
        bs = self.game.board_size
        for i in range(bs):
            pygame.draw.line(self.screen, c, self.coord_to_pixel(i,0), self.coord_to_pixel(i,bs-1), 2)
            pygame.draw.line(self.screen, c, self.coord_to_pixel(0,i), self.coord_to_pixel(bs-1,i), 2)
            
        star_points = []
        if bs == 9: star_points = [(2,2),(2,6),(4,4),(6,2),(6,6)]
        elif bs == 13: star_points = [(3,3),(3,9),(6,6),(9,3),(9,9)]
        elif bs == 19: star_points = [(3,3),(3,9),(3,15),(9,3),(9,9),(9,15),(15,3),(15,9),(15,15)]
        for r, col in star_points: pygame.draw.circle(self.screen, c, self.coord_to_pixel(r,col), 4)

        for y in range(bs):
            for x in range(bs):
                st = self.game.board[y,x]
                if st != Stone.EMPTY:
                    pos = self.coord_to_pixel(y,x)
                    im = self.images.get('black' if st==Stone.BLACK else 'white')
                    if im: self.screen.blit(im, (pos[0]-self.stone_offset, pos[1]-self.stone_offset))
                    else: pygame.draw.circle(self.screen, (0,0,0) if st==1 else (255,255,255), pos, 15)

        if self.state == GameState.PLAYING:
            is_human_turn = not (self.setup_mode == 'pve' and self.turn == self.ai_stone)
            if is_human_turn:
                m_pos = pygame.mouse.get_pos()
                yx = self.pixel_to_coord(*m_pos)
                if yx and self.game.board[yx[0], yx[1]] == Stone.EMPTY:
                    pos = self.coord_to_pixel(*yx)
                    k = 'black' if self.turn == Stone.BLACK else 'white'
                    if k in self.images:
                        ghost = self.images[k].copy()
                        ghost.set_alpha(150)
                        self.screen.blit(ghost, (pos[0]-self.stone_offset, pos[1]-self.stone_offset))

        if self.last_move and self.last_move not in ["Pass", "Undo"]:
            pos = self.coord_to_pixel(*self.last_move)
            pygame.draw.circle(self.screen, (200, 50, 50), pos, 5)

    def draw_info_panel(self):
        panel_surf = pygame.Surface((self.INFO_PANEL_WIDTH, 600), pygame.SRCALPHA)
        panel_surf.fill((*Theme.BG_PANEL, 180)) 
        
        panel_y = 60
        self.screen.blit(panel_surf, (self.info_panel_x, panel_y))

        cx = self.info_panel_x + self.INFO_PANEL_WIDTH // 2
        cy = panel_y + 40

        if self.state == GameState.AI_THINKING:
            lbl = self.font_normal.render("Bot is thinking...", True, Theme.HIGHLIGHT)
            self.screen.blit(lbl, lbl.get_rect(center=(cx, cy)))
        else:
            lbl = self.font_normal.render("Current Turn", True, Theme.TEXT_SECONDARY)
            self.screen.blit(lbl, lbl.get_rect(center=(cx, cy)))
            cy += 50
            stone_img = self.images.get('black_ui' if self.turn == Stone.BLACK else 'white_ui')
            if stone_img:
                r = stone_img.get_rect(center=(cx, cy))
                pygame.draw.circle(self.screen, Theme.HIGHLIGHT, r.center, 35, 2)
                self.screen.blit(stone_img, r)
            cy += 50
            t_name = "Black" if self.turn == Stone.BLACK else "White"
            n_s = self.font_large.render(t_name, True, Theme.TEXT_PRIMARY)
            self.screen.blit(n_s, n_s.get_rect(center=(cx, cy)))

        cy += 60
        pygame.draw.line(self.screen, (100, 100, 100), (self.info_panel_x + 30, cy), (self.info_panel_x + self.INFO_PANEL_WIDTH - 30, cy), 1)
        cy += 30
        msg = "New Game"
        color = Theme.TEXT_SECONDARY
        if self.last_move:
            if self.last_move == "Pass": msg = "Pass"
            elif self.last_move == "Undo": msg = "Undo"
            else: msg = f"Move: {self.last_move}"
            color = Theme.HIGHLIGHT if self.last_move in ["Pass", "Undo"] else Theme.TEXT_PRIMARY
        info_s = self.font_normal.render(msg, True, color)
        self.screen.blit(info_s, info_s.get_rect(center=(cx, cy)))

        if self.state == GameState.PLAYING:
            is_ai_turn = (self.setup_mode == 'pve' and self.turn == self.ai_stone)
            if not is_ai_turn:
                if self.draw_button(self.btn_undo, "UNDO"):
                    self.handle_undo()
                    pygame.time.wait(200)
                if self.draw_button(self.btn_pass, "PASS"):
                    self.handle_pass()
                    pygame.time.wait(200)
            
            if self.draw_button(self.btn_stop, "END GAME", hover_color=Theme.ERROR):
                self.handle_stop()
                pygame.time.wait(200)

        elif self.state == GameState.GAME_OVER:
            cy_over = cy + 80
            o = self.font_large.render("GAME OVER", True, Theme.ERROR)
            self.screen.blit(o, o.get_rect(center=(cx, cy_over)))
            s = self.font_small.render(self.winner_text, True, Theme.TEXT_PRIMARY)
            self.screen.blit(s, s.get_rect(center=(cx, cy_over + 40)))
            
            if self.draw_button(self.btn_menu, "MAIN MENU"):
                self.state = GameState.MENU
                self.game = None
                pygame.time.wait(200)

    def draw_notification(self):
        if self.notif_timer > 0:
            self.notif_timer -= 1
            font = self.font_large
            text_surf = font.render(self.notif_text, True, (255, 255, 255))
            
            # Vẽ ở giữa màn hình
            bg_rect = text_surf.get_rect(center=(self.WINDOW_WIDTH // 2, self.WINDOW_HEIGHT // 2))
            bg_rect.inflate_ip(40, 20)
            
            s = pygame.Surface((bg_rect.width, bg_rect.height))
            s.set_alpha(200)
            s.fill((200, 50, 50))
            self.screen.blit(s, bg_rect.topleft)
            self.screen.blit(text_surf, text_surf.get_rect(center=bg_rect.center))

    def coord_to_pixel(self, y, x):
        px = self.game_board_x + self.MARGIN + x * self.CELL_SIZE
        py = self.game_board_y + self.MARGIN + y * self.CELL_SIZE
        return int(px), int(py)

    def pixel_to_coord(self, px, py):
        if not (self.game_board_x + self.MARGIN < px < self.game_board_x + self.BOARD_DRAW_SIZE - self.MARGIN): return None
        if not (self.game_board_y + self.MARGIN < py < self.game_board_y + self.BOARD_DRAW_SIZE - self.MARGIN): return None
        x = round((px - (self.game_board_x + self.MARGIN))/self.CELL_SIZE)
        y = round((py - (self.game_board_y + self.MARGIN))/self.CELL_SIZE)
        return y, x

    def handle_pass(self):
        self.game.pass_turn()
        self.last_move = "Pass"
        self.turn = get_opposite_stone(self.turn)

    def handle_click(self, pos):
        if self.setup_mode == 'pve' and self.turn == self.ai_stone: return
        yx = self.pixel_to_coord(*pos)
        if not yx: return
        y, x = yx
        try:
            if self.turn == Stone.BLACK: 
                self.game.place_black(y, x)
                if 'black' in self.sfx: self.sfx['black'].play()
            else: 
                self.game.place_white(y, x)
                if 'white' in self.sfx: self.sfx['white'].play()
                
            self.last_move = (y, x)
            self.turn = get_opposite_stone(self.turn)
        except Exception as e: 
            self.show_notification(e)

    def check_game_over(self):
        if self.game.is_over():
            self.state = GameState.GAME_OVER
            sc = self.game.get_scores()
            self.winner_text = f"B:{sc[Stone.BLACK]} - W:{sc[Stone.WHITE]}"
            return True
        return False

    def run(self):
        self.state = GameState.MENU 
        clock = pygame.time.Clock()
        ai_thread = None
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.state == GameState.PLAYING:
                        if not any([self.btn_pass.collidepoint(event.pos), 
                                   self.btn_undo.collidepoint(event.pos),
                                   self.btn_stop.collidepoint(event.pos)]):
                            self.handle_click(event.pos)

            if self.state == GameState.PLAYING:
                if self.check_game_over(): pass
                elif self.setup_mode == 'pve' and self.turn == self.ai_stone and not ai_thread:
                    self.state = GameState.AI_THINKING
                    self.ai_move_result = None
                    ai_thread = threading.Thread(target=self.run_ai_move)
                    ai_thread.start()

            if self.state == GameState.AI_THINKING and ai_thread and not ai_thread.is_alive():
                ai_thread = None
                move = self.ai_move_result
                if move:
                    try:
                        if self.ai_stone == Stone.BLACK: self.game.place_black(*move)
                        else: self.game.place_white(*move)
                        sfx_key = 'black' if self.ai_stone == Stone.BLACK else 'white'
                        if sfx_key in self.sfx: 
                            self.sfx[sfx_key].play()
                        self.last_move = move
                    except: pass
                else:
                    self.game.pass_turn()
                    self.last_move = "Pass"
                self.turn = get_opposite_stone(self.turn)
                self.state = GameState.PLAYING
                self.check_game_over()

            if self.state == GameState.MENU: self.draw_menu()
            elif self.state == GameState.SETUP: self.draw_setup()
            elif self.state in [GameState.PLAYING, GameState.GAME_OVER, GameState.AI_THINKING]: self.draw_playing_screen()

            pygame.display.flip()
            clock.tick(60)
    
    def handle_exit_request(self):
        popup_running = True
        
        while popup_running:
            overlay = pygame.Surface((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
            overlay.set_alpha(5)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            box_width, box_height = 500, 300
            box_rect = pygame.Rect(0, 0, box_width, box_height)
            box_rect.center = (self.WINDOW_WIDTH // 2, self.WINDOW_HEIGHT // 2)

            pygame.draw.rect(self.screen, Theme.BG_PANEL, box_rect, border_radius=20)

            pygame.draw.rect(self.screen, Theme.HIGHLIGHT, box_rect, width=3, border_radius=20)

            msg = "Handsome, please don't leave 😭"
            txt_surf = self.font_large.render(msg, True, Theme.TEXT_PRIMARY)
            self.screen.blit(txt_surf, txt_surf.get_rect(center=(box_rect.centerx, box_rect.centery - 50)))
            
            mx, my = pygame.mouse.get_pos()
            
            btn_stay = pygame.Rect(0, 0, 160, 50)
            btn_stay.center = (box_rect.centerx - 100, box_rect.centery + 60)
            
            btn_leave = pygame.Rect(0, 0, 160, 50)
            btn_leave.center = (box_rect.centerx + 100, box_rect.centery + 60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_stay.collidepoint((mx, my)):
                        return
                    if btn_leave.collidepoint((mx, my)):
                        self.show_goodbye_screen()
                        return

            col_stay = Theme.BUTTON_HOVER if btn_stay.collidepoint((mx, my)) else Theme.BUTTON_NORMAL
            pygame.draw.rect(self.screen, col_stay, btn_stay, border_radius=10)
            t1 = self.font_normal.render("I won't", True, (255, 255, 255))
            self.screen.blit(t1, t1.get_rect(center=btn_stay.center))

            col_leave = (200, 50, 50) if btn_leave.collidepoint((mx, my)) else (150, 50, 50)
            pygame.draw.rect(self.screen, col_leave, btn_leave, border_radius=10)
            t2 = self.font_normal.render("I will", True, (255, 255, 255))
            self.screen.blit(t2, t2.get_rect(center=btn_leave.center))

            pygame.display.flip()
            
    def show_goodbye_screen(self):
        self.screen.fill(Theme.BG_MAIN)

        msg1 = "Thank you for playing!"
        msg2 = "Have a nice dayy! <3"
        msg3 = "Please tell us if you really like that game :D"
        
        t1 = self.font_title.render(msg1, True, Theme.HIGHLIGHT)
        t2 = self.font_large.render(msg2, True, Theme.TEXT_PRIMARY)
        t3 = self.font_large.render(msg3, True, Theme.TEXT_PRIMARY)
        
        r1 = t1.get_rect(center=(self.WINDOW_WIDTH//2, self.WINDOW_HEIGHT//2 - 40))
        r2 = t2.get_rect(center=(self.WINDOW_WIDTH//2, self.WINDOW_HEIGHT//2 + 40))
        r3 = t3.get_rect(center=(self.WINDOW_WIDTH//2, self.WINDOW_HEIGHT//2 + 90))

        self.screen.blit(t1, r1)
        self.screen.blit(t2, r2)
        self.screen.blit(t3, r3)
        
        pygame.display.flip()

        pygame.time.wait(2000)
        pygame.quit()
        sys.exit()