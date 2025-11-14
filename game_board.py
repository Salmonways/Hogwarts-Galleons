# game_board.py
import pygame
from settings import *
from ui_elements import draw_text_wrapped

# BUG 3 FIX: Create a new, smaller font for cell titles to avoid changing settings.py
try:
    FONT_CELL_TITLE = pygame.font.Font("assets/font.ttf", 16)
except IOError:
    print("Font file 'assets/font.ttf' not found. Using default font for cell titles.")
    FONT_CELL_TITLE = pygame.font.Font(None, 16)


class GameBoard:
    """Class to draw and manage the game board UI."""
    def __init__(self, x, y):
        self.board_width = 760 
        self.board_height = 760
        self.x = x
        self.y = y
        
        self.board_rect = pygame.Rect(self.x, self.y, self.board_width, self.board_height)
        
        self.load_assets()
        self.calculate_space_rects()

    def load_assets(self):
        """Load images for board center and all 28 spaces."""
        try:
            self.center_image = pygame.image.load("assets/board_center.png")
            self.center_image = pygame.transform.scale(self.center_image, (self.board_width - 240, self.board_height - 240))
        except:
            self.center_image = None
            
        self.space_images = {}
        self.subject_images = {}
        for i, space_data in enumerate(BOARD_SPACES):
            try:
                img = pygame.image.load(space_data['image']).convert_alpha()
                if space_data['type'] == 'corner':
                    self.space_images[i] = pygame.transform.scale(img, (120, 120))
                else:
                    self.subject_images[i] = img
            except Exception as e:
                print(f"Warning: Could not load image {space_data['image']}. {e}")
                self.space_images[i] = None
                self.subject_images[i] = None

    def calculate_space_rects(self):
        """Create the 28 pygame.Rects for the 8x8 board layout."""
        self.space_rects = [None] * 28
        
        corner_size = 120
        # BUG 1 FIX: Use floating point division and round to handle remainders better
        total_space_len = self.board_width - 2 * corner_size # 520
        space_len = total_space_len / 6 # 86.666...
        
        # --- Bottom Row ---
        self.space_rects[0] = pygame.Rect(self.x, self.y + self.board_height - corner_size, corner_size, corner_size)
        for i in range(6):
            x_pos = self.x + corner_size + round(i * space_len)
            width = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+1] = pygame.Rect(x_pos, self.y + self.board_height - corner_size, width, corner_size)
        
        # --- Right Row ---
        self.space_rects[7] = pygame.Rect(self.x + self.board_width - corner_size, self.y + self.board_height - corner_size, corner_size, corner_size)
        for i in range(6):
            y_pos = self.y + self.board_height - corner_size - round((i + 1) * space_len)
            height = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+8] = pygame.Rect(self.x + self.board_width - corner_size, y_pos, corner_size, height)

        # --- Top Row ---
        self.space_rects[14] = pygame.Rect(self.x + self.board_width - corner_size, self.y, corner_size, corner_size)
        for i in range(6):
            x_pos = self.x + self.board_width - corner_size - round((i + 1) * space_len)
            width = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+15] = pygame.Rect(x_pos, self.y, width, corner_size)

        # --- Left Row ---
        self.space_rects[21] = pygame.Rect(self.x, self.y, corner_size, corner_size)
        for i in range(6):
            y_pos = self.y + corner_size + round(i * space_len)
            height = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+22] = pygame.Rect(self.x, y_pos, corner_size, height)


    def draw(self, surface, players, highlight_space=None):
        """Draw the entire board, spaces, and player tokens."""
        pygame.draw.rect(surface, COLOR_BLACK, self.board_rect)
        
        if self.center_image:
            surface.blit(self.center_image, (self.x + 120, self.y + 120))
        
        for i, rect in enumerate(self.space_rects):
            space_data = BOARD_SPACES[i]
            
            if space_data["type"] == "corner":
                self.draw_corner_space(surface, rect, space_data, i)
            
            elif space_data["type"] == "subject":
                if 1 <= i <= 6: self.draw_subject_space(surface, rect, space_data, 'bottom', i)
                elif 8 <= i <= 13: self.draw_subject_space(surface, rect, space_data, 'right', i)
                elif 15 <= i <= 20: self.draw_subject_space(surface, rect, space_data, 'top', i)
                elif 22 <= i <= 27: self.draw_subject_space(surface, rect, space_data, 'left', i)
            
            elif space_data["type"] == "bonus_cell" or space_data["type"] == "quiz_cell":
                if 1 <= i <= 6: self.draw_event_space(surface, rect, space_data, 'bottom', i)
                elif 8 <= i <= 13: self.draw_event_space(surface, rect, space_data, 'right', i)
                elif 15 <= i <= 20: self.draw_event_space(surface, rect, space_data, 'top', i)
                elif 22 <= i <= 27: self.draw_event_space(surface, rect, space_data, 'left', i)
            
            if highlight_space == i:
                s = pygame.Surface(rect.size, pygame.SRCALPHA)
                s.fill(COLOR_HIGHLIGHT)
                surface.blit(s, rect.topleft)
                
        self.draw_player_tokens(surface, players)
        self.draw_ownership(surface, players)

    def draw_corner_space(self, surface, rect, space_data, index):
        """Draw a corner space (Start, Haunted, etc.)"""
        img = self.space_images.get(index)
        if img:
            surface.blit(img, rect)
        else:
            pygame.draw.rect(surface, COLOR_PURPLE, rect)
            text_surf = FONT_SMALL.render(space_data["name"], True, COLOR_WHITE)
            text_rect = text_surf.get_rect(center=rect.center)
            surface.blit(text_surf, text_rect)
        
        pygame.draw.rect(surface, COLOR_DARK_GREY, rect, 2)

    def draw_subject_space(self, surface, rect, space_data, orientation, index):
        """Draw a subject space, handling rotation and 30/70 split."""
        
        if orientation in ['left', 'right']:
            content_surf = pygame.Surface((rect.height, rect.width), pygame.SRCALPHA)
        else:
            content_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        
        content_surf.fill(COLOR_BLACK)
        w, h = content_surf.get_size()
        
        vp_h = h * 0.3
        vp_rect = pygame.Rect(0, 0, w, vp_h)
        pygame.draw.rect(content_surf, space_data['color'], vp_rect)
        
        vp_text = f"{space_data['vp']} PTS"
        vp_surf = FONT_TINY.render(vp_text, True, COLOR_WHITE)
        vp_text_rect = vp_surf.get_rect(center=vp_rect.center)
        content_surf.blit(vp_surf, vp_text_rect)
        
        main_h = h * 0.7
        
        # BUG 3 FIX: Use the new smaller font for the title
        name_surf = FONT_CELL_TITLE.render(space_data['name'], True, COLOR_WHITE)
        name_rect = name_surf.get_rect(center=(w/2, vp_h + main_h * 0.15))
        content_surf.blit(name_surf, name_rect)
        
        img = self.subject_images.get(index)
        if img:
            img_scaled = pygame.transform.scale(img, (w * 0.7, main_h * 0.4))
            img_rect = img_scaled.get_rect(center=(w/2, vp_h + main_h * 0.45))
            content_surf.blit(img_scaled, img_rect)
        
        self.draw_stat_cost(content_surf, space_data['cost'], (w,h), vp_h + main_h * 0.8)
        
        pygame.draw.rect(content_surf, COLOR_DARK_GREY, content_surf.get_rect(), 2)
        
        if orientation == 'top':
            content_surf = pygame.transform.rotate(content_surf, 180)
        elif orientation == 'right':
            content_surf = pygame.transform.rotate(content_surf, -90)
        elif orientation == 'left':
            content_surf = pygame.transform.rotate(content_surf, 90)
        
        surface.blit(content_surf, rect.topleft)


    def draw_event_space(self, surface, rect, space_data, orientation, index):
        """Draw a Bonus or Quiz space (no VP bar)."""
        
        if orientation in ['left', 'right']:
            content_surf = pygame.Surface((rect.height, rect.width), pygame.SRCALPHA)
        else:
            content_surf = pygame.Surface(rect.size, pygame.SRCALPHA)

        content_surf.fill(COLOR_BLACK) 
        w, h = content_surf.get_size()

        # BUG 3 FIX: Use the new smaller font for the title
        name_surf = FONT_CELL_TITLE.render(space_data['name'], True, COLOR_WHITE)
        name_rect = name_surf.get_rect(center=(w/2, h * 0.15))
        content_surf.blit(name_surf, name_rect)
        
        img = self.subject_images.get(index)
        if img:
            img_scaled = pygame.transform.scale(img, (w * 0.7, h * 0.4))
            img_rect = img_scaled.get_rect(center=(w/2, h * 0.5))
            content_surf.blit(img_scaled, img_rect)
            
        desc_rect = pygame.Rect(w * 0.1, h * 0.75, w * 0.8, h * 0.2)
        draw_text_wrapped(content_surf, space_data['description'], FONT_LOG, COLOR_WHITE, desc_rect, center_align=True)

        pygame.draw.rect(content_surf, COLOR_DARK_GREY, content_surf.get_rect(), 2)
        
        if orientation == 'top':
            content_surf = pygame.transform.rotate(content_surf, 180)
        elif orientation == 'right':
            content_surf = pygame.transform.rotate(content_surf, -90)
        elif orientation == 'left':
            content_surf = pygame.transform.rotate(content_surf, 90)
            
        surface.blit(content_surf, rect.topleft)


    def draw_stat_cost(self, surface, cost, size, y_pos):
        """Helper to draw the 'W: 2' cost at a specific y_pos."""
        w, h = size
        cost_items = [f"{stat_char}:{value}" for stat_char, value in cost.items()]
        total_items = len(cost_items)
        if total_items == 0: return
        
        for i, text in enumerate(cost_items):
            surf = FONT_LOG.render(text, True, COLOR_WHITE)
            x_pos = (w / (total_items + 1)) * (i + 1)
            surf_rect = surf.get_rect(center=(x_pos, y_pos))
            surface.blit(surf, surf_rect)

    def draw_player_tokens(self, surface, players):
        """Draw all player tokens on their current space."""
        space_player_count = {}
        for player in players:
            pos = player.position
            if pos not in space_player_count:
                space_player_count[pos] = 0
            
            space_rect = self.space_rects[pos]
            idx = space_player_count[pos]
            offset_x = (idx % 2) * 12 - 6
            offset_y = (idx // 2) * 12 - 6
            token_pos = (space_rect.centerx + offset_x, space_rect.centery + offset_y)
            
            pygame.draw.circle(surface, player.color, token_pos, 10)
            pygame.draw.circle(surface, COLOR_WHITE, token_pos, 10, 2) 
            
            space_player_count[pos] += 1
            
    def draw_ownership(self, surface, players):
        """Draw a small marker on owned properties."""
        for player in players:
            for space_idx in player.owned_subjects:
                if BOARD_SPACES[space_idx]["type"] == "subject":
                    rect = self.space_rects[space_idx]
                    
                    inset = 2 # Match border width
                    if 1 <= space_idx <= 6: # Bottom
                        marker_rect = pygame.Rect(rect.x + inset, rect.y + rect.height - 8 - inset, rect.width - inset*2, 8)
                    elif 8 <= space_idx <= 13: # Right
                        marker_rect = pygame.Rect(rect.x + inset, rect.y + inset, 8, rect.height - inset*2)
                    elif 15 <= space_idx <= 20: # Top
                        marker_rect = pygame.Rect(rect.x + inset, rect.y + inset, rect.width - inset*2, 8)
                    else: # 22-27 Left
                        marker_rect = pygame.Rect(rect.x + rect.width - 8 - inset, rect.y + inset, 8, rect.height - inset*2)
                    
                    pygame.draw.rect(surface, player.color, marker_rect)

    def get_space_at(self, mouse_pos):
        """Return the index of the space at the mouse position, or None."""
        for i, rect in enumerate(self.space_rects):
            if rect.collidepoint(mouse_pos):
                return i
        return None