# go/src/pygameUI.py

import pygame
import sys
from src.utils import Stone, get_opposite_stone #
from src.exceptions import SelfDestructException, KoException, InvalidInputException #

class PygameUI:
    def __init__(self, game_logic):
        pygame.init()

        # Biến logic
        self.game = game_logic #
        self.board_size = self.game.board_size #
        if self.board_size != 9:
             print(f"CẢNH BÁO: Kích thước bàn cờ trong config.yaml ({self.board_size}) không phải là 9x9 theo yêu cầu đề bài!") #
        self.turn = Stone.BLACK #
        self.last_move = None # Lưu tọa độ (y, x) của nước đi cuối

        # --- [CẬP NHẬT 1] Kích thước và vị trí ---
        self.INFO_PANEL_WIDTH = 180 # Chiều rộng bảng thông tin
        self.PADDING = 30          # Khoảng cách giữa các thành phần

        # Tính toán kích thước đồ họa cho bàn cờ (giống trước)
        self.BOARD_AREA_SIZE = 600 # Kích thước mong muốn cho khu vực bàn cờ
        self.MARGIN = 50
        self.CELL_SIZE = (self.BOARD_AREA_SIZE - 2 * self.MARGIN) / (self.board_size - 1)
        actual_grid_size = self.CELL_SIZE * (self.board_size - 1)
        self.BOARD_DRAW_SIZE = int(actual_grid_size + 2 * self.MARGIN) # Kích thước thực tế phần vẽ bàn cờ

        # Tính toán kích thước cửa sổ tổng thể
        self.WINDOW_WIDTH = self.INFO_PANEL_WIDTH + self.BOARD_DRAW_SIZE + self.PADDING * 2 # Panel + Padding + Board
        self.WINDOW_HEIGHT = self.BOARD_DRAW_SIZE # Chiều cao bằng phần bàn cờ

        # Tính toán vị trí các khu vực
        self.info_panel_x = self.PADDING
        self.info_panel_y = 0 # Bắt đầu từ trên cùng
        self.game_board_x = self.info_panel_x + self.INFO_PANEL_WIDTH + self.PADDING # Vị trí bắt đầu vẽ bàn cờ
        self.game_board_y = 0 # Bắt đầu từ trên cùng

        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption("Go (Cờ Vây) 9x9")

        # Màu sắc
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.LINE_COLOR = (0, 0, 0)
        self.STAR_POINT_COLOR = (0, 0, 0)
        self.BACKGROUND_COLOR = (210, 180, 140)
        self.PANEL_BG_COLOR = (40, 40, 40) # Màu nền cho panel
        self.TEXT_COLOR = (230, 230, 230) # Màu chữ trên panel

        # Tải hình ảnh (như trước)
        try:
            wood_texture_raw = pygame.image.load("assets/board.png").convert() #
            # Scale ảnh nền cho vừa khu vực bàn cờ
            self.background_image = pygame.transform.scale(wood_texture_raw, (self.BOARD_DRAW_SIZE, self.BOARD_DRAW_SIZE))

            # Scale quân cờ gốc (để vẽ lên bàn cờ)
            stone_size_board = int(self.CELL_SIZE * 0.9)
            self.black_stone_image_board = pygame.transform.scale(
                pygame.image.load("assets/black_stone.png").convert_alpha(), #
                (stone_size_board, stone_size_board)
            )
            self.white_stone_image_board = pygame.transform.scale(
                pygame.image.load("assets/white_stone.png").convert_alpha(), #
                (stone_size_board, stone_size_board)
            )
            self.stone_offset_board = stone_size_board // 2

            # --- [CẬP NHẬT 2] Scale quân cờ nhỏ hơn cho panel ---
            stone_size_panel = 40 # Kích thước cố định cho quân cờ trên panel
            self.black_stone_image_panel = pygame.transform.scale(
                pygame.image.load("assets/black_stone.png").convert_alpha(), #
                (stone_size_panel, stone_size_panel)
            )
            self.white_stone_image_panel = pygame.transform.scale(
                pygame.image.load("assets/white_stone.png").convert_alpha(), #
                (stone_size_panel, stone_size_panel)
            )

        except pygame.error as e:
            print(f"Lỗi tải hình ảnh: {e}")
            # Xử lý lỗi (như trước)
            self.background_image = None
            self.black_stone_image_board = None
            self.white_stone_image_board = None
            self.black_stone_image_panel = None
            self.white_stone_image_panel = None

        self.FONT_NORMAL = pygame.font.SysFont('Arial', 24)
        self.FONT_SMALL = pygame.font.SysFont('Arial', 20)

    def coord_to_pixel(self, y, x):
        """ Chuyển tọa độ bàn cờ (y, x) sang pixel TRÊN KHU VỰC BÀN CỜ """
        pixel_x = self.game_board_x + self.MARGIN + x * self.CELL_SIZE
        pixel_y = self.game_board_y + self.MARGIN + y * self.CELL_SIZE
        return int(pixel_x), int(pixel_y)

    def pixel_to_coord(self, pixel_x, pixel_y):
        """ Chuyển pixel màn hình sang tọa độ bàn cờ (y, x) """
        # Chỉ xử lý click trong khu vực bàn cờ
        if not (self.game_board_x <= pixel_x < self.game_board_x + self.BOARD_DRAW_SIZE and
                self.game_board_y <= pixel_y < self.game_board_y + self.BOARD_DRAW_SIZE):
            return None, None

        # Tính toán tương đối bên trong khu vực bàn cờ
        relative_x = pixel_x - (self.game_board_x + self.MARGIN)
        relative_y = pixel_y - (self.game_board_y + self.MARGIN)

        x = round(relative_x / self.CELL_SIZE)
        y = round(relative_y / self.CELL_SIZE)

        if 0 <= y < self.board_size and 0 <= x < self.board_size:
            return y, x
        return None, None

    # --- [CẬP NHẬT 4] Hàm vẽ bảng thông tin ---
    def draw_info_panel(self):
        panel_rect = pygame.Rect(self.info_panel_x, self.info_panel_y, self.INFO_PANEL_WIDTH, self.WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, self.PANEL_BG_COLOR, panel_rect) # Vẽ nền panel

        # --- Hiển thị lượt đi hiện tại ---
        turn_text = "Lượt của:"
        text_surf = self.FONT_NORMAL.render(turn_text, True, self.TEXT_COLOR)
        text_rect = text_surf.get_rect(centerx=panel_rect.centerx, top=panel_rect.top + 30)
        self.screen.blit(text_surf, text_rect)

        # Hiển thị ảnh quân cờ của lượt hiện tại
        current_stone_image = None
        if self.turn == Stone.BLACK and self.black_stone_image_panel: #
            current_stone_image = self.black_stone_image_panel
        elif self.turn == Stone.WHITE and self.white_stone_image_panel: #
            current_stone_image = self.white_stone_image_panel

        if current_stone_image:
            img_rect = current_stone_image.get_rect(centerx=panel_rect.centerx, top=text_rect.bottom + 10)
            self.screen.blit(current_stone_image, img_rect)
            current_element_bottom = img_rect.bottom # Lưu lại vị trí dưới cùng đã vẽ
        else:
            # Vẽ hình tròn dự phòng nếu ảnh lỗi
            pygame.draw.circle(self.screen, self.BLACK if self.turn == Stone.BLACK else self.WHITE,
                               (panel_rect.centerx, text_rect.bottom + 30), 20)
            current_element_bottom = text_rect.bottom + 50 # Cập nhật vị trí dưới cùng

        # --- Hiển thị nước đi cuối của đối thủ ---
        if self.last_move is not None:
            opponent_stone = get_opposite_stone(self.turn) #
            opponent_name = "Đen" if opponent_stone == Stone.BLACK else "Trắng" #
            last_move_text = f"{opponent_name} đã đi: ({self.last_move[0]}, {self.last_move[1]})"

            last_move_surf = self.FONT_SMALL.render(last_move_text, True, self.TEXT_COLOR)
            last_move_rect = last_move_surf.get_rect(centerx=panel_rect.centerx, top=current_element_bottom + 40)
            self.screen.blit(last_move_surf, last_move_rect)


    def draw_game_board(self):
         # --- Vẽ bàn cờ (logic giống trước, nhưng dùng game_board_x/y làm gốc) ---
        # 1. Vẽ nền
        if self.background_image:
            self.screen.blit(self.background_image, (self.game_board_x, self.game_board_y))
        else:
            # Vẽ nền màu dự phòng chỉ trong khu vực bàn cờ
            board_rect = pygame.Rect(self.game_board_x, self.game_board_y, self.BOARD_DRAW_SIZE, self.BOARD_DRAW_SIZE)
            pygame.draw.rect(self.screen, self.BACKGROUND_COLOR, board_rect)


        # 2. Vẽ đường kẻ (tọa độ tương đối với game_board_x/y)
        for i in range(self.board_size):
            # Tọa độ bắt đầu và kết thúc của đường kẻ trên màn hình
            start_h_px, start_h_py = self.coord_to_pixel(i, 0) # Ngang: (i, 0) -> (i, 8)
            end_h_px, end_h_py = self.coord_to_pixel(i, self.board_size - 1)
            pygame.draw.line(self.screen, self.LINE_COLOR, (start_h_px, start_h_py), (end_h_px, end_h_py))

            start_v_px, start_v_py = self.coord_to_pixel(0, i) # Dọc: (0, i) -> (8, i)
            end_v_px, end_v_py = self.coord_to_pixel(self.board_size - 1, i)
            pygame.draw.line(self.screen, self.LINE_COLOR, (start_v_px, start_v_py), (end_v_px, end_v_py))


        # 3. Vẽ điểm sao
        if self.board_size == 9:
            star_points_indices = [(2, 2), (2, 6), (4, 4), (6, 2), (6, 6)]
            star_radius = 4
            for r, c in star_points_indices:
                pixel_x, pixel_y = self.coord_to_pixel(r, c)
                pygame.draw.circle(self.screen, self.STAR_POINT_COLOR, (pixel_x, pixel_y), star_radius)

        # 4. Vẽ quân cờ
        for y in range(self.board_size):
            for x in range(self.board_size):
                stone = self.game.board[y, x] #
                if stone != Stone.EMPTY: #
                    image_to_draw = None
                    is_black = (stone == Stone.BLACK) #

                    if is_black and self.black_stone_image_board: #
                        image_to_draw = self.black_stone_image_board
                    elif not is_black and self.white_stone_image_board: #
                        image_to_draw = self.white_stone_image_board

                    pixel_x, pixel_y = self.coord_to_pixel(y, x)
                    draw_pos_x = pixel_x - self.stone_offset_board
                    draw_pos_y = pixel_y - self.stone_offset_board

                    if image_to_draw:
                         self.screen.blit(image_to_draw, (draw_pos_x, draw_pos_y))
                    else:
                        color = self.BLACK if is_black else self.WHITE
                        pygame.draw.circle(self.screen, color, (pixel_x, pixel_y), int(self.CELL_SIZE * 0.45))

    # --- [CẬP NHẬT 5] Hàm vẽ chính gọi các hàm con ---
    def draw_game(self):
        # Vẽ toàn bộ nền cửa sổ (có thể bỏ qua nếu panel và board che hết)
        self.screen.fill((0, 0, 0)) # Nền đen tổng thể

        # Vẽ bảng thông tin
        self.draw_info_panel()

        # Vẽ khu vực bàn cờ
        self.draw_game_board()


    def handle_mouse_click(self, event):
        pixel_x, pixel_y = event.pos
        y, x = self.pixel_to_coord(pixel_x, pixel_y)

        if (y, x) == (None, None):
            # Click ra ngoài khu vực bàn cờ hợp lệ
            return

        current_move_coord = (y,x) # Lưu tọa độ click

        try:
            if self.game.board[y, x] != Stone.EMPTY: #
                 print(f"Vị trí ({y}, {x}) đã có quân cờ.")
                 return

            if self.turn == Stone.BLACK: #
                self.game.place_black(y, x) #
            else:
                self.game.place_white(y, x) #

            # --- [CẬP NHẬT 3] Lưu nước đi thành công ---
            self.last_move = current_move_coord # Lưu lại tọa độ vừa đi

            # Đổi lượt
            self.turn = get_opposite_stone(self.turn) #
            print(f"Đặt quân tại {current_move_coord} thành công. Lượt của: {'Đen' if self.turn == Stone.BLACK else 'Trắng'}") #


        except (SelfDestructException, KoException, InvalidInputException) as e: #
            print(f"Nước đi không hợp lệ tại {current_move_coord}: {e}")
        except Exception as e:
            print(f"Lỗi không xác định khi đặt quân tại {current_move_coord}: {e}")

    def run(self):
        # (Giữ nguyên logic vòng lặp game như phiên bản trước)
        running = True
        clock = pygame.time.Clock()

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if not self.game.is_over(): #
                        self.handle_mouse_click(event)
                    else:
                        print("Game đã kết thúc!")

            if self.game.is_over(): #
                pass # Tạm thời

            self.draw_game() # Gọi hàm vẽ chính đã được cập nhật
            pygame.display.flip()
            clock.tick(30)

        # (Phần xử lý sau vòng lặp giữ nguyên)
        print("Trò chơi kết thúc!")
        try:
             scores = self.game.get_scores() #
             print(f"Điểm cuối cùng: Đen {scores[Stone.BLACK]}, Trắng {scores[Stone.WHITE]}") #
        except Exception as e:
             print(f"Lỗi khi lấy điểm: {e}")

        pygame.quit()