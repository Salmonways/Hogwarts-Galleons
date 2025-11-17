import pygame
import random
import math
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
        # Strip leading space for the first word on a new line
        if not current_line and test_line.startswith(' '):
            test_line = test_line[1:]

        test_surf = font.render(test_line, True, color)
        if test_surf.get_width() > rect.width:
            lines.append(current_line.strip())
            current_line = word + " "
        else:
            current_line = test_line
            
    lines.append(current_line.strip())
    
    y_offset = rect.y
    line_height = font.get_linesize()
    
    # Optional: vertically center the block of text
    total_height = len(lines) * line_height
    if center_align and total_height < rect.height:
        y_offset += (rect.height - total_height) / 2

    for i, line in enumerate(lines):
        line_surf = font.render(line, True, color)
        if center_align:
            x_pos = rect.centerx - line_surf.get_width() / 2
        else:
            x_pos = rect.x
        surface.blit(line_surf, (x_pos, y_offset))
        y_offset += line_height

class Button:
    """A clickable button class."""
    def __init__(self, x, y, width, height, text, text_font, base_color, hover_color, disabled_color=COLOR_DARK_GREY, text_color=COLOR_BLACK):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.text_font = text_font
        self.base_color = base_color
        self.hover_color = hover_color
        self.disabled_color = disabled_color
        self.text_color = text_color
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
        
        text_color = self.text_color if not self.is_disabled else COLOR_LIGHT_GREY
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

class HouseSelectionUI:
    """Manages the entire House Selection screen UI and logic."""
    def __init__(self, house_images):
        self.house_images = house_images
        self.house_list = list(HOUSES.keys())
        self.house_select_index = 0

        self.background_rect = pygame.Rect(0, 0, 700, 650)
        self.background_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        button_y = self.background_rect.bottom - 70
        self.select_left_button = Button(self.background_rect.centerx - 250, button_y-10, 58, 58, "<", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.select_right_button = Button(self.background_rect.centerx + 200,  button_y-10, 58, 58, ">", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.confirm_house_button = Button(self.background_rect.centerx - 150, button_y-10, 300, 60, "Choose This House", FONT_MEDIUM, COLOR_GREEN, COLOR_WHITE)
        self.back_button = Button(20, SCREEN_HEIGHT - 70, 150, 50, "Back to Menu", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)

    def draw(self, surface, mouse_pos):
        # Draw grey rounded background
        s = pygame.Surface(self.background_rect.size, pygame.SRCALPHA)
        s.fill((*COLOR_DARK_GREY, 220))
        pygame.draw.rect(s, (*COLOR_DARK_GREY, 220), s.get_rect(), border_radius=20)
        surface.blit(s, self.background_rect.topleft)

        title_surf = FONT_TITLE.render("Choose Your House", True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.background_rect.centerx, self.background_rect.top + 50))
        surface.blit(title_surf, title_rect)

        house_name = self.house_list[self.house_select_index]
        house_data = HOUSES[house_name]

        # House Icon
        if self.house_images[house_name]:
            img = self.house_images[house_name]
            img_rect = img.get_rect(center=(self.background_rect.centerx, self.background_rect.top +250))
            surface.blit(img, img_rect)

        # House Title
        house_title_surf = FONT_MEDIUM.render(house_name, True, house_data["color"])
        house_title_rect = house_title_surf.get_rect(center=(self.background_rect.centerx, self.background_rect.top + 450))
        surface.blit(house_title_surf, house_title_rect)

        # Description
        desc_text = f"House Unique Ability: {house_data['ability_desc']}"
        desc_rect = pygame.Rect(0, 0, self.background_rect.width - 100, 120)
        desc_rect.center = (self.background_rect.centerx, self.background_rect.top + 500)
        draw_text_wrapped(surface, desc_text, FONT_SMALL, COLOR_WHITE, desc_rect, center_align=True)

        # Update confirm button color
        self.confirm_house_button.base_color = house_data["color"]
        self.confirm_house_button.text_color = COLOR_BLACK if house_name != "Hufflepuff" else COLOR_WHITE

        self.select_left_button.draw(surface, mouse_pos)
        self.select_right_button.draw(surface, mouse_pos)
        self.confirm_house_button.draw(surface, mouse_pos)
        self.back_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        if self.select_left_button.handle_event(event):
            self.house_select_index = (self.house_select_index - 1) % len(self.house_list)
        if self.select_right_button.handle_event(event):
            self.house_select_index = (self.house_select_index + 1) % len(self.house_list)
        if self.confirm_house_button.handle_event(event):
            return {"type": "confirm", "house": self.house_list[self.house_select_index]}
        if self.back_button.handle_event(event):
            return {"type": "back"}
        return None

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
        
        # Prevent clicks outside the popup from propagating
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None # Consume the event

        if self.close_button.handle_event(event):
            self.is_active = False
            return "closed"
        return None

class MasterSubjectPopup(Popup):
    """Popup to confirm mastering a subject with discount options."""
    def __init__(self):
        super().__init__("Master Subject", "", width=500, height=400)
        
        self.confirm_button = Button(self.x + self.width - 130, self.y + self.height - 60, 120, 50, "Pay Full", FONT_SMALL, COLOR_GREEN, COLOR_GOLD)
        self.back_button = Button(self.x + 10, self.y + self.height - 60, 120, 50, "Back", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        
        self.ravenclaw_button = None
        self.library_button = None
        self.cost = {}
        self.vp = 0

    def activate(self, subject_name, cost, vp, ravenclaw_available, library_pass_available):
        self.title = f"Master {subject_name}?"
        self.cost = cost
        self.vp = vp
        self.is_active = True

        y_pos = self.y + self.height - 120
        if ravenclaw_available:
            self.ravenclaw_button = Button(self.x + 30, y_pos, self.width - 60, 50, "Use Ravenclaw Ability (-1 Wisdom)", FONT_SMALL, COLOR_BLUE, COLOR_WHITE)
            y_pos -= 60
        else:
            self.ravenclaw_button = None
            
        if library_pass_available:
            self.library_button = Button(self.x + 30, y_pos, self.width - 60, 50, "Use Library Pass (-1 Wisdom)", FONT_SMALL, COLOR_PURPLE, COLOR_WHITE)
        else:
            self.library_button = None

    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        super().draw(surface, mouse_pos) # Draws background, title, border

        y_offset = self.y + 100
        cost_title = FONT_SMALL.render("Base Cost:", True, COLOR_WHITE)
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
        if self.ravenclaw_button: self.ravenclaw_button.draw(surface, mouse_pos)
        if self.library_button: self.library_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        if not self.is_active: return None
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

        if self.confirm_button.handle_event(event):
            self.is_active = False
            return {"type": "master_subject_confirm", "choice": "full_price"}
        if self.back_button.handle_event(event):
            self.is_active = False
            return "back"
        if self.ravenclaw_button and self.ravenclaw_button.handle_event(event):
            self.is_active = False
            return {"type": "master_subject_confirm", "choice": "ravenclaw"}
        if self.library_button and self.library_button.handle_event(event):
            self.is_active = False
            return {"type": "master_subject_confirm", "choice": "library"}
        
        return None

class StatCollectPopup(Popup):
    """Popup for choosing and collecting stats."""
    def __init__(self, width=600, height=450):
        super().__init__("Collect Stats", "", width, height)
        
        self.mode = "collect_choice" 
        self.total_to_choose = 0
        self.max_per_stat = 1
        self.player_stats = {}
        self.force_allow = False
        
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

    def activate_mode(self, mode, amount=0, player_stats=None, force_allow=False, max_per_stat=None, title=None):
        self.is_active = True
        self.mode = mode
        self.current_selection = {}
        self.player_stats = player_stats if player_stats else {}
        self.force_allow = force_allow
        
        if title:
            self.title = title
        elif mode == "collect_choice":
            self.title = "Collect Stats"
        elif mode == "gain":
            self.title = f"Gain Exactly {amount} Stats"
        elif mode == "pay" or mode == "lose":
            self.title = f"Pay Exactly {amount} Stats" if mode == "pay" else f"Lose Exactly {amount} Stats"
        else:
            self.title = "Stat Selection"

        if mode == "collect_choice":
            self.message = "Choose your collection method:"
        elif mode == "gain":
            self.message = "Choose any mix of stats to gain:"
            self.total_to_choose = amount
            self.max_per_stat = max_per_stat if max_per_stat is not None else amount
            self._create_stat_buttons()
        elif mode == "pay" or mode == "lose":
            self.message = "Choose stats to pay:" if mode == "pay" else "Choose stats to lose:"
            self.total_to_choose = amount
            self.max_per_stat = max_per_stat if max_per_stat is not None else amount
            self._create_stat_buttons()
        else:
            self.message = f"Choose {amount} stats."
            self.total_to_choose = amount
            self.max_per_stat = max_per_stat if max_per_stat is not None else amount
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

        # Update button state before processing events
        if self.mode != "collect_choice":
            total_selected = sum(self.current_selection.values())
            self.confirm_button.is_disabled = total_selected != self.total_to_choose
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

        if self.mode == "collect_choice":
            if self.choice_2_same.handle_event(event):
                self.activate_mode("gain_same", amount=2, max_per_stat=2, title="Gain +2 of the Same Stat")
                return None
            if self.choice_3_diff.handle_event(event):
                self.activate_mode("gain", amount=3, max_per_stat=1)
                return None
            if self.back_button.handle_event(event):
                self.is_active = False
                return "back"
        else:
            if self.confirm_button.handle_event(event):
                if not self.confirm_button.is_disabled:
                    self.is_active = False
                    return {"type": "stats_chosen", "stats": self.current_selection}
            
            if self.back_button.handle_event(event):
                # If we are in a sub-mode of 'gain', go back to the main choice.
                if self.mode in ["gain", "gain_same"]:
                    self.activate_mode("collect_choice")
                    return None
                else: # For 'pay' or other modes, just close.
                    self.is_active = False
                    return "back"

            for stat, btns in self.buttons.items():
                if btns["plus"].handle_event(event):
                    if self.mode == "gain_same":
                        self.current_selection = {stat: 2}
                        break  # Action is done for this event
                    
                    total_selected = sum(self.current_selection.values())
                    current_count = self.current_selection.get(stat, 0)
                    if total_selected < self.total_to_choose and current_count < self.max_per_stat:
                        if self.mode == "pay" and not self.force_allow and current_count >= self.player_stats.get(stat, 0):
                            continue
                        self.current_selection[stat] = current_count + 1
                                
                if btns["minus"].handle_event(event):
                    if self.mode == "gain_same":
                        self.current_selection = {}
                        break # Action is done for this event

                    current_count = self.current_selection.get(stat, 0)
                    if current_count > 0:
                        self.current_selection[stat] -= 1
                        if self.current_selection[stat] == 0:
                            del self.current_selection[stat]
        return None

class RentPopup(Popup):
    """A popup for handling rent payment with conditional options."""
    def __init__(self, width=500, height=350):
        super().__init__("Rent Due", "", width, height)
        self.pay_button = None
        self.ability_button = None
        self.shield_button = None

    def activate(self, rent_amount, hufflepuff_available, shield_available):
        self.message = f"You must pay {rent_amount} stats."
        self.is_active = True
        
        y_pos = self.y + self.height - 160
        
        self.pay_button = Button(self.x + 30, y_pos, self.width - 60, 50, "Pay Stats", FONT_SMALL, COLOR_RED, COLOR_WHITE)
        y_pos += 60

        if hufflepuff_available:
            self.ability_button = Button(self.x + 30, y_pos, self.width - 60, 50, "Use Hufflepuff Ability (Ignore Rent)", FONT_SMALL, HOUSES["Hufflepuff"]["color"], COLOR_WHITE)
            y_pos += 60
        else:
            self.ability_button = None
            
        if shield_available:
            self.shield_button = Button(self.x + 30, y_pos, self.width - 60, 50, "Use Shield Charm (Ignore Rent)", FONT_SMALL, COLOR_PURPLE, COLOR_WHITE)
        else:
            self.shield_button = None

    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        # We don't call super().draw() because we have custom button layout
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

        if self.pay_button: self.pay_button.draw(surface, mouse_pos)
        if self.ability_button: self.ability_button.draw(surface, mouse_pos)
        if self.shield_button: self.shield_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        if not self.is_active: return None
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

        if self.pay_button and self.pay_button.handle_event(event):
            self.is_active = False
            return {"type": "rent_choice", "choice": "pay"}
        if self.ability_button and self.ability_button.handle_event(event):
            self.is_active = False
            return {"type": "rent_choice", "choice": "hufflepuff_ability"}
        if self.shield_button and self.shield_button.handle_event(event):
            self.is_active = False
            return {"type": "rent_choice", "choice": "shield_charm"}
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
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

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
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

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
        # Don't call super().draw() to avoid drawing the generic close button
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)

        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)

        msg_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, self.height - 220)
        draw_text_wrapped(surface, self.message, FONT_SMALL, COLOR_WHITE, msg_rect, center_align=True)
        
        self.choice1_btn.draw(surface, mouse_pos)
        self.choice2_btn.draw(surface, mouse_pos)
        
    def handle_event(self, event):
        if not self.is_active: return None
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

        if self.choice1_btn.handle_event(event):
            self.is_active = False
            return {"type": "bonus_choice", "choice": "choice1"}
        if self.choice2_btn.handle_event(event):
            self.is_active = False
            return {"type": "bonus_choice", "choice": "choice2"}
        return None
        
class TargetPlayerPopup(Popup):
    """A bonus card popup to target other players."""
    def __init__(self, width=500, height=400):
        super().__init__("Choose a Target", "", width, height)
        self.targets = []
        self.target_buttons = []

    def activate(self, title, effect, targets):
        super().activate(title, effect)
        self.targets = targets
        self.target_buttons = []
        y_pos = self.y + 200
        for p in self.targets:
            btn = Button(self.x + 50, y_pos, self.width - 100, 50, p.house_name, FONT_SMALL, p.color, COLOR_WHITE)
            self.target_buttons.append(btn)
            y_pos += 60

    def draw(self, surface, mouse_pos):
        if not self.is_active: return

        # Draw background and title
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)
        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)

        # Draw message in a specific area
        msg_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, 120)
        draw_text_wrapped(surface, self.message, FONT_SMALL, COLOR_WHITE, msg_rect, center_align=True)

        # Draw buttons
        for btn in self.target_buttons:
            btn.draw(surface, mouse_pos)
        
    def handle_event(self, event):
        if not self.is_active: return None
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

        for i, btn in enumerate(self.target_buttons):
            if btn.handle_event(event):
                self.is_active = False
                return {"type": "bonus_target", "target": self.targets[i]}
        return None

class FelixFelicisPopup(Popup):
    """A popup for the Felix Felicis effect to choose dice rolls."""
    def __init__(self):
        super().__init__("Felix Felicis", "Choose your roll for the first die.", width=500, height=400)
        self.buttons = []
        self.selected_value = None
        
        btn_width, btn_height = 80, 60
        btn_padding = 20
        start_x = self.rect.centerx - (3 * btn_width + 2 * btn_padding) / 2
        
        # Reposition buttons to prevent overlap
        y1 = self.y + 140
        y2 = y1 + btn_height + btn_padding

        for i in range(1, 4): # Buttons 1, 2, 3
            x = start_x + (i-1) * (btn_width + btn_padding)
            self.buttons.append(Button(x, y1, btn_width, btn_height, str(i), FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD))
        for i in range(4, 7): # Buttons 4, 5, 6
            x = start_x + (i-4) * (btn_width + btn_padding)
            self.buttons.append(Button(x, y2, btn_width, btn_height, str(i), FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD))

        self.confirm_button = Button(self.x + self.width - 130, self.y + self.height - 70, 120, 50, "Confirm", FONT_SMALL, COLOR_GREEN, COLOR_GOLD)

    def activate(self, die_number):
        self.is_active = True
        self.selected_value = None
        self.message = f"Choose your roll for die #{die_number}."

    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        
        # Draw background and title from parent
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        pygame.draw.rect(surface, COLOR_DARK_GREY, self.rect, border_radius=15)
        pygame.draw.rect(surface, COLOR_GOLD, self.rect, 5, border_radius=15)
        title_surf = FONT_MEDIUM.render(self.title, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.y + 40))
        surface.blit(title_surf, title_rect)

        # Draw message in a specific area to avoid overlap
        msg_rect = pygame.Rect(self.x + 20, self.y + 80, self.width - 40, 50)
        draw_text_wrapped(surface, self.message, FONT_SMALL, COLOR_WHITE, msg_rect, center_align=True)

        for btn in self.buttons:
            if self.selected_value and btn.text == str(self.selected_value):
                btn.base_color = COLOR_GOLD
            else:
                btn.base_color = COLOR_LIGHT_GREY
            btn.draw(surface, mouse_pos)
        
        self.confirm_button.is_disabled = self.selected_value is None
        self.confirm_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        if not self.is_active: return None
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

        for btn in self.buttons:
            if btn.handle_event(event):
                self.selected_value = int(btn.text)
                return None # Consume event, wait for confirm

        if self.confirm_button.handle_event(event):
            if not self.confirm_button.is_disabled:
                self.is_active = False
                return {"type": "felix_roll", "value": self.selected_value}
        return None


class GameOverPopup(Popup):
    """Popup to display final scores and offer rematch."""
    def __init__(self):
        super().__init__("Game Over!", "", width=600, height=500)
        self.scores = []
        self.rematch_button = Button(self.x + self.width - 160, self.y + self.height - 70, 150, 60, "Rematch", FONT_SMALL, COLOR_GREEN, COLOR_GOLD)
        self.menu_button = Button(self.x + 10, self.y + self.height - 70, 150, 60, "Main Menu", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)

    def activate(self, scores):
        self.is_active = True
        self.scores = scores

    def draw(self, surface, mouse_pos):
        if not self.is_active: return
        super().draw(surface, mouse_pos)

        y_offset = self.y + 100
        for i, score_data in enumerate(self.scores):
            player = score_data['player']
            rank_text = f"{i+1}."
            name_text = f"{player.house_name}"
            score_text = f"{score_data['total']} PTS"
            details_text = f"(VP: {score_data['vp']} + Stats: {score_data['stats']})"

            rank_surf = FONT_MEDIUM.render(rank_text, True, COLOR_GOLD)
            name_surf = FONT_MEDIUM.render(name_text, True, player.color)
            score_surf = FONT_MEDIUM.render(score_text, True, COLOR_WHITE)
            details_surf = FONT_SMALL.render(details_text, True, COLOR_LIGHT_GREY)

            surface.blit(rank_surf, (self.x + 30, y_offset))
            surface.blit(name_surf, (self.x + 80, y_offset))
            surface.blit(score_surf, (self.x + 350, y_offset))
            surface.blit(details_surf, (self.x + 80, y_offset + 35))
            y_offset += 80

        self.rematch_button.draw(surface, mouse_pos)
        self.menu_button.draw(surface, mouse_pos)

    def handle_event(self, event):
        if not self.is_active: return None
        
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return None

        if self.rematch_button.handle_event(event):
            self.is_active = False
            return {"type": "game_over_choice", "choice": "rematch"}
        if self.menu_button.handle_event(event):
            self.is_active = False
            return {"type": "game_over_choice", "choice": "main_menu"}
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
        """Add a new message to the log and print to terminal."""
        print(f"LOG: {text}")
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

    def clear(self):
        self.messages = []
        self.scroll_y = 0

    def draw(self, surface):
        """Draw the log messages in the panel."""
        log_surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        log_surface.fill((0, 0, 0, 0)) 
        
        y_pos = 5
        if self.scroll_y + self.max_lines_visible > len(self.messages):
            self.scroll_y = max(0, len(self.messages) - self.max_lines_visible)

        visible_messages = self.messages[self.scroll_y : self.scroll_y + self.max_lines_visible]
        
        for text, color in visible_messages:
            if y_pos >= self.rect.height - 5: break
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

class Particle:
    """A single particle for effects like confetti."""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-200, 200)
        self.vy = random.uniform(-400, -100)
        self.gravity = 800
        self.lifetime = random.uniform(0.5, 1.5)
        self.size = random.randint(3, 7)

    def update(self, dt):
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.size, self.size))


CONFETTI_COLORS = [house['color'] for house in HOUSES.values()]


class DiceAnimation:
    """Handles the dice rolling animation."""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.anim_type = "DICE"
        self.is_finished = True
        self.particles = []

    def start(self, d1, d2):
        self.is_finished = False
        self.d1_final = d1
        self.d2_final = d2
        self.total = d1 + d2
        self.duration = 2.0
        self.timer = 0
        
        self.d1_timer = 0.5
        self.d2_timer = 1.0
        self.total_timer = 1.5
        self.confetti_timer = 1.55

        self.d1_val, self.d2_val, self.total_val = 0, 0, 0
        self.vibrate_offset = 0
        self.particles = []

    def update(self, dt):
        if self.is_finished: return
        self.timer += dt

        self.vibrate_offset = random.randint(-2, 2) if self.timer < self.duration - 0.2 else 0

        if self.timer < self.d1_timer: self.d1_val = random.randint(1, 6)
        else: self.d1_val = self.d1_final
        
        if self.timer < self.d2_timer: self.d2_val = random.randint(1, 6)
        else: self.d2_val = self.d2_final

        if self.timer >= self.total_timer: self.total_val = self.total
        
        if self.confetti_timer <= self.timer < self.confetti_timer + 0.1:
            for _ in range(50):
                self.particles.append(Particle(self.x + 180, self.y + 15, random.choice(CONFETTI_COLORS)))

        for p in self.particles: p.update(dt)
        self.particles = [p for p in self.particles if p.lifetime > 0]

        if self.timer >= self.duration:
            self.is_finished = True

    def draw(self, surface):
        if self.is_finished: return
        
        roll_text = "Roll:"
        d1_text = f"{self.d1_val}"
        plus_text = "+"
        d2_text = f"{self.d2_val}"
        eq_text = "="
        total_text = f"{self.total_val}"

        x_offset = self.x
        
        roll_surf = FONT_SMALL.render(roll_text, True, COLOR_WHITE)
        surface.blit(roll_surf, (x_offset, self.y + self.vibrate_offset))
        x_offset += roll_surf.get_width() + 10

        d1_surf = FONT_SMALL.render(d1_text, True, COLOR_WHITE)
        surface.blit(d1_surf, (x_offset, self.y))
        x_offset += d1_surf.get_width() + 10

        if self.timer >= self.d1_timer:
            plus_surf = FONT_SMALL.render(plus_text, True, COLOR_WHITE)
            surface.blit(plus_surf, (x_offset, self.y))
            x_offset += plus_surf.get_width() + 10

        if self.timer >= self.d1_timer:
            d2_surf = FONT_SMALL.render(d2_text, True, COLOR_WHITE)
            surface.blit(d2_surf, (x_offset, self.y))
            x_offset += d2_surf.get_width() + 10

        if self.timer >= self.d2_timer:
            eq_surf = FONT_SMALL.render(eq_text, True, COLOR_WHITE)
            surface.blit(eq_surf, (x_offset, self.y))
            x_offset += eq_surf.get_width() + 10

        if self.timer >= self.total_timer:
            total_surf = FONT_SMALL.render(total_text, True, COLOR_GOLD)
            surface.blit(total_surf, (x_offset, self.y))

        for p in self.particles: p.draw(surface)

class PlayerToken:

    """Manages the animation and drawing of a single player's token."""

    def __init__(self, player, space_rects):

        self.player = player

        self.space_rects = space_rects

        self.anim_type = "TOKEN_MOVE"

        self.is_finished = True

        

        self.pixel_pos = pygame.Vector2(self.space_rects[self.player.position].center)

        self.move_path = []

        self.target_pixel_pos = None

        self.speed = 450  # Increased speed for quicker cell-to-cell travel

        self.move_type = 'teleport'

        

        self.pause_duration = 0.3  # 300 ms

        self.pause_timer = 0



    def start_move(self, path, move_type='dice'):

        self.move_type = move_type

        if not path:

            self.is_finished = True

            return

            

        if self.move_type == 'teleport':

            # For teleports, just snap to the final destination

            final_destination_idx = path[-1]

            self.pixel_pos = pygame.Vector2(self.space_rects[final_destination_idx].center)

            self.is_finished = True

            return



        self.is_finished = False

        self.move_path = path

        self.pause_timer = 0

        self._set_next_target()



    def _set_next_target(self):

        if not self.move_path:

            self.target_pixel_pos = None

            self.is_finished = True

            return

        

        next_space_index = self.move_path.pop(0)

        self.target_pixel_pos = pygame.Vector2(self.space_rects[next_space_index].center)



    def update(self, dt=None):

        if self.is_finished or not self.target_pixel_pos:

            return



        if dt is None:

            dt = 1/FPS



        # Handle pause logic

        if self.pause_timer > 0:

            self.pause_timer -= dt

            if self.pause_timer <= 0:

                self._set_next_target()

            return



        direction = self.target_pixel_pos - self.pixel_pos

        distance = direction.length()



        if distance < self.speed * dt:

            self.pixel_pos = self.target_pixel_pos

            # If it's a dice move and there are more cells to visit, pause

            if self.move_type == 'dice' and self.move_path:

                self.pause_timer = self.pause_duration

            else:

                self._set_next_target()

        else:

            self.pixel_pos += direction.normalize() * self.speed * dt



    def draw(self, surface, player_tokens):

        num_on_space = 0

        for p_token in player_tokens:

             if p_token.player.position == self.player.position:

                 num_on_space += 1

        

        offset_x = (self.player.turn_order % 2) * 15 - 7

        offset_y = (self.player.turn_order // 2) * 15 - 7



        final_pos = (self.pixel_pos.x + offset_x, self.pixel_pos.y + offset_y)



        pygame.draw.circle(surface, self.player.color, final_pos, 10)

        pygame.draw.circle(surface, COLOR_WHITE, final_pos, 10, 2)
