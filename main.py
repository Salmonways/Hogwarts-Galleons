# main.py
import pygame
import sys
import random
import time
import os 
import glob 

from settings import *
from ui_elements import (
    Button, Popup, StatCollectPopup, QuizPopup, LogPanel,
    BonusCardPopup, ChoiceBonusPopup, TargetPlayerPopup, MasterSubjectPopup,draw_text_wrapped
)
from player import Player
from game_board import GameBoard

SONG_END = pygame.USEREVENT + 1

class Game:
    """Main game class that manages the game state and loop."""
    
    def __init__(self):
        pygame.init()
        pygame.mixer.init() 
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()
        
        self.game_state = "MAIN_MENU"
        
        self.players = []
        self.human_player_house = None
        self.current_player_index = 0
        self.turn_order_houses = []
        
        self.first_player_index = 0 
        self.game_end_triggered = False
        self.final_turns_remaining = 0
        
        self.load_assets()
        
        self.board = GameBoard(303, 4) 
        self.left_panel_rect = pygame.Rect(5, 5, 293, SCREEN_HEIGHT - 10)
        self.right_panel_rect = pygame.Rect(1068, 5, 293, SCREEN_HEIGHT - 10)
        
        self.top_right_panel_rect = pygame.Rect(
            self.right_panel_rect.x, self.right_panel_rect.y,
            self.right_panel_rect.width, self.right_panel_rect.height * 0.5 - 5
        )
        self.bottom_right_panel_rect = pygame.Rect(
            self.right_panel_rect.x, self.top_right_panel_rect.bottom + 10,
            self.right_panel_rect.width, self.top_right_panel_rect.height
        )
        
        self.setup_ui()
        
        self.generic_popup = Popup("Title", "Message")
        self.stat_collect_popup = StatCollectPopup()
        self.quiz_popup = QuizPopup()
        self.master_subject_popup = MasterSubjectPopup()
        self.bonus_simple_popup = BonusCardPopup("Title", "Effect")
        self.bonus_choice_popup = ChoiceBonusPopup()
        self.bonus_target_popup = TargetPlayerPopup()
        self.active_popup = None
        
        self.dice_roll = (0, 0)
        self.current_turn_state = "START" 
        self.human_player = None 
        self.reroll_flag = False
        self.highlighted_space = None 
        
        self.ai_action_timer = 0
        self.ai_delay = 500 
        self.ai_state_cache = None
        
        self.game_music_playlist = []
        self.current_song_index = 0
        pygame.mixer.music.set_endevent(SONG_END)
        self.play_menu_music()
        
    def load_assets(self):
        """Load all game assets."""
        try:
            self.bg_image = pygame.image.load("assets/background.png").convert()
            self.bg_image = pygame.transform.scale(self.bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.bg_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.bg_image.fill(COLOR_DARK_GREY)
            
        self.house_images = {}
        for house in HOUSES:
            try:
                img = pygame.image.load(HOUSES[house]["image"]).convert_alpha()
                self.house_images[house] = pygame.transform.scale(img, (200, 250))
            except:
                self.house_images[house] = None
        
        self.game_music_playlist = []
        try:
            music_files = glob.glob(os.path.join("assets", "music", "*.mp3"))
            self.game_music_playlist = [f for f in music_files if "theme1.mp3" not in os.path.basename(f)]
            if not self.game_music_playlist:
                print("Warning: No game music files found in assets/music/ (excluding theme1.mp3)")
            else:
                print(f"Found {len(self.game_music_playlist)} game tracks.")
        except Exception as e:
            print(f"Error loading game music: {e}")

    def play_menu_music(self):
        try:
            pygame.mixer.music.load(os.path.join("assets", "music", "theme1.mp3"))
            pygame.mixer.music.play(-1)
        except Exception as e:
            print(f"Error playing theme1.mp3: {e}")
            
    def play_game_music(self):
        if not self.game_music_playlist:
            return
        
        pygame.mixer.music.stop() 
        
        random.shuffle(self.game_music_playlist)
        self.current_song_index = 0
        try:
            pygame.mixer.music.load(self.game_music_playlist[self.current_song_index])
            pygame.mixer.music.play(0)
        except Exception as e:
            print(f"Error playing game music: {e}")
            
    def handle_song_end(self):
        if self.game_state != "GAME_BOARD" or not self.game_music_playlist:
            return
            
        self.current_song_index = (self.current_song_index + 1) % len(self.game_music_playlist)
        try:
            pygame.mixer.music.load(self.game_music_playlist[self.current_song_index])
            pygame.mixer.music.play(0)
        except Exception as e:
            print(f"Error playing next song: {e}")

    def setup_ui(self):
        """Create all UI buttons and elements."""
        self.start_button = Button((SCREEN_WIDTH - 200) // 2, 400, 200, 70, "Start Game", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD)
        
        self.house_select_index = 0
        self.house_list = list(HOUSES.keys())
        
        self.select_left_button = Button(SCREEN_WIDTH // 2 - 200, 650, 50, 50, "<", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.select_right_button = Button(SCREEN_WIDTH // 2 + 150, 650, 50, 50, ">", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.confirm_house_button = Button((SCREEN_WIDTH - 300) // 2, 600, 300, 70, "Choose This House", FONT_MEDIUM, COLOR_GREEN, COLOR_GOLD)
        
        button_y_start = self.left_panel_rect.bottom - 290
        button_height = 45
        button_spacing = 10
        button_width = 240
        button_x = self.left_panel_rect.x + (self.left_panel_rect.width - button_width) // 2
        
        self.roll_dice_button = Button(button_x, button_y_start, button_width, button_height, "Roll Dice", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.collect_stats_button = Button(button_x, button_y_start + (button_height + button_spacing), button_width, button_height, "Collect Stats", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.master_subject_button = Button(button_x, button_y_start + 2 * (button_height + button_spacing), button_width, button_height, "Master Subject", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.ability_button = Button(button_x, button_y_start + 3 * (button_height + button_spacing), button_width, button_height, "Use Ability", FONT_SMALL, COLOR_PURPLE, COLOR_GOLD)
        self.end_turn_button = Button(button_x, button_y_start + 4 * (button_height + button_spacing), button_width, button_height, "End Turn", FONT_SMALL, COLOR_RED, COLOR_GOLD)
        
        log_title_h = FONT_SMALL.get_linesize()
        self.log_panel = LogPanel(
            self.bottom_right_panel_rect.x + 10, 
            self.bottom_right_panel_rect.y + 15 + log_title_h,
            self.bottom_right_panel_rect.width - 20, 
            self.bottom_right_panel_rect.height - 25 - log_title_h
        )

    def run(self):
        """Main game loop."""
        while True:
            events = pygame.event.get()
            mouse_pos = pygame.mouse.get_pos()
            
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == SONG_END and self.game_state == "GAME_BOARD":
                    self.handle_song_end()
                
                self.log_panel.handle_event(event)
                
                if self.active_popup:
                    popup_result = self.active_popup.handle_event(event)
                    if popup_result is not None: # BUG 6 FIX: Handle all non-None results
                        self.handle_popup_result(popup_result)
                
                elif self.game_state == "MAIN_MENU":
                    self.handle_menu_events(event)
                elif self.game_state == "HOUSE_SELECT":
                    self.handle_house_select_events(event)
                elif self.game_state == "GAME_BOARD":
                    self.handle_game_board_events(event)

            if self.game_state == "GAME_BOARD":
                self.update_game_board(mouse_pos)

            self.screen.fill(COLOR_BLACK)
            
            if self.game_state == "MAIN_MENU":
                self.draw_main_menu(mouse_pos)
            elif self.game_state == "HOUSE_SELECT":
                self.draw_house_select(mouse_pos)
            elif self.game_state == "GAME_BOARD":
                self.draw_game_board(mouse_pos)
            
            if self.active_popup:
                self.active_popup.draw(self.screen, mouse_pos)
            
            pygame.display.flip()
            self.clock.tick(FPS)

    def handle_popup_result(self, result):
        """Handle the data returned from a popup."""
        player = next(p for p in self.players if p.turn_order == self.current_player_index)
        
        # BUG 4 FIX: Handle 'back' from collect stats popup
        if result == "back":
            self.active_popup = None
            if self.current_turn_state == "ACTION_COLLECT":
                self.current_turn_state = "ACTION"
            elif self.current_turn_state == "ACTION_MASTER":
                self.current_turn_state = "ACTION"
            return

        if result == "closed":
            self.active_popup = None
            if self.current_turn_state == "START":
                if not player.is_ai: self.current_turn_state = "ROLL"
            elif self.current_turn_state in ["ROLLED", "PASS_START_GAIN", "START_HERE_GAIN"]:
                self.land_on_space(player)
            elif self.current_turn_state == "AFTER_ACTION":
                self.current_turn_state = "ACTION"
            elif self.current_turn_state == "HAUNTED_END":
                 self.current_turn_state = "END"
            elif self.current_turn_state == "NOT_ENOUGH_STATS": 
                self.current_turn_state = "ACTION"
            elif self.current_turn_state == "GAME_OVER":
                self.game_state = "MAIN_MENU"
                self.play_menu_music()
            return

        if isinstance(result, dict) and result.get("type") == "stats_chosen":
            self.active_popup = None
            stats = result.get("stats", {})
            
            # BUG 6 FIX: Ensure stats dict is not empty before logging
            if not stats:
                self.log_panel.add_message(f"{player.house_name} did not select any stats.", player.color)
                if self.current_turn_state == "ACTION_COLLECT":
                    self.current_turn_state = "ACTION"
                return

            if self.current_turn_state in ["PASS_START_GAIN", "START_HERE_GAIN"]:
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                if self.current_turn_state == "START_HERE_GAIN":
                    self.current_turn_state = "ACTION"
                else:
                    self.land_on_space(player)
            
            elif self.current_turn_state == "ACTION_COLLECT": 
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                if "study_session" in player.buffs:
                    player.buffs.remove("study_session")
                    self.stat_collect_popup.activate_mode("gain", 1)
                    self.active_popup = self.stat_collect_popup
                    self.current_turn_state = "EXTRA_STAT"
                    self.log_panel.add_message(f"{player.house_name} gets an extra stat from Study Session!", player.color)
                else:
                    self.check_extra_turn(player)

            elif self.current_turn_state == "EXTRA_STAT": 
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} gained extra {log_msg}.", player.color)
                self.check_extra_turn(player)

            elif self.current_turn_state == "RENT_PAY":
                success, log_msg = player.remove_stats(stats, force=True) 
                self.rent_owner.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.log_panel.add_message(f"{self.rent_owner.house_name} gained stats from rent.", self.rent_owner.color)
                self.current_turn_state = "ACTION"
            
            elif self.current_turn_state == "QUIZ_REWARD":
                if result.get("correct"):
                    log_msg = player.add_stats(stats)
                    self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                else:
                    success, log_msg = player.remove_stats(stats, force=True)
                    self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.current_turn_state = "END"
            
            elif self.current_turn_state == "BONUS_PAY": 
                success, log_msg = player.remove_stats(stats, force=True)
                self.log_panel.add_message(f"{player.house_name} {log_msg} to avoid skipping turn.", player.color)
                self.current_turn_state = "END"
            
            elif self.current_turn_state == "SWAP_GIVE":
                self.swap_stats_cache = stats
                self.stat_collect_popup.activate_mode("swap_receive", 2, self.swap_target.stats)
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "SWAP_RECEIVE"
            
            elif self.current_turn_state == "SWAP_RECEIVE":
                self.swap_target.add_stats(self.swap_stats_cache)
                player.remove_stats(self.swap_stats_cache, force=True) 
                player.add_stats(stats)
                self.swap_target.remove_stats(stats, force=True)
                self.log_panel.add_message(f"{player.house_name} swapped stats with {self.swap_target.house_name}.", player.color)
                self.current_turn_state = "END"
            
            elif self.current_turn_state == "ABILITY_GRYFFINDOR":
                player.remove_stats(stats, force=True) # BUG 5 FIX: Force payment
                player.add_stats({"Courage": 3})
                self.log_panel.add_message(f"{player.house_name} used Bravery Surge! Paid 2 stats and gained 3 Courage.", player.color)
                self.current_turn_state = "ACTION"

        elif isinstance(result, dict) and result.get("type") == "quiz_result":
            self.active_popup = None
            if result.get("correct"):
                self.log_panel.add_message(f"{player.house_name} answered the quiz correctly!", player.color)
                self.stat_collect_popup.activate_mode("gain", 2)
            else:
                self.log_panel.add_message(f"{player.house_name} answered the quiz incorrectly!", player.color)
                self.stat_collect_popup.activate_mode("lose", 2, player.stats)
            self.active_popup = self.stat_collect_popup
            self.current_turn_state = "QUIZ_REWARD"
            
        elif isinstance(result, dict) and result.get("type") == "master_subject_confirm":
            self.active_popup = None
            self.master_subject(player, confirmed=True) 
        
        elif result == "bonus_simple_closed":
            self.active_popup = None
            self.resolve_bonus_card(player, self.bonus_card_cache)
        
        elif isinstance(result, dict) and result.get("type") == "bonus_choice":
            self.active_popup = None
            if self.bonus_card_cache['type'] == 'choice_skip_or_pay':
                if result.get("choice") == "choice1": 
                    player.skip_next_turn = True
                    self.log_panel.add_message(f"{player.house_name} chose to skip their next turn.", player.color)
                    self.current_turn_state = "END"
                else: 
                    self.stat_collect_popup.activate_mode("pay", 2, player.stats)
                    self.active_popup = self.stat_collect_popup
                    self.current_turn_state = "BONUS_PAY"
        
        elif isinstance(result, dict) and result.get("type") == "bonus_target":
            self.active_popup = None
            target = result.get("target")
            self.swap_target = target
            
            if self.bonus_card_cache['type'] == 'swap_stats':
                self.log_panel.add_message(f"{player.house_name} chose to swap with {target.house_name}.", player.color)
                self.stat_collect_popup.activate_mode("swap_give", 2, player.stats)
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "SWAP_GIVE"
                
            elif self.bonus_card_cache['type'] == 'house_duel':
                self.log_panel.add_message(f"{player.house_name} challenged {target.house_name} to a duel!", player.color)
                self.resolve_house_duel(player, target)
                self.current_turn_state = "END"

    def handle_menu_events(self, event):
        if self.start_button.handle_event(event):
            self.game_state = "HOUSE_SELECT"

    def draw_main_menu(self, mouse_pos):
        self.screen.blit(self.bg_image, (0, 0))
        title_surf = FONT_TITLE.render(GAME_TITLE, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(title_surf, title_rect)
        self.start_button.draw(self.screen, mouse_pos)

    def handle_house_select_events(self, event):
        if self.select_left_button.handle_event(event):
            self.house_select_index = (self.house_select_index - 1) % len(self.house_list)
        if self.select_right_button.handle_event(event):
            self.house_select_index = (self.house_select_index + 1) % len(self.house_list)
        if self.confirm_house_button.handle_event(event):
            self.human_player_house = self.house_list[self.house_select_index]
            self.start_game()
            self.play_game_music()

    def draw_house_select(self, mouse_pos):
        self.screen.blit(self.bg_image, (0, 0))
        title_surf = FONT_TITLE.render("Choose Your House", True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_surf, title_rect)
        
        house_name = self.house_list[self.house_select_index]
        house_data = HOUSES[house_name]
        
        if self.house_images[house_name]:
            img = self.house_images[house_name]
            img_rect = img.get_rect(center=(SCREEN_WIDTH // 2, 300))
            self.screen.blit(img, img_rect)
        
        name_surf = FONT_MEDIUM.render(house_name, True, house_data["color"])
        name_rect = name_surf.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.screen.blit(name_surf, name_rect)
        ability_surf = FONT_SMALL.render(house_data["ability_name"], True, COLOR_WHITE)
        ability_rect = ability_surf.get_rect(center=(SCREEN_WIDTH // 2, 500))
        self.screen.blit(ability_surf, ability_rect)
        desc_rect = pygame.Rect(SCREEN_WIDTH // 2 - 300, 530, 600, 60)
        draw_text_wrapped(self.screen, house_data["ability_desc"], FONT_TINY, COLOR_LIGHT_GREY, desc_rect, center_align=True)
        
        self.select_left_button.draw(self.screen, mouse_pos)
        self.select_right_button.draw(self.screen, mouse_pos)
        self.confirm_house_button.draw(self.screen, mouse_pos)
    
    def start_game(self):
        """Initialize the game state with players."""
        self.log_panel.messages = []
        
        all_houses = list(HOUSES.keys())
        human_house = self.human_player_house
        ai_houses = [h for h in all_houses if h != human_house]
        
        temp_players = [Player(player_id=0, house_name=human_house, is_ai=False)]
        for i, house_name in enumerate(ai_houses):
            temp_players.append(Player(player_id=i+1, house_name=house_name, is_ai=True))
            
        random.shuffle(temp_players)
        
        self.players = []
        self.turn_order_houses = []
        for i, player in enumerate(temp_players):
            player.turn_order = i
            self.players.append(player)
            self.turn_order_houses.append(player.house_name)
            if not player.is_ai:
                self.human_player = player
            
            start_stat_dict = HOUSES[player.house_name]["start_stat"]
            player.add_stats(start_stat_dict)
            stat_name = list(start_stat_dict.keys())[0]
            stat_value = list(start_stat_dict.values())[0]
            self.log_panel.add_message(f"{player.house_name} gains +{stat_value} {stat_name} by default.", player.color)
        
        order_text = "Turn Order:\n1. {}\n2. {}\n3. {}\n4. {}".format(*self.turn_order_houses)
        self.log_panel.add_message("--- NEW GAME STARTED ---", COLOR_GOLD)
        self.log_panel.add_message(f"Turn Order: {', '.join(self.turn_order_houses)}", COLOR_WHITE)
        
        self.generic_popup.activate("Turn Order", order_text)
        self.active_popup = self.generic_popup
        
        self.current_player_index = 0
        self.first_player_index = next(p.player_id for p in self.players if p.turn_order == 0)
        self.game_end_triggered = False
        self.final_turns_remaining = 0
        
        self.game_state = "GAME_BOARD"
        self.start_player_turn(is_first_turn=True)

    def update_game_board(self, mouse_pos):
        """Handle continuous updates on the game board (like AI)."""
        current_player = next(p for p in self.players if p.turn_order == self.current_player_index)
        
        if current_player.is_ai and self.active_popup is None and self.game_state == "GAME_BOARD":
            if pygame.time.get_ticks() > self.ai_action_timer:
                if self.current_turn_state == "START": self.run_ai_turn_start(current_player)
                elif self.current_turn_state == "ROLL": self.run_ai_turn_roll(current_player)
                elif self.current_turn_state == "ROLLED": self.land_on_space(current_player) 
                elif self.current_turn_state == "PASS_START_GAIN": self.run_ai_pass_start(current_player)
                elif self.current_turn_state == "START_HERE_GAIN": self.run_ai_start_here(current_player)
                elif self.current_turn_state == "ACTION": self.run_ai_action(current_player)
                elif self.current_turn_state == "RENT_PAY": self.run_ai_pay_rent(current_player)
                elif self.current_turn_state == "QUIZ": self.run_ai_quiz(current_player)
                elif self.current_turn_state == "BONUS": self.run_ai_bonus(current_player)
                elif self.current_turn_state == "EXTRA_ACTION": self.run_ai_extra_action(current_player)
                elif self.current_turn_state == "SELECT_SPACE": self.run_ai_select_space(current_player)
                elif self.current_turn_state == "END":
                    self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
                    self.current_turn_state = "AI_TURN_OVER"
                elif self.current_turn_state == "AI_TURN_OVER": self.next_turn()

    def handle_game_board_events(self, event):
        """Handle input during the main game."""
        current_player = next(p for p in self.players if p.turn_order == self.current_player_index)
        if current_player.is_ai: return

        player = current_player
        
        if self.current_turn_state == "SELECT_SPACE":
            if event.type == pygame.MOUSEMOTION:
                self.highlighted_space = self.board.get_space_at(event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                space_index = self.board.get_space_at(event.pos)
                if space_index is not None:
                    self.handle_space_selection(player, space_index)
            return

        if self.current_turn_state == "ROLL":
            if "felix_felicis" in player.buffs: self.roll_dice_button.text = "Roll (Felix Felicis!)"
            else: self.roll_dice_button.text = "Roll Dice"
            if self.roll_dice_button.handle_event(event): self.roll_dice(player)

        elif self.current_turn_state == "ACTION":
            if self.collect_stats_button.handle_event(event):
                self.stat_collect_popup.activate_mode("collect_choice") 
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "ACTION_COLLECT"
            
            space_data = BOARD_SPACES[player.position]
            if space_data["type"] == "subject" and self.get_subject_owner(player.position) is None:
                if self.master_subject_button.handle_event(event): self.master_subject(player, confirmed=False)
            
            if self.ability_button.handle_event(event): self.use_ability(player)
                
        elif self.current_turn_state == "EXTRA_ACTION": 
             if self.collect_stats_button.handle_event(event):
                self.stat_collect_popup.activate_mode("collect_choice")
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "ACTION_COLLECT"

        elif self.current_turn_state == "END":
            if self.end_turn_button.handle_event(event): self.next_turn()

    def draw_game_board(self, mouse_pos):
        """Draw the main game board, UI, and player stats."""
        self.screen.fill(COLOR_BLACK)
        self.board.draw(self.screen, self.players, self.highlighted_space)
        
        pygame.draw.rect(self.screen, COLOR_DARK_GREY, self.left_panel_rect, border_radius=10)
        player = self.human_player 
        if player is None: return 
        
        title_surf = FONT_SMALL.render(f"Your Info ({player.house_name})", True, player.color)
        self.screen.blit(title_surf, (self.left_panel_rect.x + 10, self.left_panel_rect.y + 10))
        
        y_offset = self.left_panel_rect.y + 50
        for stat, value in player.stats.items():
            stat_text = f"{stat}: {value}"
            stat_surf = FONT_SMALL.render(stat_text, True, STAT_COLORS.get(stat, COLOR_WHITE))
            self.screen.blit(stat_surf, (self.left_panel_rect.x + 10, y_offset))
            y_offset += 30
            
        vp_text = f"Victory Points: {player.vp}"
        vp_surf = FONT_MEDIUM.render(vp_text, True, COLOR_GOLD)
        self.screen.blit(vp_surf, (self.left_panel_rect.x + 10, y_offset + 20))
        
        pass_text = f"Start Passes: {player.pass_start_count} / 3"
        pass_surf = FONT_SMALL.render(pass_text, True, COLOR_WHITE)
        self.screen.blit(pass_surf, (self.left_panel_rect.x + 10, y_offset + 70))
        
        y_offset += 120
        buff_title_surf = FONT_SMALL.render("Active Effects:", True, COLOR_GOLD)
        self.screen.blit(buff_title_surf, (self.left_panel_rect.x + 10, y_offset))
        y_offset += 30
        if not player.buffs:
            buff_surf = FONT_TINY.render("None", True, COLOR_WHITE)
            self.screen.blit(buff_surf, (self.left_panel_rect.x + 10, y_offset))
        for buff in player.buffs:
            buff_surf = FONT_TINY.render(f"- {buff.replace('_', ' ').title()}", True, COLOR_WHITE)
            self.screen.blit(buff_surf, (self.left_panel_rect.x + 10, y_offset))
            y_offset += 20
            
        y_offset += 20
        ability_title_surf = FONT_SMALL.render("House Ability:", True, COLOR_GOLD)
        self.screen.blit(ability_title_surf, (self.left_panel_rect.x + 10, y_offset))
        y_offset += 30
        ability_name_text = player.ability_name
        ability_status = "(Used)" if player.ability_used else "(Available)"
        ability_color = COLOR_DARK_GREY if player.ability_used else COLOR_WHITE
        ability_surf = FONT_TINY.render(f"{ability_name_text} {ability_status}", True, ability_color)
        self.screen.blit(ability_surf, (self.left_panel_rect.x + 10, y_offset))
        y_offset += 20
        ability_desc_rect = pygame.Rect(self.left_panel_rect.x + 10, y_offset, self.left_panel_rect.width - 20, 60)
        draw_text_wrapped(self.screen, HOUSES[player.house_name]["ability_desc"], FONT_TINY, COLOR_LIGHT_GREY, ability_desc_rect)

        pygame.draw.rect(self.screen, COLOR_DARK_GREY, self.top_right_panel_rect, border_radius=10)
        current_player = next(p for p in self.players if p.turn_order == self.current_player_index)
        
        title_surf = FONT_SMALL.render("Current Turn:", True, COLOR_GOLD)
        self.screen.blit(title_surf, (self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 10))
        player_name_surf = FONT_MEDIUM.render(current_player.house_name, True, current_player.color)
        self.screen.blit(player_name_surf, (self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 40))
        roll_text = f"Roll: {self.dice_roll[0]} + {self.dice_roll[1]} = {sum(self.dice_roll)}"
        roll_surf = FONT_SMALL.render(roll_text, True, COLOR_WHITE)
        self.screen.blit(roll_surf, (self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 80))
        
        if self.game_end_triggered:
            end_text = f"FINAL ROUNDS: {self.final_turns_remaining + 1} left"
            end_surf = FONT_TINY.render(end_text, True, COLOR_RED)
            self.screen.blit(end_surf, (self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 110))

        y_offset = self.top_right_panel_rect.y + 140
        other_title_surf = FONT_SMALL.render("Other Players:", True, COLOR_GOLD)
        self.screen.blit(other_title_surf, (self.top_right_panel_rect.x + 10, y_offset))
        y_offset += 30
        for p in self.players:
            if p == self.human_player: continue 
            p_surf = FONT_TINY.render(f"{p.house_name} (VP: {p.vp})", True, p.color)
            self.screen.blit(p_surf, (self.top_right_panel_rect.x + 10, y_offset))
            y_offset += 18
            stat_str = f"  C:{p.stats['Courage']} L:{p.stats['Loyalty']} W:{p.stats['Wisdom']} A:{p.stats['Ambitious']}"
            stat_surf = FONT_TINY.render(stat_str, True, COLOR_LIGHT_GREY)
            self.screen.blit(stat_surf, (self.top_right_panel_rect.x + 10, y_offset))
            y_offset += 25

        pygame.draw.rect(self.screen, COLOR_DARK_GREY, self.bottom_right_panel_rect, border_radius=10)
        log_title_surf = FONT_SMALL.render("Game Log", True, COLOR_GOLD)
        self.screen.blit(log_title_surf, (self.bottom_right_panel_rect.x + 10, self.bottom_right_panel_rect.y + 10))
        self.log_panel.draw(self.screen)
        
        if not current_player.is_ai:
            self.roll_dice_button.is_disabled = self.current_turn_state != "ROLL"
            self.collect_stats_button.is_disabled = self.current_turn_state not in ["ACTION", "EXTRA_ACTION"]
            self.master_subject_button.is_disabled = not (self.current_turn_state == "ACTION" and BOARD_SPACES[player.position]["type"] == "subject" and self.get_subject_owner(player.position) is None)
            # BUG 2 FIX: Enable ability button if not used, check stats on click
            self.ability_button.is_disabled = not (self.current_turn_state == "ACTION" and player.house_name == "Gryffindor" and not player.ability_used)
            self.end_turn_button.is_disabled = self.current_turn_state != "END"
            
            self.roll_dice_button.draw(self.screen, mouse_pos)
            self.collect_stats_button.draw(self.screen, mouse_pos)
            self.master_subject_button.draw(self.screen, mouse_pos)
            self.ability_button.draw(self.screen, mouse_pos)
            self.end_turn_button.draw(self.screen, mouse_pos)

    def start_player_turn(self, is_first_turn=False):
        """Set up the start of a new player's turn."""
        player = next(p for p in self.players if p.turn_order == self.current_player_index)
        self.current_turn_state = "START"
        self.dice_roll = (0, 0)
        self.reroll_flag = False
        
        self.log_panel.add_message(f"--- {player.house_name}'s Turn ---", player.color)
        
        if player.skip_next_turn:
            player.skip_next_turn = False
            self.log_panel.add_message(f"{player.house_name} skips their turn.", player.color)
            if not player.is_ai:
                self.generic_popup.activate("Turn Skipped", "You skip this turn!")
                self.active_popup = self.generic_popup
                self.current_turn_state = "HAUNTED_END" 
            else:
                self.current_turn_state = "END" 
            return 

        if player.is_ai:
            self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        else:
            if is_first_turn and player.turn_order == 0:
                self.current_turn_state = "ROLL"
            else:
                self.generic_popup.activate("Your Turn!", f"{player.house_name}, it's your turn. Roll the dice!")
                self.active_popup = self.generic_popup

    def roll_dice(self, player):
        """Roll the die, move the player, and trigger land_on_space."""
        die1, die2 = random.randint(1, 6), random.randint(1, 6)
        
        if "felix_felicis" in player.buffs:
            player.buffs.remove("felix_felicis")
            self.log_panel.add_message(f"{player.house_name} used Felix Felicis!", player.color)
            if (die1 + die2) < 6: die1, die2 = 3, 3 
            
        self.dice_roll = (die1, die2)
        roll_total = sum(self.dice_roll)
        self.log_panel.add_message(f"{player.house_name} rolled {die1} + {die2} = {roll_total}", player.color)
        
        is_first_move = player.pass_start_count == 0 and player.position == 0
        self.move_player(player, roll_total, is_first_move=is_first_move)

    def move_player(self, player, steps, is_reroll=False, is_first_move=False, grant_pass_start=True):
        """Move the player and handle landing."""
        block_pass_start = not grant_pass_start or is_first_move
        passed_start = player.move(steps, is_teleport=block_pass_start)
        self.log_panel.add_message(f"{player.house_name} moves {steps} spaces.", player.color)
        
        if not player.is_ai:
            self.generic_popup.activate("Moving...", f"You rolled {steps} and landed on {BOARD_SPACES[player.position]['name']}")
            self.active_popup = self.generic_popup

        if passed_start:
            self.handle_pass_start(player)
        else:
            self.current_turn_state = "ROLLED"

    def land_on_space(self, player):
        """Handle the logic for landing on a board space."""
        space = BOARD_SPACES[player.position]
        self.log_panel.add_message(f"{player.house_name} landed on {space['name']}", player.color)
        self.current_turn_state = "ACTION" 

        if space["type"] == "corner":
            if space["name"] == "Start Here!":
                self.log_panel.add_message(f"{player.house_name} gets a bonus for landing on Start!", player.color)
                self.current_turn_state = "START_HERE_GAIN"
                if not player.is_ai:
                    self.stat_collect_popup.activate_mode("gain", 4)
                    self.active_popup = self.stat_collect_popup
            
            elif space["name"] == "Haunted!":
                player.skip_next_turn = True
                self.log_panel.add_message(f"{player.house_name} is Haunted! Skipping next turn.", player.color)
                if not player.is_ai:
                    self.generic_popup.activate("Haunted!", "You were spooked! Skip your next turn.")
                    self.active_popup = self.generic_popup
                self.current_turn_state = "END"
            
            elif space["name"] == "Erised Mirror":
                self.log_panel.add_message(f"{player.house_name} looks into the Erised Mirror... Teleport!", player.color)
                self.current_turn_state = "SELECT_SPACE" 
                self.selection_mode = "erised_mirror"
                if not player.is_ai:
                    self.generic_popup.activate("Erised Mirror", "Teleport to any space on the board. Click the space you want to go to.")
                    self.active_popup = self.generic_popup
            
            elif space["name"] == "Conquer Subject":
                self.log_panel.add_message(f"{player.house_name} can conquer a subject!", player.color)
                self.current_turn_state = "SELECT_SPACE"
                self.selection_mode = "conquer_subject"
                if not player.is_ai:
                    if not player.owned_subjects:
                        self.generic_popup.activate("Conquer Subject", "You have no subjects to double the rent on.")
                        self.active_popup = self.generic_popup
                        self.current_turn_state = "END"
                    else:
                        self.generic_popup.activate("Conquer Subject", "Double the rent on one of your mastered subjects! Click the subject.")
                        self.active_popup = self.generic_popup
        
        elif space["type"] == "bonus_cell":
            self.current_turn_state = "BONUS" 
            self.draw_bonus_card(player)
            
        elif space["type"] == "quiz_cell":
            self.current_turn_state = "QUIZ" 
            self.draw_quiz_card(player, space["quiz_house"])
            
        elif space["type"] == "subject":
            owner = self.get_subject_owner(player.position)
            if owner is None or owner == player:
                self.current_turn_state = "ACTION" 
            else:
                self.pay_rent(player, owner, space) 
        
        if not self.active_popup and self.current_turn_state not in ["SELECT_SPACE", "END", "ACTION", "RENT_PAY", "QUIZ", "BONUS", "START_HERE_GAIN"] and not self.reroll_flag:
            self.check_extra_turn(player)

    def handle_space_selection(self, player, space_index):
        """Handle the click after 'Erised Mirror' or 'Conquer Subject'."""
        self.highlighted_space = None
        space_data = BOARD_SPACES[space_index]
        
        if self.selection_mode == "erised_mirror":
            self.log_panel.add_message(f"{player.house_name} teleported to {space_data['name']}!", player.color)
            player.move_to(space_index)
            self.land_on_space(player) 
            
        elif self.selection_mode == "conquer_subject":
            if space_index in player.owned_subjects:
                player.doubled_subjects.append(space_index)
                self.log_panel.add_message(f"{player.house_name} doubled the rent on {space_data['name']}!", player.color)
                self.current_turn_state = "END"
            else:
                self.log_panel.add_message(f"That is not your subject. Try again.", player.color)
                self.current_turn_state = "SELECT_SPACE" 
                if not player.is_ai:
                    self.generic_popup.activate("Invalid Target", "That is not your mastered subject. Please try again.")
                    self.active_popup = self.generic_popup
                    
        self.selection_mode = None
            
    def get_subject_owner(self, space_index):
        for p in self.players:
            if space_index in p.owned_subjects:
                return p
        return None

    def master_subject(self, player, confirmed=False):
        """Handle the 'Master Subject' button click."""
        space_index = player.position
        space_data = BOARD_SPACES[space_index]
        
        cost = space_data['cost'].copy()
        if "library_pass" in player.buffs and "W" in cost: cost["W"] = max(0, cost["W"] - 1)
        elif player.house_name == "Ravenclaw" and "W" in cost and not player.ability_used: cost["W"] = max(0, cost["W"] - 1)
        
        if not player.check_stats(cost):
            self.generic_popup.activate("Not Enough Stats!", "You don't have the stats to master this.")
            self.active_popup = self.generic_popup
            self.current_turn_state = "NOT_ENOUGH_STATS" 
            return
            
        if not confirmed:
            self.master_subject_popup.activate(space_data['name'], cost, space_data['vp'])
            self.active_popup = self.master_subject_popup
            self.current_turn_state = "ACTION_MASTER"
            return
            
        cost = space_data['cost'].copy()
        used_library_pass, use_ravenclaw_ability = False, False
        
        if "library_pass" in player.buffs and "W" in cost:
            cost["W"] = max(0, cost["W"] - 1)
            used_library_pass = True
        elif player.house_name == "Ravenclaw" and "W" in cost and not player.ability_used:
             use_ravenclaw_ability = True
        
        if player.check_stats(cost): 
            if used_library_pass: player.buffs.remove("library_pass"); self.log_panel.add_message(f"{player.house_name} used Library Pass!", player.color)
            if use_ravenclaw_ability: player.ability_used = True
            
            use_slytherin_ability = player.house_name == "Slytherin" and not player.ability_used
            if use_slytherin_ability: player.ability_used = True
                
            log_msg = player.master_subject(space_index, space_data, self.log_panel, use_ravenclaw_ability, use_slytherin_ability)
            self.log_panel.add_message(f"{player.house_name} {log_msg}", player.color)
            self.check_extra_turn(player)
        else:
            self.log_panel.add_message("Error: Stats check failed on confirm.", COLOR_RED)
            self.current_turn_state = "ACTION"

    def pay_rent(self, payer, owner, space):
        """Handle rent payment."""
        if "shield_charm" in payer.buffs:
            payer.buffs.remove("shield_charm")
            self.log_panel.add_message(f"{payer.house_name} used Shield Charm to block rent!", payer.color)
            self.current_turn_state = "ACTION"
            return
            
        if payer.house_name == "Hufflepuff" and not payer.ability_used:
            payer.ability_used = True
            self.log_panel.add_message(f"{payer.house_name} used Unwavering Loyalty to block rent!", payer.color)
            if not payer.is_ai:
                self.generic_popup.activate("Ability Used!", "You used Unwavering Loyalty to ignore the rent.")
                self.active_popup = self.generic_popup
                self.current_turn_state = "AFTER_ACTION"
            else: self.current_turn_state = "ACTION"
            return
            
        is_doubled = payer.position in owner.doubled_subjects
        rent_amount = payer.get_rent(space, is_doubled)
        
        rent_msg = f"{payer.house_name} must pay {rent_amount} stats to {owner.house_name}."
        if is_doubled: rent_msg += " (Rent is Doubled!)"
        self.log_panel.add_message(rent_msg, payer.color)
        
        self.current_turn_state = "RENT_PAY"
        self.rent_owner = owner 
        if not payer.is_ai:
            self.stat_collect_popup.activate_mode("pay", rent_amount, payer.stats)
            self.active_popup = self.stat_collect_popup
        
    def handle_pass_start(self, player):
        """Shared logic for when a player passes start."""
        player.pass_start_count += 1
        self.log_panel.add_message(f"{player.house_name} passed Start! (Pass {player.pass_start_count})", player.color)
        
        if not self.game_end_triggered and player.player_id == self.first_player_index and player.pass_start_count >= 3:
            self.trigger_end_game(player)
        
        self.current_turn_state = "PASS_START_GAIN"
        if not player.is_ai:
            self.stat_collect_popup.activate_mode("collect_choice")
            self.active_popup = self.stat_collect_popup
        
    def check_extra_turn(self, player):
        """Check for Time-Turner buff."""
        if "time_turner" in player.buffs:
            player.buffs.remove("time_turner")
            self.log_panel.add_message(f"{player.house_name} used Time-Turner for an extra action!", player.color)
            self.current_turn_state = "EXTRA_ACTION"
            if not player.is_ai: self.collect_stats_button.text = "Collect (Extra)"
        else:
            self.current_turn_state = "END"
            
    def use_ability(self, player):
        """Handle the 'Use Ability' button click."""
        if player.house_name == "Gryffindor" and not player.ability_used:
            if player.check_stats_multi(2):
                player.ability_used = True
                self.log_panel.add_message(f"{player.house_name} is using Bravery Surge!", player.color)
                self.stat_collect_popup.activate_mode("pay", 2, player.stats)
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "ABILITY_GRYFFINDOR"
            else:
                self.generic_popup.activate("Not Enough Stats!", "You need at least 2 stats (total) to use this.")
                self.active_popup = self.generic_popup
                self.current_turn_state = "ACTION"

    def draw_bonus_card(self, player):
        """Draw and resolve a bonus card."""
        card = random.choice(BONUS_CARDS).copy()
        self.log_panel.add_message(f"{player.house_name} drew Bonus Card: {card['title']}", player.color)
        self.bonus_card_cache = card
        
        if player.is_ai:
            self.current_turn_state = "BONUS"
            return

        if card['type'] in ['stat_change', 'move_to', 'skip_next_player', 'move_spaces', 'add_buff', 'reroll']:
            self.bonus_simple_popup.activate(card['title'], card['effect'])
            self.active_popup = self.bonus_simple_popup
            self.current_turn_state = "BONUS_RESOLVE"
            if card['type'] == 'reroll': self.reroll_flag = True

        elif card['type'] == 'choice_skip_or_pay':
            self.bonus_choice_popup.activate(card['title'], card['effect'], "Skip Turn", "Pay 2 Stats")
            self.active_popup = self.bonus_choice_popup
            
        elif card['type'] == 'swap_stats' or card['type'] == 'house_duel':
            p_left, p_right = player.get_adjacent_players(self.players)
            self.bonus_target_popup.activate(card['title'], card['effect'], p_left, p_right)
            self.active_popup = self.bonus_target_popup
            
    def resolve_bonus_card(self, player, card):
        """Actually apply the card's effect after human closes popup."""
        if card['type'] == 'stat_change':
            stats_to_add = {k: v for k, v in card['value'].items() if v > 0}
            stats_to_remove = {k: abs(v) for k, v in card['value'].items() if v < 0}
            if stats_to_add: self.log_panel.add_message(f"{player.house_name} {player.add_stats(stats_to_add)}.", player.color)
            if stats_to_remove:
                success, log_msg = player.remove_stats(stats_to_remove, force=True)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
            
        elif card['type'] == 'move_to':
            player.move_to(card['value'])
            self.log_panel.add_message(f"{player.house_name} moved to {BOARD_SPACES[card['value']]['name']}.", player.color)
            self.land_on_space(player)
            return
                
        elif card['type'] == 'skip_next_player':
            next_player = self.players[(player.turn_order + 1) % len(self.players)]
            next_player.skip_next_turn = True
            self.log_panel.add_message(f"{next_player.house_name} will skip their next turn!", next_player.color)
            
        elif card['type'] == 'move_spaces':
            self.move_player(player, card['value'], is_reroll=True, grant_pass_start=True)
            return 
            
        elif card['type'] == 'add_buff':
            player.buffs.append(card['value'])
            self.log_panel.add_message(f"{player.house_name} gained buff: {card['value'].replace('_', ' ').title()}", player.color)
            
        elif card['type'] == 'reroll':
            self.current_turn_state = "START"
            self.log_panel.add_message(f"{player.house_name} gets to roll again!", player.color)
            return 
            
        if not self.reroll_flag and self.current_turn_state not in ["PASS_START_GAIN", "ACTION", "SELECT_SPACE"]:
            self.current_turn_state = "END"

    def resolve_house_duel(self, player, target):
        """Handle logic for House Duel card."""
        player_roll, target_roll = random.randint(1, 6), random.randint(1, 6)
        self.log_panel.add_message(f"{player.house_name} rolled a {player_roll}, {target.house_name} rolled a {target_roll}.", player.color)
        
        winner, loser = (player, target) if player_roll > target_roll else (target, player)
        if player_roll == target_roll:
            self.log_panel.add_message("It's a tie! Nothing happens.", player.color)
            return

        stolen_stat = loser.get_random_stat(1)
        if stolen_stat:
            loser.remove_stats(stolen_stat, force=True)
            winner.add_stats(stolen_stat)
            self.log_panel.add_message(f"{winner.house_name} wins and steals 1 {list(stolen_stat.keys())[0]}!", winner.color)
        else:
            self.log_panel.add_message(f"{loser.house_name} has no stats to steal!", loser.color)
            
    def draw_quiz_card(self, player, quiz_house):
        """Draw a quiz card based on the *space*, not the player."""
        question = random.choice(QUIZ_QUESTIONS[quiz_house])
        self.log_panel.add_message(f"{player.house_name} must answer a {quiz_house} quiz!", player.color)
        
        if not player.is_ai:
            self.quiz_popup.activate_quiz(question)
            self.active_popup = self.quiz_popup
        else:
            self.ai_state_cache = {"question": question}

    def next_turn(self):
        """Move to the next player's turn."""
        if self.reroll_flag:
            self.start_player_turn()
            return

        if self.game_end_triggered:
            self.final_turns_remaining -= 1
            if self.final_turns_remaining < 0:
                self.end_game()
                return
        
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        self.start_player_turn()

    def trigger_end_game(self, player):
        """Trigger the end of the game."""
        self.game_end_triggered = True
        self.final_turns_remaining = 3 
        self.log_panel.add_message(f"--- GAME END TRIGGERED by {player.house_name} ---", COLOR_RED)
        self.log_panel.add_message("3 final turns remaining!", COLOR_RED)
        
        if not player.is_ai:
            self.generic_popup.activate("FINAL ROUNDS!", f"You passed Start 3 times! The other players get one final turn.")
            self.active_popup = self.generic_popup

    def end_game(self):
        """Calculate scores and show winner."""
        self.log_panel.add_message("--- GAME OVER ---", COLOR_GOLD)
        
        final_scores = []
        for player in self.players:
            stat_total = sum(s for s in player.stats.values() if s > 0)
            total_score = player.vp + stat_total
            final_scores.append((player, total_score, player.vp, stat_total))
        
        final_scores.sort(key=lambda x: (x[1], len(x[0].owned_subjects), x[3]), reverse=True)
        
        winner = final_scores[0][0]
        score_text = f"WINNER: {winner.house_name} ({final_scores[0][1]} points!)\n\n"
        for i, (player, total, vp, stats) in enumerate(final_scores):
            score_text += f"{i+1}. {player.house_name}: {total} (VP: {vp} + Stats: {stats})\n"
            
        self.log_panel.add_message(f"Winner: {winner.house_name} ({final_scores[0][1]} pts)", COLOR_GOLD)
        self.generic_popup.activate("Game Over!", score_text)
        self.active_popup = self.generic_popup
        self.current_turn_state = "GAME_OVER"
        self.players = []

    # --- AI Turn Logic ---
    
    def run_ai_turn_start(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        self.current_turn_state = "ROLL" 
        
    def run_ai_turn_roll(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        self.roll_dice(player)
        self.current_turn_state = "ROLLED" 

    def run_ai_pass_start(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1}
        log_msg = player.add_stats(stats)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.land_on_space(player)

    def run_ai_start_here(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1, "Ambitious": 1}
        log_msg = player.add_stats(stats)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.current_turn_state = "ACTION"

    def run_ai_pay_rent(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        space = BOARD_SPACES[player.position]
        owner = self.get_subject_owner(player.position)
        is_doubled = player.position in owner.doubled_subjects
        rent_amount = player.get_rent(space, is_doubled)

        stats_to_pay = {}
        paid_amount = 0
        sorted_stats = sorted(player.stats.items(), key=lambda item: item[1], reverse=True)
        
        for stat, value in sorted_stats:
            if paid_amount < rent_amount:
                amount_to_pay = rent_amount - paid_amount
                stats_to_pay[stat] = stats_to_pay.get(stat, 0) + amount_to_pay
                paid_amount += amount_to_pay
        
        success, log_msg = player.remove_stats(stats_to_pay, force=True)
        owner.add_stats(stats_to_pay)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.log_panel.add_message(f"{owner.house_name} gained stats from rent.", owner.color)
        self.current_turn_state = "ACTION"

    def run_ai_quiz(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        is_correct = random.random() < 0.75
        
        if is_correct:
            self.log_panel.add_message(f"AI answered the quiz correctly!", player.color)
            stats = {"Courage": 1, "Loyalty": 1} 
            log_msg = player.add_stats(stats)
            self.log_panel.add_message(f"AI {log_msg}.", player.color)
        else:
            self.log_panel.add_message(f"AI answered the quiz incorrectly!", player.color)
            stats_to_remove = player.get_random_stat(2)
            if stats_to_remove:
                success, log_msg = player.remove_stats(stats_to_remove, force=True)
                self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.current_turn_state = "END"
        
    def run_ai_bonus(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        card = random.choice(BONUS_CARDS).copy()
        self.log_panel.add_message(f"AI {player.house_name} drew Bonus Card: {card['title']}", player.color)
        self.bonus_card_cache = card
        self.resolve_ai_bonus_card(player, card)
        if card['type'] not in ['reroll', 'move_to', 'move_spaces']:
            self.current_turn_state = "END"
            
    def run_ai_select_space(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        if self.selection_mode == "erised_mirror":
            target_space = random.randint(1, 27) 
            self.log_panel.add_message(f"AI chose to teleport to {BOARD_SPACES[target_space]['name']}.", player.color)
            player.move_to(target_space)
            self.land_on_space(player)
        elif self.selection_mode == "conquer_subject":
            if player.owned_subjects:
                target_space = random.choice(player.owned_subjects)
                player.doubled_subjects.append(target_space)
                self.log_panel.add_message(f"AI doubled the rent on {BOARD_SPACES[target_space]['name']}!", player.color)
            self.current_turn_state = "END"
        self.selection_mode = None

    def run_ai_extra_action(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1}
        player.add_stats(stats)
        self.log_panel.add_message("AI used Time-Turner to collect 3 different stats.", player.color)
        self.current_turn_state = "END"
             
    def run_ai_action(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        space = BOARD_SPACES[player.position]
        
        if space["type"] == "subject" and self.get_subject_owner(player.position) is None:
            cost = space['cost'].copy()
            use_ravenclaw = player.house_name == "Ravenclaw" and "W" in cost and not player.ability_used
            if use_ravenclaw: cost["W"] = max(0, cost["W"] - 1)
                
            if player.check_stats(cost) and random.random() < 0.6:
                use_slytherin = player.house_name == "Slytherin" and not player.ability_used
                if use_ravenclaw: player.ability_used = True
                if use_slytherin: player.ability_used = True
                log_msg = player.master_subject(player.position, space, self.log_panel, use_ravenclaw, use_slytherin)
                self.log_panel.add_message(f"AI {log_msg}", player.color)
                self.check_extra_turn(player)
                return

        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1}
        if "study_session" in player.buffs:
            player.buffs.remove("study_session")
            stats["Ambitious"] = 1 
            self.log_panel.add_message("AI used Study Session!", player.color)
        log_msg = player.add_stats(stats)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.check_extra_turn(player)
             
    def resolve_ai_bonus_card(self, player, card):
        card_type = card['type']
        if card_type == 'choice_skip_or_pay':
            if player.check_stats_multi(2):
                stats_to_remove = player.get_random_stat(2)
                if stats_to_remove:
                    player.remove_stats(stats_to_remove, force=True)
                    self.log_panel.add_message(f"AI chose to pay 2 stats.", player.color)
            else:
                player.skip_next_turn = True
                self.log_panel.add_message(f"AI chose to skip next turn.", player.color)
        elif card_type == 'swap_stats':
            target = random.choice([p for p in self.players if p != player])
            stats_to_give = player.get_random_stat(1) 
            stats_to_take = target.get_random_stat(1)
            if stats_to_give: player.remove_stats(stats_to_give, force=True); target.add_stats(stats_to_give)
            if stats_to_take: target.remove_stats(stats_to_take, force=True); player.add_stats(stats_to_take)
            self.log_panel.add_message(f"AI swapped stats with {target.house_name}.", player.color)
        elif card_type == 'house_duel':
            target = random.choice([p for p in self.players if p != player])
            self.log_panel.add_message(f"AI challenged {target.house_name} to a duel!", player.color)
            self.resolve_house_duel(player, target)
        else:
            self.resolve_bonus_card(player, card)

if __name__ == "__main__":
    game = Game()
    game.run()