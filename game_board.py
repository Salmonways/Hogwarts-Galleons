# game_board.py
import pygame
from settings import *
from ui_elements import draw_text_wrapped

# Create a smaller font for cell titles to avoid changing settings.py
try:
    FONT_CELL_TITLE = pygame.font.Font(resource_path("assets/font.ttf"), 10)
    FONT_CELL_DESC = pygame.font.Font(resource_path("assets/font.ttf"), 8)
except IOError:
    print("Font file 'assets/font.ttf' not found. Using default font for cell titles.")
    FONT_CELL_TITLE = pygame.font.Font(None, 15)
    FONT_CELL_DESC = pygame.font.Font(None, 12)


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
            self.center_image = pygame.image.load(resource_path("assets/board_center.png"))
            self.center_image = pygame.transform.scale(self.center_image, (self.board_width - 240, self.board_height - 240))
        except:
            self.center_image = None
            
        self.space_images = {}
        self.subject_images = {}
        for i, space_data in enumerate(BOARD_SPACES):
            try:
                img = pygame.image.load(resource_path(space_data['image'])).convert_alpha()
                if space_data['type'] == 'corner':
                    self.space_images[i] = pygame.transform.scale(img, (120, 120))
                else:
                    self.subject_images[i] = img
            except Exception as e:
                print(f"Warning: Could not load image {resource_path(space_data['image'])}. {e}")
                self.space_images[i] = None
                self.subject_images[i] = None

    def calculate_space_rects(self):
        """Create the 28 pygame.Rects for the board layout in a clockwise order to match settings.py."""
        self.space_rects = [None] * 28
        
        corner_size = 120
        total_space_len = self.board_width - 2 * corner_size
        space_len = total_space_len / 6
        
        # Space 0: Start Here (Bottom-left corner)
        self.space_rects[0] = pygame.Rect(self.x, self.y + self.board_height - corner_size, corner_size, corner_size)

        # Spaces 1-6: Bottom Row (moving right)
        for i in range(6):
            x_pos = self.x + corner_size + round(i * space_len)
            width = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+1] = pygame.Rect(x_pos, self.y + self.board_height - corner_size, width, corner_size)

        # Space 7: Bottom-right corner
        self.space_rects[7] = pygame.Rect(self.x + self.board_width - corner_size, self.y + self.board_height - corner_size, corner_size, corner_size)

        # Spaces 8-13: Right Row (moving upwards)
        for i in range(6):
            y_pos = self.y + self.board_height - corner_size - round((i + 1) * space_len)
            height = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+8] = pygame.Rect(self.x + self.board_width - corner_size, y_pos, corner_size, height)

        # Space 14: Top-right corner
        self.space_rects[14] = pygame.Rect(self.x + self.board_width - corner_size, self.y, corner_size, corner_size)

        # Spaces 15-20: Top Row (moving left)
        for i in range(6):
            x_pos = self.x + self.board_width - corner_size - round((i + 1) * space_len)
            width = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+15] = pygame.Rect(x_pos, self.y, width, corner_size)

        # Space 21: Top-left corner
        self.space_rects[21] = pygame.Rect(self.x, self.y, corner_size, corner_size)

        # Spaces 22-27: Left Row (moving downwards)
        for i in range(6):
            y_pos = self.y + corner_size + round(i * space_len)
            height = round((i + 1) * space_len) - round(i * space_len)
            self.space_rects[i+22] = pygame.Rect(self.x, y_pos, corner_size, height)


    def draw(self, surface, players, player_tokens, highlight_spaces=None):
        """Draw the entire board, spaces, and player tokens."""
        pygame.draw.rect(surface, COLOR_BLACK, self.board_rect)
        
        if self.center_image:
            surface.blit(self.center_image, (self.x + 120, self.y + 120))
        
        for i, rect in enumerate(self.space_rects):
            space_data = BOARD_SPACES[i]
            
            # Determine orientation based on index (clockwise)
            orientation = 'bottom'
            if 8 <= i <= 13: orientation = 'right'
            elif 15 <= i <= 20: orientation = 'top'
            elif 22 <= i <= 27: orientation = 'left'

            if space_data["type"] == "corner":
                self.draw_corner_space(surface, rect, space_data, i)
            elif space_data["type"] == "subject":
                self.draw_subject_space(surface, rect, space_data, orientation, i)
            else: # bonus_cell or quiz_cell
                self.draw_event_space(surface, rect, space_data, orientation, i)
            
            if highlight_spaces and i in highlight_spaces:
                s = pygame.Surface(rect.size, pygame.SRCALPHA)
                s.fill(COLOR_HIGHLIGHT)
                surface.blit(s, rect.topleft)
                
        self.draw_ownership(surface, players)
        
        # Draw player tokens from the token objects
        for token in player_tokens:
            token.draw(surface, player_tokens)

    def draw_corner_space(self, surface, rect, space_data, index):
        """Draw a corner space (Start, Haunted, etc.)"""
        img = self.space_images.get(index)
        if img:
            surface.blit(img, rect)
        else: # Fallback
            pygame.draw.rect(surface, COLOR_PURPLE, rect)
            text_surf = FONT_SMALL.render(space_data["name"], True, COLOR_WHITE)
            text_rect = text_surf.get_rect(center=rect.center)
            surface.blit(text_surf, text_rect)
        
        pygame.draw.rect(surface, COLOR_DARK_GREY, rect, 2)

    def _get_rotated_surface(self, rect, orientation):
        """Helper to create a correctly oriented surface for cell content."""
        if orientation in ['left', 'right']:
            return pygame.Surface((rect.height, rect.width), pygame.SRCALPHA)
        else:
            return pygame.Surface(rect.size, pygame.SRCALPHA)

    def _finalize_cell_surface(self, content_surf, orientation):
        """Helper to rotate the cell content surface to its final orientation."""
        if orientation == 'top':
            return pygame.transform.rotate(content_surf, 180)
        elif orientation == 'right':
            return pygame.transform.rotate(content_surf, 90)
        elif orientation == 'left':
            return pygame.transform.rotate(content_surf, -90)
        return content_surf # Bottom orientation needs no rotation

    def draw_subject_space(self, surface, rect, space_data, orientation, index):
        """Draw a subject space, handling rotation and text wrapping."""
        content_surf = self._get_rotated_surface(rect, orientation)
        content_surf.fill(COLOR_BLACK)
        w, h = content_surf.get_size()
        
        # VP Bar (30% height)
        vp_h = h * 0.3
        vp_rect = pygame.Rect(0, 0, w, vp_h)
        pygame.draw.rect(content_surf, space_data['color'], vp_rect)
        vp_text = f"{space_data['vp']} PTS"
        vp_surf = FONT_TINY.render(vp_text, True, COLOR_WHITE)
        vp_text_rect = vp_surf.get_rect(center=vp_rect.center)
        content_surf.blit(vp_surf, vp_text_rect)
        
        main_h = h * 0.7
        
        # Title (wrapped)
        name_rect = pygame.Rect(w * 0.05, vp_h + main_h * 0.05, w * 0.9, main_h * 0.3)
        draw_text_wrapped(content_surf, space_data['name'], FONT_CELL_TITLE, COLOR_WHITE, name_rect, center_align=True)
        
        # Image
        img = self.subject_images.get(index)
        if img:
            img_scaled = pygame.transform.scale(img, (w * 0.7, main_h * 0.4))
            img_rect = img_scaled.get_rect(center=(w/2, vp_h + main_h * 0.45))
            content_surf.blit(img_scaled, img_rect)
        
        # Stat Cost
        self.draw_stat_cost(content_surf, space_data['cost'], (w,h), vp_h + main_h * 0.8)
        
        pygame.draw.rect(content_surf, COLOR_DARK_GREY, content_surf.get_rect(), 2)
        
        final_surf = self._finalize_cell_surface(content_surf, orientation)
        surface.blit(final_surf, rect.topleft)

    def draw_event_space(self, surface, rect, space_data, orientation, index):
        """Draw a Bonus or Quiz space with text wrapping."""
        content_surf = self._get_rotated_surface(rect, orientation)
        content_surf.fill(COLOR_BLACK) 
        w, h = content_surf.get_size()

        # Title (wrapped)
        name_rect = pygame.Rect(w * 0.05, h * 0.05, w * 0.9, h * 0.25)
        draw_text_wrapped(content_surf, space_data['name'], FONT_CELL_TITLE, COLOR_WHITE, name_rect, center_align=True)
        
        # Image
        img = self.subject_images.get(index)
        if img:
            img_scaled = pygame.transform.scale(img, (w * 0.7, h * 0.4))
            img_rect = img_scaled.get_rect(center=(w/2, h * 0.5))
            content_surf.blit(img_scaled, img_rect)
            
        # Description (wrapped)
        desc_rect = pygame.Rect(w * 0.1, h * 0.75, w * 0.8, h * 0.2)
        draw_text_wrapped(content_surf, space_data['description'], FONT_CELL_DESC, COLOR_WHITE, desc_rect, center_align=True)

        pygame.draw.rect(content_surf, COLOR_DARK_GREY, content_surf.get_rect(), 2)
        
        final_surf = self._finalize_cell_surface(content_surf, orientation)
        surface.blit(final_surf, rect.topleft)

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
            
    def draw_ownership(self, surface, players):
        """Draw a small marker on owned properties and a 'x2' indicator."""
        for player in players:
            # Draw ownership bars
            for space_idx in player.owned_subjects:
                if BOARD_SPACES[space_idx]["type"] == "subject":
                    rect = self.space_rects[space_idx]
                    inset = 2  # Match border width
                    
                    # Determine orientation
                    orientation = 'bottom'
                    if 8 <= space_idx <= 13: orientation = 'right'
                    elif 15 <= space_idx <= 20: orientation = 'top'
                    elif 22 <= space_idx <= 27: orientation = 'left'

                    if orientation == 'bottom':
                        marker_rect = pygame.Rect(rect.x + inset, rect.bottom - 8 - inset, rect.width - inset*2, 8)
                    elif orientation == 'right':
                        marker_rect = pygame.Rect(rect.right - 8 - inset, rect.y + inset, 8, rect.height - inset*2)
                    elif orientation == 'top':
                        marker_rect = pygame.Rect(rect.x + inset, rect.y + inset, rect.width - inset*2, 8)
                    else:  # left
                        marker_rect = pygame.Rect(rect.x + inset, rect.y + inset, 8, rect.height - inset*2)
                    
                    pygame.draw.rect(surface, player.color, marker_rect)

            # Draw 'x2' icon on doubled subjects
            for space_idx in player.doubled_subjects:
                rect = self.space_rects[space_idx]
                
                # Create a semi-transparent red background for the icon
                icon_surf = pygame.Surface((28, 28), pygame.SRCALPHA)
                pygame.draw.circle(icon_surf, (*COLOR_RED, 200), (14, 14), 14)

                # Render the 'x2' text
                x2_font = pygame.font.Font(resource_path("assets/font.ttf"), 20)
                x2_surf = x2_font.render("x2", True, COLOR_WHITE)
                x2_rect = x2_surf.get_rect(center=(14, 14))
                icon_surf.blit(x2_surf, x2_rect)
                
                # Position it in the top-right corner of the cell
                surface.blit(icon_surf, (rect.right - 30, rect.top + 2))

    def get_space_at(self, mouse_pos):
        """Return the index of the space at the mouse position, or None."""
        for i, rect in enumerate(self.space_rects):
            if rect.collidepoint(mouse_pos):
                return i
        return None