import pygame
from settings import *
from settings import KEY_TRANSLATION

# Helper function for wrapping text
def draw_text_wrapped(surface, text, font, color, rect, center_align=False):
    """Draw text, wrapping it to fit inside the given rect."""
    words = text.split(' ')
    lines = []
    current_line = ""
    
    for word in words:
        test_line = current_line + word + " "
        test_surf = font.render(test_line, True, color)
        if test_surf.get_width() > rect.width:
            lines.append(current_line)
            current_line = word + " "
        else:
            current_line = test_line
            
    lines.append(current_line)
    
    y_offset = rect.y
    for i, line in enumerate(lines):
        line_surf = font.render(line, True, color)
        if center_align:
            x_pos = rect.centerx - line_surf.get_width() / 2
        else:
            x_pos = rect.x
        surface.blit(line_surf, (x_pos, y_offset))
        y_offset += font.get_linesize()

class Button:
    """A clickable button class."""
    def __init__(self, x, y, width, height, text, text_font, base_color, hover_color, disabled_color=COLOR_DARK_GREY):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.text_font = text_font
        self.base_color = base_color
        self.hover_color = hover_color
        self.disabled_color = disabled_color
        self.current_color = base_color
        self.is_hovered = False
        self.is_disabled = False

    def draw(self, surface, mouse_pos):
        """Draw the button on the surface."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
        if self.is_disabled:
            self.current_color = self.disabled_color
        elif self.is_hovered:
            self.current_color = self.hover_color
        else:
            self.current_color = self.base_color
            
        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=10)
        
        text_color = COLOR_BLACK if not self.is_disabled else COLOR_LIGHT_GREY
        text_surf = self.text_font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        """Handle mouse events."""
        if self.is_disabled:
            return False
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered and event.button == 1:
                return True
        return False

class Popup:
    """A generic popup window."""
    def __init__(self, title, message, width=500, height=300):
        self.width = width
        self.height = height
        self.x = (SCREEN_WIDTH - width) // 2
        self.y = (SCREEN_HEIGHT - height) // 2
        self.rect = pygame.Rect(self.x, self.y, width, height)
        
        self.title = title
        self.message = message
        
        self.close_button = Button(
            self.x + width - 110, self.y + height - 60, 100, 50,
            "OK", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        self.is_active = False

    def activate(self, title, message):
        """Set the popup content and show it."""
        self.title = title
        self.message = message
        self.is_active = True

    def draw(self, surface, mouse_pos):
        """Draw the popup if it's active."""
        if not self.is_active:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)

        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)

        msg_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, self.height - 150)
        draw_text_wrapped(surface, self.message, FONT_SMALL, COLOR_WHITE, msg_rect, center_align=True)

        self.close_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        """Handle events for the popup."""
        if not self.is_active:
            return None
        
        if self.close_button.handle_event(event):
            self.is_active = False
            return "closed"
        return None

class MasterSubjectPopup(Popup):
    """Popup to confirm mastering a subject."""
    def __init__(self):
        super().__init__("Master Subject", "", width=500, height=350)
        
        self.confirm_button = Button(
            self.x + self.width - 130, self.y + self.height - 60, 120, 50,
            "Confirm", FONT_SMALL, COLOR_GREEN, COLOR_GOLD
        )
        self.back_button = Button(
            self.x + 10, self.y + self.height - 60, 120, 50,
            "Back", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        self.cost = {}
        self.vp = 0

    def activate(self, subject_name, cost, vp):
        self.title = f"Master {subject_name}?"
        self.cost = cost
        self.vp = vp
        self.is_active = True

    def draw(self, surface, mouse_pos):
        if not self.is_active:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)

        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)

        y_offset = self.y + 100
        cost_title = FONT_SMALL.render("Cost:", True, COLOR_WHITE)
        surface.blit(cost_title, (self.x + 40, y_offset))
        y_offset += 40
        
        for stat_key, value in self.cost.items():
            stat_name = KEY_TRANSLATION.get(stat_key, stat_key)
            stat_color = STAT_COLORS.get(stat_name, COLOR_WHITE)
            cost_text = f"{stat_name}: {value}"
            cost_surf = FONT_SMALL.render(cost_text, True, stat_color)
            surface.blit(cost_surf, (self.x + 60, y_offset))
            y_offset += 30
            
        y_offset += 20
        vp_text = f"Gain: {self.vp} VP"
        vp_surf = FONT_SMALL.render(vp_text, True, COLOR_GOLD)
        surface.blit(vp_surf, (self.x + 40, y_offset))

        self.confirm_button.draw(surface, mouse_pos)
        self.back_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        if not self.is_active:
            return None
        
        if self.confirm_button.handle_event(event):
            self.is_active = False
            return {"type": "master_subject_confirm"}
            
        if self.back_button.handle_event(event):
            self.is_active = False
            return "back" 
        
        return None

class StatCollectPopup(Popup):
    """Popup for choosing and collecting stats."""
    def __init__(self, width=600, height=450):
        super().__init__("Collect Stats", "", width, height)
        
        self.mode = "collect_choice" 
        self.total_to_choose = 0
        self.max_per_stat = 1
        self.allow_different = True
        self.player_stats = {}
        
        self.current_selection = {}
        self.buttons = {}
        self.confirm_button = Button(self.x + width - 130, self.y + height - 60, 120, 50, "Confirm", FONT_SMALL, COLOR_GREEN, COLOR_GOLD)
        self.back_button = Button(self.x + 10, self.y + height - 60, 120, 50, "Back", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        
        self.choice_2_same = Button(self.x + 50, self.y + 150, 240, 60, "2 of Same Stat", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.choice_3_diff = Button(self.x + 310, self.y + 150, 240, 60, "3 Different Stats", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        
        self.stat_names = ["Courage", "Loyalty", "Wisdom", "Ambitious"]
        self.stat_buttons_y = self.y + 140
        
    def _create_stat_buttons(self):
        self.buttons = {}
        y_pos = self.stat_buttons_y
        for stat in self.stat_names:
            plus_btn = Button(self.x + self.width - 120, y_pos - 10, 40, 40, "+", FONT_MEDIUM, STAT_COLORS[stat], COLOR_GOLD)
            minus_btn = Button(self.x + self.width - 180, y_pos - 10, 40, 40, "-", FONT_MEDIUM, STAT_COLORS[stat], COLOR_GOLD)
            self.buttons[stat] = {"plus": plus_btn, "minus": minus_btn}
            y_pos += 50

    def activate_mode(self, mode, amount=0, player_stats=None):
        self.is_active = True
        self.mode = mode
        self.current_selection = {}
        self.player_stats = player_stats if player_stats else {}
        
        if mode == "collect_choice":
            self.title = "Collect Stats"
            self.message = "Choose your collection method:"
        elif mode == "gain":
            self.title = f"Gain {amount} Stats"
            self.message = "Choose stats to gain:"
            self.total_to_choose = amount
            self.max_per_stat = amount
            self.allow_different = True
            self._create_stat_buttons()
        elif mode == "lose" or mode == "pay":
            self.title = f"Lose {amount} Stats" if mode == "lose" else f"Pay {amount} Stats"
            self.message = "Choose stats to lose/pay:"
            self.total_to_choose = amount
            self.max_per_stat = amount
            self.allow_different = True
            self._create_stat_buttons()
        elif mode == "collect_2_same":
            self.title = "Gain 2 Same Stats"
            self.message = "Choose 2 of one stat:"
            self.total_to_choose = 2
            self.max_per_stat = 2
            self.allow_different = False
            self._create_stat_buttons()
        elif mode == "collect_3_diff":
            self.title = "Gain 3 Different Stats"
            self.message = "Choose 3 different stats:"
            self.total_to_choose = 3
            self.max_per_stat = 1
            self.allow_different = True
            self._create_stat_buttons()
        elif mode == "swap_give" or mode == "swap_receive":
            self.title = f"Give {amount} Stats" if mode == "swap_give" else f"Receive {amount} Stats"
            self.message = "Choose stats to exchange:"
            self.total_to_choose = amount
            self.max_per_stat = amount
            self.allow_different = True
            self._create_stat_buttons()
            
    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)
        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)

        msg_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, 60)
        draw_text_wrapped(surface, self.message, FONT_SMALL, COLOR_WHITE, msg_rect, center_align=True)

        if self.mode == "collect_choice":
            self.choice_2_same.draw(surface, mouse_pos)
            self.choice_3_diff.draw(surface, mouse_pos)
            self.back_button.draw(surface, mouse_pos)
        else:
            y_pos = self.stat_buttons_y
            for stat in self.stat_names:
                stat_surf = FONT_SMALL.render(stat, True, STAT_COLORS[stat])
                surface.blit(stat_surf, (self.x + 40, y_pos))
                
                count = self.current_selection.get(stat, 0)
                count_surf = FONT_MEDIUM.render(str(count), True, COLOR_WHITE)
                surface.blit(count_surf, (self.x + self.width - 230, y_pos - 5))
                
                self.buttons[stat]["plus"].draw(surface, mouse_pos)
                self.buttons[stat]["minus"].draw(surface, mouse_pos)
                y_pos += 50
                
            total_selected = sum(self.current_selection.values())
            self.confirm_button.is_disabled = total_selected != self.total_to_choose
            self.confirm_button.draw(surface, mouse_pos)
            self.back_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        if not self.is_active: return None
        
        # BUG 4 & 6 FIX: Refactored event handling
        if self.mode == "collect_choice":
            if self.choice_2_same.handle_event(event):
                self.activate_mode("collect_2_same")
                return None # Stay in popup
            if self.choice_3_diff.handle_event(event):
                self.activate_mode("collect_3_diff")
                return None # Stay in popup
            if self.back_button.handle_event(event):
                self.is_active = False
                return "back" # Return to action phase
        else: # In a stat selection mode
            if self.confirm_button.handle_event(event):
                if not self.confirm_button.is_disabled:
                    self.is_active = False
                    return {"type": "stats_chosen", "stats": self.current_selection}
            
            # If back button is clicked in a sub-menu, go to main choice menu
            if self.back_button.handle_event(event):
                if self.mode in ["collect_2_same", "collect_3_diff"]:
                    self.activate_mode("collect_choice")
                    return None # Stay in popup
                else: # For all other modes (gain, pay, etc.), just close
                    self.is_active = False
                    return "closed"

            # Handle stat button clicks
            total_selected = sum(self.current_selection.values())
            for stat, btns in self.buttons.items():
                if btns["plus"].handle_event(event):
                    current_count = self.current_selection.get(stat, 0)
                    if total_selected < self.total_to_choose and current_count < self.max_per_stat:
                        # BUG 5 FIX: Remove stat check for 'pay' mode
                        if self.mode in ["lose", "swap_give"] and current_count >= self.player_stats.get(stat, 0):
                            continue # Don't allow losing more than you have
                        
                        if not self.allow_different and any(self.current_selection) and stat not in self.current_selection:
                            continue # Enforce same stat
                            
                        self.current_selection[stat] = current_count + 1
                                
                if btns["minus"].handle_event(event):
                    current_count = self.current_selection.get(stat, 0)
                    if current_count > 0:
                        self.current_selection[stat] -= 1
                        if self.current_selection[stat] == 0:
                            del self.current_selection[stat]
        return None

class QuizPopup(Popup):
    """Popup for asking a quiz question."""
    def __init__(self):
        super().__init__("Quiz Time!", "", width=700, height=500)
        self.question = {}
        self.answer_buttons = []
        
    def activate_quiz(self, question):
        self.is_active = True
        self.question = question
        self.answer_buttons = []
        y_pos = self.y + 150
        for i, option in enumerate(question["o"]):
            btn = Button(self.x + 50, y_pos, self.width - 100, 50, 
                         f"{chr(65+i)}) {option}", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
            self.answer_buttons.append(btn)
            y_pos += 60
            
    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        super().draw(surface, mouse_pos)
        
        q_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, 60)
        draw_text_wrapped(surface, self.question.get("q", ""), FONT_SMALL, COLOR_WHITE, q_rect, center_align=True)
        
        for btn in self.answer_buttons:
            btn.draw(surface, mouse_pos)
            
    def handle_event(self, event):
        if not self.is_active: return None
        
        for i, btn in enumerate(self.answer_buttons):
            if btn.handle_event(event):
                self.is_active = False
                is_correct = (i == self.question.get("correct", -1))
                return {"type": "quiz_result", "correct": is_correct}
        return None

class BonusCardPopup(Popup):
    """A simple popup that just displays card info."""
    def __init__(self, title, effect, width=500, height=300):
        super().__init__(title, effect, width, height)
    
    def handle_event(self, event):
        if not self.is_active: return None
        if self.close_button.handle_event(event):
            self.is_active = False
            return "bonus_simple_closed"
        return None

class ChoiceBonusPopup(Popup):
    """A bonus card popup with two choices."""
    def __init__(self, width=500, height=350):
        super().__init__("Bonus!", "", width, height)
        self.choice1_btn = Button(self.x + 30, self.y + height - 120, 200, 70, "Choice 1", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.choice2_btn = Button(self.x + width - 230, self.y + height - 120, 200, 70, "Choice 2", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)

    def activate(self, title, effect, choice1_text, choice2_text):
        super().activate(title, effect)
        self.choice1_btn.text = choice1_text
        self.choice2_btn.text = choice2_text

    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)
        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)
        msg_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, self.height - 200)
        draw_text_wrapped(surface, self.message, FONT_SMALL, COLOR_WHITE, msg_rect, center_align=True)
        
        self.choice1_btn.draw(surface, mouse_pos)
        self.choice2_btn.draw(surface, mouse_pos)
        
    def handle_event(self, event):
        if not self.is_active: return None
        if self.choice1_btn.handle_event(event):
            self.is_active = False
            return {"type": "bonus_choice", "choice": "choice1"}
        if self.choice2_btn.handle_event(event):
            self.is_active = False
            return {"type": "bonus_choice", "choice": "choice2"}
        return None
        
class TargetPlayerPopup(Popup):
    """A bonus card popup to target left or right player."""
    def __init__(self, width=500, height=350):
        super().__init__("Bonus!", "", width, height)
        self.p_left = None
        self.p_right = None
        self.left_btn = Button(self.x + 30, self.y + height - 120, 200, 70, "Left Player", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.right_btn = Button(self.x + width - 230, self.y + height - 120, 200, 70, "Right Player", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)

    def activate(self, title, effect, p_left, p_right):
        super().activate(title, effect)
        self.p_left = p_left
        self.p_right = p_right
        self.left_btn.text = f"Left: {p_left.house_name}"
        self.right_btn.text = f"Right: {p_right.house_name}"
        self.left_btn.base_color = p_left.color
        self.right_btn.base_color = p_right.color

    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)
        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)
        msg_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, self.height - 200)
        draw_text_wrapped(surface, self.message, FONT_SMALL, COLOR_WHITE, msg_rect, center_align=True)

        self.left_btn.draw(surface, mouse_pos)
        self.right_btn.draw(surface, mouse_pos)
        
    def handle_event(self, event):
        if not self.is_active: return None
        if self.left_btn.handle_event(event):
            self.is_active = False
            return {"type": "bonus_target", "target": self.p_left}
        if self.right_btn.handle_event(event):
            self.is_active = False
            return {"type": "bonus_target", "target": self.p_right}
        return None

class LogPanel:
    """A scrollable panel for game logs."""
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.messages = []
        self.scroll_y = 0
        self.line_height = FONT_LOG.get_linesize()
        self.max_lines_visible = (self.rect.height - 10) // self.line_height
        
    def add_message(self, text, color=COLOR_WHITE):
        """Add a new message to the log."""
        wrapped_lines = []
        words = text.split(' ')
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            test_surf = FONT_LOG.render(test_line, True, color)
            if test_surf.get_width() > self.rect.width - 20:
                wrapped_lines.append((current_line, color))
                current_line = word + " "
            else:
                current_line = test_line
        wrapped_lines.append((current_line, color))
        
        self.messages.extend(wrapped_lines)
        self.scroll_y = max(0, len(self.messages) - self.max_lines_visible)

    def draw(self, surface):
        """Draw the log messages in the panel."""
        log_surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        log_surface.fill((0, 0, 0, 0)) 
        
        y_pos = 5
        visible_messages = self.messages[self.scroll_y : self.scroll_y + self.max_lines_visible]
        
        for text, color in visible_messages:
            if y_pos >= self.rect.height - 5:
                break
            
            line_surf = FONT_LOG.render(text, True, color)
            log_surface.blit(line_surf, (5, y_pos))
            y_pos += self.line_height
            
        surface.blit(log_surface, self.rect.topleft)

    def handle_event(self, event):
        """Handle mouse wheel scrolling."""
        if event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll_y -= event.y
                self.scroll_y = max(0, min(self.scroll_y, len(self.messages) - self.max_lines_visible))