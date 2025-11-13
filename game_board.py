# game_board.py
import pygame
from settings import *
from ui_elements import draw_text_wrapped

class GameBoard:
    """Class to draw and manage the game board UI."""
    def __init__(self, x, y):
        self.board_width = 760 
        self.board_height = 760
        self.x = x
        self.y = y
        
        self.board_rect = pygame.Rect(self.x, self.y, self.board_width, self.board_height)
        
        # Load board assets
        self.load_assets()
        
        # Define the 28 space rectangles
        self.space_rects = []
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
                    # Load subject, bonus, and quiz images
                    # We'll scale them in the drawing function
                    self.subject_images[i] = img
            except Exception as e:
                print(f"Warning: Could not load image {space_data['image']}. {e}")
                self.space_images[i] = None
                self.subject_images[i] = None

    def calculate_space_rects(self):
        """Create the 28 pygame.Rects for the 8x8 board layout."""
        self.space_rects = [None] * 28
        
        corner_size = 120 
        # 6 spaces per side
        space_width = (self.board_width - 2 * corner_size) // 6
        space_height = corner_size
        
        # 0: Bottom-left corner (Start)
        self.space_rects[0] = pygame.Rect(self.x, self.y + self.board_height - corner_size, corner_size, corner_size)
        # 1-6: Bottom row (6 spaces)
        for i in range(1, 7):
            self.space_rects[i] = pygame.Rect(self.x + corner_size + (i-1) * space_width, self.y + self.board_height - space_height, space_width, space_height)
        # 7: Corner (Bottom-Right)
        self.space_rects[7] = pygame.Rect(self.x + self.board_width - corner_size, self.y + self.board_height - corner_size, corner_size, corner_size)
        # 8-13: Right row (6 spaces)
        for i in range(8, 14):
            self.space_rects[i] = pygame.Rect(self.x + self.board_width - space_height, self.y + self.board_height - corner_size - (i-7) * space_width, space_height, space_width)
        # 14: Corner (Top-Right)
        self.space_rects[14] = pygame.Rect(self.x + self.board_width - corner_size, self.y, corner_size, corner_size)
        # 15-20: Top row (6 spaces)
        for i in range(15, 21):
            self.space_rects[i] = pygame.Rect(self.x + self.board_width - corner_size - (i-14) * space_width, self.y, space_width, space_height)
        # 21: Corner (Top-Left)
        self.space_rects[21] = pygame.Rect(self.x, self.y, corner_size, corner_size)
        # 22-27: Left row (6 spaces)
        for i in range(22, 28):
             self.space_rects[i] = pygame.Rect(self.x, self.y + corner_size + (i-22) * space_width, space_height, space_width)
             
        # Fix orientation for side spaces (swap width/height)
        for i in range(8, 14): # Right
            r = self.space_rects[i]; self.space_rects[i] = pygame.Rect(r.x, r.y, r.height, r.width)
        for i in range(22, 28): # Left
            r = self.space_rects[i]; self.space_rects[i] = pygame.Rect(r.x, r.y, r.height, r.width)

    def draw(self, surface, players, highlight_space=None):
        """Draw the entire board, spaces, and player tokens."""
        pygame.draw.rect(surface, COLOR_BLACK, self.board_rect)
        
        if self.center_image:
            surface.blit(self.center_image, (self.x + 120, self.y + 120))
        
        # Draw all 28 spaces
        for i, rect in enumerate(self.space_rects):
            space_data = BOARD_SPACES[i]
            pygame.draw.rect(surface, COLOR_DARK_GREY, rect, 3) # Border
            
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
        
        # Draw highlight on top of cells
        if highlight_space is not None and highlight_space < len(self.space_rects):
            highlight_rect = self.space_rects[highlight_space]
            s = pygame.Surface(highlight_rect.size, pygame.SRCALPHA)
            s.fill(COLOR_HIGHLIGHT)
            surface.blit(s, highlight_rect.topleft)
                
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

    def draw_subject_space(self, surface, rect, space_data, orientation, index):
        """Draw a subject space, handling rotation and 30/70 split."""
        
        # Create a new surface for this cell
        content_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        content_surf.fill(COLOR_BLACK) # Main background
        
        w, h = content_surf.get_size()
        
        # 1. Draw VP Bar
        vp_h = h * 0.3
        vp_rect = pygame.Rect(0, 0, w, vp_h)
        pygame.draw.rect(content_surf, space_data['color'], vp_rect)
        
        vp_text = f"{space_data['vp']} PTS"
        vp_surf = FONT_TINY.render(vp_text, True, COLOR_WHITE)
        vp_text_rect = vp_surf.get_rect(center=vp_rect.center)
        content_surf.blit(vp_surf, vp_text_rect)
        
        # 2. Draw Main Area (Name, Image, Cost)
        main_h = h * 0.7
        main_rect = pygame.Rect(0, vp_h, w, main_h)
        
        # Name (Top of main area)
        # --- FEATURE 2 FIX: Use FONT_LOG ---
        name_surf = FONT_LOG.render(space_data['name'], True, COLOR_WHITE)
        name_rect = name_surf.get_rect(center=(w/2, vp_h + main_h * 0.15))
        content_surf.blit(name_surf, name_rect)
        
        # Image (Middle of main area)
        img = self.subject_images.get(index)
        if img:
            img_scaled = pygame.transform.scale(img, (w * 0.7, main_h * 0.4))
            img_rect = img_scaled.get_rect(center=(w/2, vp_h + main_h * 0.45))
            content_surf.blit(img_scaled, img_rect)
        else: # Placeholder
            pygame.draw.rect(content_surf, COLOR_DARK_GREY, (w*0.15, vp_h + main_h * 0.25, w*0.7, main_h * 0.4))
            img_text = FONT_TINY.render("IMG", True, COLOR_WHITE)
            img_rect = img_text.get_rect(center=(w/2, vp_h + main_h * 0.45))
            content_surf.blit(img_text, img_rect)
        
        # Cost (Bottom of main area)
        self.draw_stat_cost(content_surf, space_data['cost'], (w,h), vp_h + main_h * 0.8)
        
        # Handle rotation and blit to screen
        if orientation == 'top':
            content_surf = pygame.transform.rotate(content_surf, 180)
        elif orientation == 'right':
            content_surf = pygame.transform.rotate(content_surf, -90)
        elif orientation == 'left':
            content_surf = pygame.transform.rotate(content_surf, 90)
            
        surface.blit(content_surf, rect.topleft)


    def draw_event_space(self, surface, rect, space_data, orientation, index):
        """Draw a Bonus or Quiz space (no VP bar)."""
        
        content_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        content_surf.fill(COLOR_BLACK) 
        w, h = content_surf.get_size()

        # Name (Top)
        # --- FEATURE 2 FIX: Use FONT_LOG ---
        name_surf = FONT_LOG.render(space_data['name'], True, COLOR_WHITE)
        name_rect = name_surf.get_rect(center=(w/2, h * 0.15))
        content_surf.blit(name_surf, name_rect)
        
        # Image (Middle)
        img = self.subject_images.get(index)
        if img:
            img_scaled = pygame.transform.scale(img, (w * 0.7, h * 0.4))
            img_rect = img_scaled.get_rect(center=(w/2, h * 0.5))
            content_surf.blit(img_scaled, img_rect)
        else: # Placeholder
            pygame.draw.rect(content_surf, COLOR_DARK_GREY, (w*0.15, h*0.3, w*0.7, h*0.4))
            img_text = FONT_TINY.render("IMG", True, COLOR_WHITE)
            img_rect = img_text.get_rect(center=(w/2, h * 0.5))
            content_surf.blit(img_text, img_rect)
            
        # Description (Bottom)
        desc_rect = pygame.Rect(w * 0.1, h * 0.75, w * 0.8, h * 0.2)
        # --- FEATURE 2 FIX: Use FONT_LOG ---
        draw_text_wrapped(content_surf, space_data['description'], FONT_LOG, COLOR_WHITE, desc_rect, center_align=True)

        # Handle rotation and blit to screen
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
        cost_items = []
        for stat_char, value in cost.items():
            cost_items.append((f"{stat_char}:{value}", COLOR_WHITE)) # Color not used, but kept for structure
            
        total_items = len(cost_items)
        if total_items == 0: return
        
        for i, (text, color) in enumerate(cost_items):
            # --- FEATURE 2 FIX: Use FONT_LOG ---
            surf = FONT_LOG.render(text, True, COLOR_WHITE) # All text is white
            x_pos = (w / (total_items + 1)) * (i + 1)
            surf_rect = surf.get_rect(center=(x_pos, y_pos))
            surface.blit(surf, surf_rect)

    def draw_player_tokens(self, surface, players):
        """Draw all player tokens on their current space."""
        space_counts = {}
        for player in players:
            pos = player.position
            if pos not in space_counts:
                space_counts[pos] = 0
            
            space_rect = self.space_rects[pos]
            
            # Offsets to arrange tokens on a space
            offset_x = (space_counts[pos] % 2) * 20 + 20
            offset_y = (space_counts[pos] // 2) * 20 + 20
            
            # Adjust offsets to be inside the visible part of the cell
            if 1 <= pos <= 6: offset_y += 30 # Bottom row
            if 15 <= pos <= 20: offset_y += 10 # Top row
            if 8 <= pos <= 13: offset_x -= 15 # Right row
            if 22 <= pos <= 27: offset_x += 30 # Left row
            
            # Special corner adjustments
            if pos == 0 or pos == 21: offset_y += 30
            if pos == 7: offset_x -= 15; offset_y += 30
            if pos == 14: offset_x -= 15
                
            token_pos = (space_rect.x + offset_x, space_rect.y + offset_y)
            
            pygame.draw.circle(surface, player.color, token_pos, 10)
            pygame.draw.circle(surface, COLOR_WHITE, token_pos, 10, 2) 
            
            space_counts[pos] += 1
            
    def draw_ownership(self, surface, players):
        """Draw a small marker on owned properties."""
        for p_idx, player in enumerate(players):
            for space_idx in player.owned_subjects:
                if BOARD_SPACES[space_idx]["type"] == "subject":
                    rect = self.space_rects[space_idx]
                    
                    # --- BUG 4 FIX: Inset the rect by 3px ---
                    if 1 <= space_idx <= 6: # Bottom
                        marker_rect = pygame.Rect(rect.x + 3, rect.y + rect.height - 11, rect.width - 6, 8)
                    elif 8 <= space_idx <= 13: # Right
                        marker_rect = pygame.Rect(rect.x + 3, rect.y + 3, 8, rect.height - 6)
                    elif 15 <= space_idx <= 20: # Top
                        marker_rect = pygame.Rect(rect.x + 3, rect.y + 3, rect.width - 6, 8)
                    else: # 22-27 Left
                        marker_rect = pygame.Rect(rect.x + rect.width - 11, rect.y + 3, 8, rect.height - 6)
                    
                    pygame.draw.rect(surface, player.color, marker_rect, border_radius=2)

    def get_space_at(self, pos):
        """Return the index of the space at a given (x, y) mouse position."""
        for i, rect in enumerate(self.space_rects):
            if rect.collidepoint(pos):
                return i
        return None