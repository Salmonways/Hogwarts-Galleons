# main.py
import pygame
import sys
import random
import time
import os # <-- Added for music
from settings import *
from ui_elements import (
    Button, Popup, StatCollectPopup, QuizPopup, LogPanel,
    BonusCardPopup, ChoiceBonusPopup, TargetPlayerPopup, MasterSubjectPopup,draw_text_wrapped
)
from player import Player
from game_board import GameBoard

# --- NEW: Music Event ---
MUSIC_END_EVENT = pygame.USEREVENT + 1

class Game:
    """Main game class that manages the game state and loop."""
    
    def __init__(self):
        pygame.init()
        pygame.mixer.init() # <-- NEW: Initialize mixer
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()
        
        self.game_state = "MAIN_MENU"  # 'MAIN_MENU', 'HOUSE_SELECT', 'GAME_BOARD'
        
        self.players = []
        self.human_player_house = None
        self.current_player_index = 0
        self.turn_order_houses = [] 
        
        # End Game Logic
        self.first_player_index = 0
        self.game_end_triggered = False
        self.final_turns_remaining = 0
        
        # Load assets
        self.load_assets()
        
        # --- UI Layout ---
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
        
        # Create UI elements
        self.setup_ui()
        
        # Create Popups
        self.generic_popup = Popup("Title", "Message")
        self.stat_collect_popup = StatCollectPopup()
        self.quiz_popup = QuizPopup()
        self.master_subject_popup = MasterSubjectPopup() # New popup
        self.bonus_simple_popup = BonusCardPopup("Title", "Effect")
        self.bonus_choice_popup = ChoiceBonusPopup()
        self.bonus_target_popup = TargetPlayerPopup()
        self.active_popup = None
        
        # Game loop variables
        self.dice_roll = (0, 0)
        self.current_turn_state = "START" 
        self.human_player = None 
        self.reroll_flag = False
        self.highlighted_space = None 
        
        # AI Timer
        self.ai_action_timer = 0
        self.ai_delay = 500 
        self.ai_state_cache = None
        
        # --- NEW: Music ---
        self.menu_music = "assets/music/theme1.mp3"
        self.game_music = []
        self.current_track = 0
        self.load_music()
        self.run_main_menu_music() # Start menu music
        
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

    # --- NEW: Music Feature ---
    def load_music(self):
        """Load all music tracks from the assets/music folder."""
        music_dir = "assets/music"
        if not os.path.exists(music_dir):
            print(f"Warning: Music directory not found: {music_dir}")
            return
            
        try:
            for file in os.listdir(music_dir):
                if file.endswith(".mp3"):
                    if file == "theme1.mp3":
                        continue # Keep theme1.mp3 separate
                    self.game_music.append(os.path.join(music_dir, file))
            
            if not self.game_music:
                print("Warning: No game music (non-theme1) found in assets/music/")
            else:
                random.shuffle(self.game_music)
                
            pygame.mixer.music.set_endevent(MUSIC_END_EVENT)
                
        except Exception as e:
            print(f"Error loading music: {e}")

    def run_main_menu_music(self):
        """Play the main menu theme on loop."""
        try:
            if os.path.exists(self.menu_music):
                pygame.mixer.music.load(self.menu_music)
                pygame.mixer.music.play(-1) # -1 means loop
            else:
                print(f"Warning: Menu music not found: {self.menu_music}")
        except Exception as e:
            print(f"Error playing menu music: {e}")

    def run_game_music(self):
        """Fade out menu music and start the shuffled game playlist."""
        if not self.game_music:
            return
            
        try:
            pygame.mixer.music.fadeout(1000) # Fade out whatever is playing
            time.sleep(1) # Give it time to fade
            self.current_track = 0
            pygame.mixer.music.load(self.game_music[self.current_track])
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Error starting game music: {e}")
            
    def play_next_track(self):
        """Play the next track in the shuffled list."""
        if not self.game_music:
            return
            
        try:
            self.current_track = (self.current_track + 1) % len(self.game_music)
            if self.current_track == 0:
                random.shuffle(self.game_music) # Reshuffle on loop
                
            pygame.mixer.music.load(self.game_music[self.current_track])
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Error playing next track: {e}")

    # --- End Music Feature ---

    def setup_ui(self):
        """Create all UI buttons and elements."""
        self.start_button = Button(
            (SCREEN_WIDTH - 200) // 2, 400, 200, 70,
            "Start Game", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        
        self.house_select_index = 0
        self.house_list = list(HOUSES.keys())
        
        self.select_left_button = Button(
            SCREEN_WIDTH // 2 - 200, 650, 50, 50, "<", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        self.select_right_button = Button(
            SCREEN_WIDTH // 2 + 150, 650, 50, 50, ">", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        self.confirm_house_button = Button(
            (SCREEN_WIDTH - 300) // 2, 600, 300, 70,
            "Choose This House", FONT_MEDIUM, COLOR_GREEN, COLOR_GOLD
        )
        
        button_y_start = self.left_panel_rect.bottom - 240
        button_height = 50
        button_spacing = 10
        
        self.roll_dice_button = Button(
            self.left_panel_rect.x + (self.left_panel_rect.width - 200) // 2, 
            button_y_start, 
            200, button_height, "Roll Dice", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        
        # --- BUG 1 FIX: Reposition buttons ---
        self.collect_stats_button = Button(
            self.left_panel_rect.x + (self.left_panel_rect.width - 200) // 2, 
            button_y_start + (button_height + button_spacing), 
            200, button_height, "Collect Stats", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        self.master_subject_button = Button(
            self.left_panel_rect.x + (self.left_panel_rect.width - 200) // 2, 
            button_y_start + 2 * (button_height + button_spacing), # Moved down
            200, button_height, "Master Subject", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD
        )
        self.ability_button = Button(
            self.left_panel_rect.x + (self.left_panel_rect.width - 200) // 2, 
            button_y_start + 3 * (button_height + button_spacing), # Moved down
            200, button_height, "Use Ability", FONT_SMALL, COLOR_PURPLE, COLOR_GOLD
        )
        self.end_turn_button = Button(
            self.left_panel_rect.x + (self.left_panel_rect.width - 200) // 2, 
            self.left_panel_rect.bottom - 60, # Stick to bottom
            200, button_height, "End Turn", FONT_SMALL, COLOR_RED, COLOR_GOLD
        )
        
        self.log_panel = LogPanel(
            self.bottom_right_panel_rect.x, self.bottom_right_panel_rect.y,
            self.bottom_right_panel_rect.width, self.bottom_right_panel_rect.height - 5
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
                    
                if event.type == MUSIC_END_EVENT:
                    self.play_next_track()
                
                self.log_panel.handle_event(event)
                
                if self.active_popup:
                    popup_result = self.active_popup.handle_event(event)
                    if popup_result:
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

    # --- Popup Handling ---
    def handle_popup_result(self, result):
        """Handle the data returned from a popup."""
        player = next(p for p in self.players if p.turn_order == self.current_player_index)
        self.active_popup = None
        
        if result == "closed":
            if self.current_turn_state == "START":
                if not player.is_ai:
                    self.current_turn_state = "ROLL"
            
            elif self.current_turn_state == "ROLLED":
                self.land_on_space(player) 
            elif self.current_turn_state == "PASS_START_GAIN":
                self.land_on_space(player) 
            elif self.current_turn_state == "AFTER_ACTION":
                self.current_turn_state = "ACTION"
            elif self.current_turn_state == "HAUNTED_END":
                 self.current_turn_state = "END"
            
            # --- BUG 6 FIX ---
            elif self.current_turn_state == "GAME_OVER":
                self.game_state = "MAIN_MENU" # Return to menu
                self.run_main_menu_music() # Play menu music
                
            elif self.current_turn_state == "NOT_ENOUGH_STATS":
                self.current_turn_state = "ACTION" # Go back to action

            return

        # --- StatCollectPopup Results ---
        if isinstance(result, dict) and result.get("type") == "stats_chosen":
            stats = result.get("stats", {})
            
            if self.current_turn_state == "PASS_START_GAIN":
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.land_on_space(player) 
            
            elif self.current_turn_state == "ACTION_COLLECT":
                if "study_session" in player.buffs:
                    player.buffs.remove("study_session")
                    self.stat_collect_popup.activate_mode("gain", 1)
                    self.active_popup = self.stat_collect_popup
                    self.current_turn_state = "EXTRA_STAT"
                    log_msg = player.add_stats(stats)
                    self.log_panel.add_message(f"{player.house_name} {log_msg} (Study Session!).", player.color)
                else:
                    log_msg = player.add_stats(stats)
                    self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                    self.check_extra_turn(player) 

            elif self.current_turn_state == "EXTRA_STAT": 
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} gained extra {log_msg}.", player.color)
                self.check_extra_turn(player) 

            elif self.current_turn_state == "RENT_PAY":
                success, log_msg = player.remove_stats(stats)
                self.rent_owner.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.log_panel.add_message(f"{self.rent_owner.house_name} gained {log_msg.replace('paid', '')}.", self.rent_owner.color)
                self.current_turn_state = "ACTION" 
            
            elif self.current_turn_state == "QUIZ_REWARD":
                if result.get("correct"):
                    log_msg = player.add_stats(stats)
                    self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                else:
                    success, log_msg = player.remove_stats(stats) 
                    self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.current_turn_state = "END"
            
            elif self.current_turn_state == "BONUS_PAY":
                success, log_msg = player.remove_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg} to avoid skipping turn.", player.color)
                self.current_turn_state = "END"
            
            elif self.current_turn_state == "SWAP_GIVE":
                self.swap_stats_cache = stats
                self.stat_collect_popup.activate_mode("swap_receive", 2, self.swap_target.stats)
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "SWAP_RECEIVE"
            
            elif self.current_turn_state == "SWAP_RECEIVE":
                log_msg_give = self.swap_target.add_stats(self.swap_stats_cache)
                success, log_msg_lose = player.remove_stats(self.swap_stats_cache)
                log_msg_gain = player.add_stats(stats)
                success_target, log_msg_target_lose = self.swap_target.remove_stats(stats)
                
                self.log_panel.add_message(f"{player.house_name} gave {log_msg_lose.replace('paid', '')} to {self.swap_target.house_name}.", player.color)
                self.log_panel.add_message(f"{player.house_name} received {log_msg_gain.replace('gained', '')} from {self.swap_target.house_name}.", player.color)
                self.current_turn_state = "END"
            
            elif self.current_turn_state == "ABILITY_GRYFFINDOR":
                success, log_msg = player.remove_stats(stats)
                player.add_stats({"Courage": 3})
                self.log_panel.add_message(f"{player.house_name} used Bravery Surge! {log_msg} and gained 3 Courage.", player.color)
                self.current_turn_state = "ACTION"

        # --- QuizPopup Results ---
        elif isinstance(result, dict) and result.get("type") == "quiz_result":
            if result.get("correct"):
                self.log_panel.add_message(f"{player.house_name} answered the quiz correctly!", player.color)
                self.stat_collect_popup.activate_mode("gain", 2)
            else:
                self.log_panel.add_message(f"{player.house_name} answered the quiz incorrectly!", player.color)
                self.stat_collect_popup.activate_mode("lose", 2, player.stats)
            self.active_popup = self.stat_collect_popup
            self.current_turn_state = "QUIZ_REWARD"
            
        # --- NEW: Master Subject Confirm ---
        elif isinstance(result, dict) and result.get("type") == "master_subject_confirm":
            self.master_subject(player, confirmed=True) # Call with confirmation
        
        # --- Back Button ---
        elif result == "back":
            # Go back to the main action choice
            self.current_turn_state = "ACTION"

        # --- BonusCard Results ---
        elif result == "bonus_simple_closed":
            self.resolve_bonus_card(player, self.bonus_card_cache)
        
        elif isinstance(result, dict) and result.get("type") == "bonus_choice":
            if self.bonus_card_cache['type'] == 'choice_skip_or_pay':
                if result.get("choice") == "choice1": # Skip turn
                    player.skip_next_turn = True
                    self.log_panel.add_message(f"{player.house_name} chose to skip their next turn.", player.color)
                    self.current_turn_state = "END"
                else: # Pay 2 stats
                    self.stat_collect_popup.activate_mode("pay", 2, player.stats)
                    self.active_popup = self.stat_collect_popup
                    self.current_turn_state = "BONUS_PAY"
        
        elif isinstance(result, dict) and result.get("type") == "bonus_target":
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

    # --- Main Menu ---
    def handle_menu_events(self, event):
        if self.start_button.handle_event(event):
            self.game_state = "HOUSE_SELECT"

    def draw_main_menu(self, mouse_pos):
        self.screen.blit(self.bg_image, (0, 0))
        title_surf = FONT_TITLE.render(GAME_TITLE, True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(title_surf, title_rect)
        self.start_button.draw(self.screen, mouse_pos)
        
        # This check ensures menu music restarts if we come back from game over
        if not pygame.mixer.music.get_busy():
            self.run_main_menu_music()

    # --- House Select ---
    def handle_house_select_events(self, event):
        if self.select_left_button.handle_event(event):
            self.house_select_index = (self.house_select_index - 1) % len(self.house_list)
        if self.select_right_button.handle_event(event):
            self.house_select_index = (self.house_select_index + 1) % len(self.house_list)
        if self.confirm_house_button.handle_event(event):
            self.human_player_house = self.house_list[self.house_select_index]
            self.start_game()
            self.run_game_music() # Start game music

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
        desc_surf = FONT_TINY.render(house_data["ability_desc"], True, COLOR_LIGHT_GREY)
        desc_rect = desc_surf.get_rect(center=(SCREEN_WIDTH // 2, 540))
        self.screen.blit(desc_surf, desc_rect)
        
        self.select_left_button.draw(self.screen, mouse_pos)
        self.select_right_button.draw(self.screen, mouse_pos)
        self.confirm_house_button.draw(self.screen, mouse_pos)

    # --- Game Board ---
    
    def start_game(self):
        """Initialize the game state with players."""
        self.players = [] # BUG 6 FIX: Clear players at the *start* of a new game
        self.log_panel.messages = [] 
        
        all_houses = list(HOUSES.keys())
        human_house = self.human_player_house
        ai_houses = [h for h in all_houses if h != human_house]
        
        temp_players = [
            Player(player_id=0, house_name=human_house, is_ai=False)
        ]
        for i, house_name in enumerate(ai_houses):
            temp_players.append(Player(player_id=i+1, house_name=house_name, is_ai=True))
            
        random.shuffle(temp_players)
        
        self.turn_order_houses = []
        for i, player in enumerate(temp_players):
            player.turn_order = i
            self.players.append(player)
            self.turn_order_houses.append(player.house_name)
            if not player.is_ai:
                self.human_player = player
            
            start_stat_dict = HOUSES[player.house_name]["start_stat"]
            player.add_stats(start_stat_dict) # Actually add the stat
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
        if not self.players: return # Safety check for game over
        
        current_player = next(p for p in self.players if p.turn_order == self.current_player_index)
        
        if current_player.is_ai and self.active_popup is None and self.game_state == "GAME_BOARD":
            if pygame.time.get_ticks() > self.ai_action_timer:
                if self.current_turn_state == "START":
                    self.run_ai_turn_roll(current_player) # Skip START, go to ROLL
                elif self.current_turn_state == "ROLL":
                    self.run_ai_turn_roll(current_player)
                elif self.current_turn_state == "ROLLED":
                    self.land_on_space(current_player)
                elif self.current_turn_state == "PASS_START_GAIN":
                    self.run_ai_pass_start(current_player)
                elif self.current_turn_state == "ACTION":
                    self.run_ai_action(current_player)
                elif self.current_turn_state == "RENT_PAY":
                    self.run_ai_pay_rent(current_player)
                elif self.current_turn_state == "QUIZ":
                    self.run_ai_quiz(current_player)
                elif self.current_turn_state == "BONUS":
                    self.run_ai_bonus(current_player)
                elif self.current_turn_state == "EXTRA_ACTION":
                    self.run_ai_extra_action(current_player)
                elif self.current_turn_state == "SELECT_SPACE":
                    self.run_ai_select_space(current_player)
                elif self.current_turn_state == "END":
                    self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
                    self.current_turn_state = "AI_TURN_OVER"
                elif self.current_turn_state == "AI_TURN_OVER":
                    self.next_turn()

    def handle_game_board_events(self, event):
        """Handle input during the main game."""
        if not self.players: return # Safety check
        
        current_player = next(p for p in self.players if p.turn_order == self.current_player_index)
        if current_player.is_ai:
            return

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
            if "felix_felicis" in player.buffs:
                self.roll_dice_button.text = "Roll (Felix Felicis!)"
            else:
                self.roll_dice_button.text = "Roll Dice"
                
            if self.roll_dice_button.handle_event(event):
                self.roll_dice(player)

        elif self.current_turn_state == "ACTION":
            # --- BUG 1 & 2 FIX ---
            if self.collect_stats_button.handle_event(event):
                self.stat_collect_popup.activate_mode("collect_choice") 
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "ACTION_COLLECT"
                
            space_data = BOARD_SPACES[player.position]
            if space_data["type"] == "subject" and self.get_subject_owner(player.position) is None:
                if self.master_subject_button.handle_event(event):
                    self.master_subject(player, confirmed=False) # Opens confirm popup
            # --- END FIX ---
            
            if self.ability_button.handle_event(event):
                self.use_ability(player)
                
        elif self.current_turn_state == "EXTRA_ACTION": 
             if self.collect_stats_button.handle_event(event):
                self.stat_collect_popup.activate_mode("collect_choice")
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "ACTION_COLLECT"

        elif self.current_turn_state == "END":
            if self.end_turn_button.handle_event(event):
                self.next_turn()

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
            y_offset += 20
        for buff in player.buffs:
            buff_surf = FONT_TINY.render(f"- {buff.replace('_', ' ').title()}", True, COLOR_WHITE)
            self.screen.blit(buff_surf, (self.left_panel_rect.x + 10, y_offset))
            y_offset += 20
            
        y_offset += 10
        ability_title_surf = FONT_SMALL.render("House Ability:", True, COLOR_GOLD)
        self.screen.blit(ability_title_surf, (self.left_panel_rect.x + 10, y_offset))
        y_offset += 30
        
        ability_name_text = player.ability_name
        if player.ability_used:
            ability_status = "(Used)"
            ability_color = COLOR_DARK_GREY
        else:
            ability_status = "(Available)"
            ability_color = COLOR_WHITE
            
        ability_surf = FONT_TINY.render(f"{ability_name_text} {ability_status}", True, ability_color)
        self.screen.blit(ability_surf, (self.left_panel_rect.x + 10, y_offset))
        y_offset += 20
        ability_desc_rect = pygame.Rect(self.left_panel_rect.x + 10, y_offset, self.left_panel_rect.width - 20, 60)
        draw_text_wrapped(self.screen, HOUSES[player.house_name]["ability_desc"], FONT_TINY, COLOR_LIGHT_GREY, ability_desc_rect)
        

        # --- Draw Right Panel (Game Info & Log) ---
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
        log_title_surf = FONT_SMALL.render("Game Log:", True, COLOR_GOLD)
        self.screen.blit(log_title_surf, (self.bottom_right_panel_rect.x + 10, self.bottom_right_panel_rect.y + 10))
        self.log_panel.draw(self.screen)
        
        # --- Draw Action Buttons (only for human) ---
        current_player = next(p for p in self.players if p.turn_order == self.current_player_index)
        if not current_player.is_ai:
            if self.current_turn_state == "ROLL":
                self.roll_dice_button.draw(self.screen, mouse_pos)
            
            # --- BUG 1 & 5 FIX: Button Drawing Logic ---
            elif self.current_turn_state == "ACTION":
                self.collect_stats_button.draw(self.screen, mouse_pos)
                
                space_data = BOARD_SPACES[player.position]
                if space_data["type"] == "subject" and self.get_subject_owner(player.position) is None:
                    self.master_subject_button.draw(self.screen, mouse_pos)
                    cost = space_data['cost'].copy()
                    if "library_pass" in player.buffs and "W" in cost:
                        cost["W"] = max(0, cost["W"] - 1)
                    if player.house_name == "Ravenclaw" and "W" in cost and not player.ability_used:
                         cost["W"] = max(0, cost["W"] - 1)
                    self.master_subject_button.is_disabled = not player.check_stats(cost)
                
                if player.house_name == "Gryffindor" and not player.ability_used:
                    self.ability_button.is_disabled = not player.check_stats_multi(2)
                    self.ability_button.draw(self.screen, mouse_pos)
            
            elif self.current_turn_state == "EXTRA_ACTION":
                self.collect_stats_button.text = "Collect (Extra)"
                self.collect_stats_button.draw(self.screen, mouse_pos)
            
            elif self.current_turn_state == "END":
                self.end_turn_button.draw(self.screen, mouse_pos)

    # --- Game Logic ---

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
        die1 = random.randint(1, 6)
        die2 = random.randint(1, 6)
        
        if "felix_felicis" in player.buffs:
            player.buffs.remove("felix_felicis")
            if not player.is_ai:
                self.log_panel.add_message("Felix Felicis! You can choose 6 or your roll.", player.color)
                if (die1 + die2) < 6:
                    die1, die2 = 3, 3 
            else: 
                if (die1 + die2) < 6:
                    die1, die2 = 3, 3 
            self.log_panel.add_message(f"{player.house_name} used Felix Felicis!", player.color)
            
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
            if is_reroll:
                self.land_on_space(player)
            else:
                self.current_turn_state = "ROLLED"

    def land_on_space(self, player):
        """Handle the logic for landing on a board space."""
        space = BOARD_SPACES[player.position]
        self.log_panel.add_message(f"{player.house_name} landed on {space['name']}", player.color)
        self.current_turn_state = "ACTION"

        if space["type"] == "corner":
            if space["name"] == "Start Here!":
                self.current_turn_state = "ACTION"
            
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
            if owner is None:
                self.current_turn_state = "ACTION"
            elif owner == player:
                self.current_turn_state = "ACTION" 
            else:
                self.pay_rent(player, owner, space)
        
        if not self.active_popup and self.current_turn_state not in ["SELECT_SPACE", "END", "ACTION", "RENT_PAY", "QUIZ", "BONUS"] and not self.reroll_flag:
            self.check_extra_turn(player)

    def handle_space_selection(self, player, space_index):
        """Handle the click after 'Erised Mirror' or 'Conquer Subject'."""
        self.highlighted_space = None
        space_data = BOARD_SPACES[space_index]
        
        if self.selection_mode == "erised_mirror":
            self.log_panel.add_message(f"{player.house_name} teleported to {space_data['name']}!", player.color)
            player.move_to(space_index) # No pass start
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
        
    def get_all_unowned_subjects(self):
        owned = set()
        for p in self.players:
            owned.update(p.owned_subjects)
        
        unowned = []
        for i, space in enumerate(BOARD_SPACES):
            if space["type"] == "subject" and i not in owned:
                unowned.append(i)
        return unowned

    def master_subject(self, player, confirmed=False):
        """Handle the 'Master Subject' button click."""
        space_index = player.position
        space_data = BOARD_SPACES[space_index]
        
        cost = space_data['cost'].copy()
        use_ravenclaw_ability = False 
        
        if "library_pass" in player.buffs and "W" in cost:
            cost["W"] = max(0, cost["W"] - 1)
        elif player.house_name == "Ravenclaw" and "W" in cost and not player.ability_used:
             use_ravenclaw_ability = True
             cost["W"] = max(0, cost["W"] - 1)
        
        # --- BUG 1 & 2 FIX: Check cost and open popup ---
        if not confirmed:
            if not player.check_stats(cost):
                self.generic_popup.activate("Not Enough Stats!", "You don't have the stats to master this.")
                self.active_popup = self.generic_popup
                self.current_turn_state = "NOT_ENOUGH_STATS" # New state
            else:
                self.master_subject_popup.activate(space_data['name'], cost, space_data['vp'])
                self.active_popup = self.master_subject_popup
                self.current_turn_state = "ACTION_MASTER"
            return
            
        # --- Player has confirmed ---
        cost = space_data['cost'].copy() # Re-get original cost
        used_library_pass = False
        use_ravenclaw_ability = False
        
        if "library_pass" in player.buffs and "W" in cost:
            used_library_pass = True
        elif player.house_name == "Ravenclaw" and "W" in cost and not player.ability_used:
             use_ravenclaw_ability = True
        
        # We already checked stats, so we proceed
        if used_library_pass:
            player.buffs.remove("library_pass")
            self.log_panel.add_message(f"{player.house_name} used Library Pass!", player.color)
        if use_ravenclaw_ability:
            player.ability_used = True
        
        use_slytherin_ability = False
        if player.house_name == "Slytherin" and not player.ability_used:
            player.ability_used = True
            use_slytherin_ability = True
            
        log_msg = player.master_subject(space_index, space_data, self.log_panel, 
                                        use_ravenclaw_ability, use_slytherin_ability)
        self.log_panel.add_message(f"{player.house_name} {log_msg}", player.color)
        self.check_extra_turn(player)

    def pay_rent(self, payer, owner, space):
        """Handle rent payment."""
        
        if "shield_charm" in payer.buffs:
            payer.buffs.remove("shield_charm")
            self.log_panel.add_message(f"{payer.house_name} used Shield Charm to block rent!", payer.color)
            self.current_turn_state = "ACTION"
            return
            
        if payer.house_name == "Hufflepuff" and not payer.ability_used:
            if not payer.is_ai:
                # TODO: Add a popup to ask if they want to use it
                payer.ability_used = True
                self.log_panel.add_message(f"{payer.house_name} used Unwavering Loyalty to block rent!", payer.color)
                self.generic_popup.activate("Ability Used!", "You used Unwavering Loyalty to ignore the rent.")
                self.active_popup = self.generic_popup
                self.current_turn_state = "AFTER_ACTION"
            else: 
                payer.ability_used = True
                self.log_panel.add_message(f"AI {payer.house_name} used Unwavering Loyalty to block rent!", payer.color)
                self.current_turn_state = "ACTION"
            return
            
        is_doubled = payer.position in owner.doubled_subjects
        rent_amount = payer.get_rent(space, is_doubled)
        
        rent_msg = f"{payer.house_name} must pay {rent_amount} stats to {owner.house_name}."
        if is_doubled: rent_msg += " (Rent is Doubled!)"
        self.log_panel.add_message(rent_msg, payer.color)
        
        self.current_turn_state = "RENT_PAY"
        if not payer.is_ai:
            self.rent_owner = owner 
            self.stat_collect_popup.activate_mode("pay", rent_amount, payer.stats)
            self.active_popup = self.stat_collect_popup
        # AI will handle RENT_PAY in its loop

    def handle_pass_start(self, player):
        """Shared logic for when a player passes start."""
        player.pass_start_count += 1
        self.log_panel.add_message(f"{player.house_name} passed Start! (Pass {player.pass_start_count})", player.color)
        
        if not self.game_end_triggered and player.player_id == self.first_player_index and player.pass_start_count >= 3:
            self.trigger_end_game(player)
        
        self.current_turn_state = "PASS_START_GAIN"
        if not player.is_ai:
            self.stat_collect_popup.activate_mode("gain", 4)
            self.active_popup = self.stat_collect_popup
        # AI will handle PASS_START_GAIN in its loop
            
    def check_extra_turn(self, player):
        """Check for Time-Turner buff."""
        if "time_turner" in player.buffs:
            player.buffs.remove("time_turner")
            self.log_panel.add_message(f"{player.house_name} used Time-Turner for an extra action!", player.color)
            self.current_turn_state = "EXTRA_ACTION"
            if not player.is_ai:
                self.collect_stats_button.text = "Collect (Extra)"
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
                self.generic_popup.activate("Not Enough Stats!", "You need 2 stats of any type to use this.")
                self.active_popup = self.generic_popup
                self.current_turn_state = "NOT_ENOUGH_STATS"
            
    # --- Bonus Card Logic ---

    def draw_bonus_card(self, player):
        """Draw and resolve a bonus card."""
        card = random.choice(BONUS_CARDS).copy()
        self.log_panel.add_message(f"{player.house_name} drew Bonus Card: {card['title']}", player.color)
        self.bonus_card_cache = card
        
        if player.is_ai:
            return # AI will handle BONUS state in its loop

        if card['type'] in ['stat_change', 'move_to', 'skip_next_player', 'move_spaces', 'add_buff', 'reroll']:
            self.bonus_simple_popup.activate(card['title'], card['effect'])
            self.active_popup = self.bonus_simple_popup
            self.current_turn_state = "BONUS_RESOLVE"
            if card['type'] == 'reroll':
                self.reroll_flag = True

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
            log_msg = ""
            stats_to_add = {}
            stats_to_remove = {}
            for stat, value in card['value'].items():
                if value > 0:
                    stats_to_add[stat] = value
                else:
                    stats_to_remove[stat] = abs(value)
            
            if stats_to_add:
                log_msg = player.add_stats(stats_to_add)
            if stats_to_remove:
                success, log_msg_remove = player.remove_stats(stats_to_remove)
                log_msg = log_msg_remove
                
            self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
            
        elif card['type'] == 'move_to':
            player.move_to(card['value']) # No pass start
            self.log_panel.add_message(f"{player.house_name} moved to {BOARD_SPACES[card['value']]['name']}.", player.color)
            self.land_on_space(player)
            return
                
        elif card['type'] == 'skip_next_player':
            next_player_index = (player.turn_order + 1) % len(self.players)
            next_player = next(p for p in self.players if p.turn_order == next_player_index)
            next_player.skip_next_turn = True
            self.log_panel.add_message(f"{next_player.house_name} will skip their next turn!", next_player.color)
            
        elif card['type'] == 'move_spaces':
            self.move_player(player, card['value'], is_reroll=True, grant_pass_start=True)
            return 
            
        elif card['type'] == 'add_buff':
            player.buffs.append(card['value'])
            self.log_panel.add_message(f"{player.house_name} gained buff: {card['value']}", player.color)
            
        elif card['type'] == 'reroll':
            self.current_turn_state = "START"
            self.log_panel.add_message(f"{player.house_name} gets to roll again!", player.color)
            return 
            
        if not self.reroll_flag and self.current_turn_state not in ["PASS_START_GAIN", "ACTION", "SELECT_SPACE"]:
            self.current_turn_state = "END"

    def resolve_house_duel(self, player, target):
        """Handle logic for House Duel card."""
        player_roll = random.randint(1, 6)
        target_roll = random.randint(1, 6)
        self.log_panel.add_message(f"{player.house_name} rolled a {player_roll}, {target.house_name} rolled a {target_roll}.", player.color)
        
        if player_roll > target_roll:
            stolen_stat = target.get_random_stat(1)
            if stolen_stat:
                success, log_msg_remove = target.remove_stats(stolen_stat)
                log_msg = player.add_stats(stolen_stat)
                self.log_panel.add_message(f"{player.house_name} wins and steals 1 {list(stolen_stat.keys())[0]}!", player.color)
            else:
                self.log_panel.add_message(f"{target.house_name} has no stats to steal!", player.color)
        elif target_roll > player_roll:
            stolen_stat = player.get_random_stat(1)
            if stolen_stat:
                success, log_msg_remove = player.remove_stats(stolen_stat)
                log_msg = target.add_stats(stolen_stat)
                self.log_panel.add_message(f"{target.house_name} wins and steals 1 {list(stolen_stat.keys())[0]}!", target.color)
            else:
                self.log_panel.add_message(f"{player.house_name} has no stats to steal!", player.color)
        else:
            self.log_panel.add_message("It's a tie! Nothing happens.", player.color)
            
    # --- Quiz Logic ---
            
    def draw_quiz_card(self, player, quiz_house):
        """Draw a quiz card based on the *space*, not the player."""
        question = random.choice(QUIZ_QUESTIONS[quiz_house])
        self.log_panel.add_message(f"{player.house_name} must answer a {quiz_house} quiz!", player.color)
        
        if not player.is_ai:
            self.quiz_popup.activate_quiz(question)
            self.active_popup = self.quiz_popup
        else:
            self.ai_state_cache = {"question": question}
            # AI will handle QUIZ state in its loop
            
    # --- Turn & Game End Logic ---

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
            stat_total = sum(player.stats.values())
            total_score = player.vp + stat_total
            final_scores.append((player, total_score, player.vp, stat_total))
        
        def sort_key(score_data):
            player, total_score, vp, stats = score_data
            owned_count = len(player.owned_subjects)
            return (total_score, owned_count, stats)
            
        final_scores.sort(key=sort_key, reverse=True)
        
        winner = final_scores[0][0]
        
        score_text = f"WINNER: {winner.house_name} ({final_scores[0][1]} points!)\n\n"
        for i, (player, total, vp, stats) in enumerate(final_scores):
            score_text += f"{i+1}. {player.house_name}: {total} (VP: {vp} + Stats: {stats})\n"
            
        self.log_panel.add_message(f"Winner: {winner.house_name} ({final_scores[0][1]} pts)", COLOR_GOLD)
            
        self.generic_popup.activate("Game Over!", score_text)
        self.active_popup = self.generic_popup
        
        self.current_turn_state = "GAME_OVER"
        # BUG 6 FIX: Don't clear players here. It's done in start_game.

    # --- AI Turn State Machine (REWRITTEN) ---
    
    def run_ai_turn_roll(self, player):
        """AI Phase 2: Roll Dice"""
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        
        die1 = random.randint(1, 6)
        die2 = random.randint(1, 6)
        
        if "felix_felicis" in player.buffs:
            player.buffs.remove("felix_felicis")
            if (die1 + die2) < 6: die1, die2 = 3, 3
            self.log_panel.add_message("AI used Felix Felicis!", player.color)
            
        self.dice_roll = (die1, die2)
        roll_total = sum(self.dice_roll)
        self.log_panel.add_message(f"AI {player.house_name} rolled {die1} + {die2} = {roll_total}", player.color)
        
        is_first_move = player.pass_start_count == 0 and player.position == 0
        self.move_player(player, roll_total, is_first_move=is_first_move)
        # move_player will set state to ROLLED

    def run_ai_pass_start(self, player):
        """AI logic for passing start."""
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1, "Ambitious": 1}
        log_msg = player.add_stats(stats)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.land_on_space(player)

    def run_ai_pay_rent(self, player):
        """AI logic for paying rent."""
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        
        space = BOARD_SPACES[player.position]
        owner = self.get_subject_owner(player.position)
        is_doubled = player.position in owner.doubled_subjects
        rent_amount = player.get_rent(space, is_doubled)

        stats_to_pay = {}
        paid = 0
        for stat in ["Courage", "Loyalty", "Wisdom", "Ambitious"]:
            if paid < rent_amount:
                amount_we_have = player.stats.get(stat, 0)
                amount = min(amount_we_have, rent_amount - paid)
                if amount > 0:
                    stats_to_pay[stat] = amount
                    paid += amount
        
        success, log_msg = player.remove_stats(stats_to_pay)
        if success:
            owner.add_stats(stats_to_pay)
            self.log_panel.add_message(f"AI {log_msg}.", player.color)
            self.log_panel.add_message(f"{owner.house_name} gained {log_msg.replace('paid', '')}.", owner.color)
        else:
            self.log_panel.add_message(f"AI {player.house_name} could not afford rent!", player.color)
        self.current_turn_state = "ACTION"

    def run_ai_quiz(self, player):
        """AI logic for answering a quiz."""
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        
        space = BOARD_SPACES[player.position]
        question = random.choice(QUIZ_QUESTIONS[space["quiz_house"]])
        is_correct = random.random() < 0.75 # 75% chance
        
        if is_correct:
            self.log_panel.add_message(f"AI answered the {space['quiz_house']} quiz correctly!", player.color)
            stats = {"Courage": 1, "Loyalty": 1} # AI just takes 2 different
            log_msg = player.add_stats(stats)
            self.log_panel.add_message(f"AI {log_msg}.", player.color)
        else:
            self.log_panel.add_message(f"AI answered the quiz incorrectly!", player.color)
            stats_to_remove = {}
            for i in range(2):
                s = player.get_random_stat(1)
                if s:
                    stat_name = list(s.keys())[0]
                    stats_to_remove[stat_name] = stats_to_remove.get(stat_name, 0) + 1
            
            if stats_to_remove:
                success, log_msg = player.remove_stats(stats_to_remove)
                self.log_panel.add_message(f"AI {log_msg}.", player.color)
            else:
                self.log_panel.add_message("AI has no stats to lose.", player.color)
        
        self.current_turn_state = "END"
        
    def run_ai_bonus(self, player):
        """AI logic for drawing a bonus card."""
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        card = random.choice(BONUS_CARDS).copy()
        self.log_panel.add_message(f"AI {player.house_name} drew Bonus Card: {card['title']}", player.color)
        self.bonus_card_cache = card
        
        self.resolve_ai_bonus_card(player, card)
        if card['type'] not in ['reroll', 'move_to', 'move_spaces']:
            self.current_turn_state = "END"
            
    def run_ai_select_space(self, player):
        """AI logic for Erised Mirror / Conquer Subject."""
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
            else:
                self.log_panel.add_message("AI found no subjects to conquer.", player.color)
            self.current_turn_state = "END"
            
        self.selection_mode = None

    def run_ai_extra_action(self, player):
        """AI logic for Time-Turner extra action."""
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        
        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1}
        player.add_stats(stats)
        self.log_panel.add_message("AI used Time-Turner to collect 3 stats.", player.color)
        self.current_turn_state = "END"
             
    def run_ai_action(self, player):
        """AI Phase 3: Take Action (Collect or Master)"""
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        self.current_turn_state = "END" # Default to end
        
        space = BOARD_SPACES[player.position]
        made_action = False
        
        if space["type"] == "subject":
            owner = self.get_subject_owner(player.position)
            if owner is None:
                # AI logic to buy
                cost = space['cost'].copy()
                use_ravenclaw_ability = False
                if "library_pass" in player.buffs and "W" in cost:
                    cost["W"] = max(0, cost["W"] - 1)
                elif player.house_name == "Ravenclaw" and "W" in cost and not player.ability_used:
                    cost["W"] = max(0, cost["W"] - 1)
                    use_ravenclaw_ability = True
                    
                if player.check_stats(cost):
                    # Simple AI: 50/50 chance to buy if it can
                    if random.choice([True, False]):
                        use_slytherin_ability = False
                        if "library_pass" in player.buffs and "W" in cost:
                            player.buffs.remove("library_pass")
                            self.log_panel.add_message("AI used Library Pass!", player.color)
                        if use_ravenclaw_ability:
                            player.ability_used = True
                        if player.house_name == "Slytherin" and not player.ability_used:
                            player.ability_used = True
                            use_slytherin_ability = True
                            
                        log_msg = player.master_subject(player.position, space, self.log_panel, 
                                                        use_ravenclaw_ability, use_slytherin_ability)
                        self.log_panel.add_message(f"AI {log_msg}", player.color)
                        made_action = True
        
        if not made_action:
            # Default action: Collect Stats (3 different)
            stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1}
            if "study_session" in player.buffs:
                player.buffs.remove("study_session")
                stats["Ambitious"] = 1 # Collect 4
                self.log_panel.add_message("AI used Study Session!", player.color)
                
            log_msg = player.add_stats(stats)
            self.log_panel.add_message(f"AI {log_msg}.", player.color)
        
        if not self.reroll_flag:
             self.check_extra_turn(player) # Check for Time-Turner
             
    def resolve_ai_bonus_card(self, player, card):
        """AI logic for bonus cards. No popups, just logs."""
        card_type = card['type']
        
        if card_type == 'stat_change':
            log_msg = ""
            stats_to_add = {}
            stats_to_remove = {}
            for stat, value in card['value'].items():
                if value > 0:
                    stats_to_add[stat] = value
                else:
                    stats_to_remove[stat] = abs(value)
            
            if stats_to_add:
                log_msg = player.add_stats(stats_to_add)
            if stats_to_remove:
                success, log_msg_remove = player.remove_stats(stats_to_remove)
                log_msg = log_msg_remove
            self.log_panel.add_message(f"AI {log_msg}.", player.color)
            
        elif card_type == 'choice_skip_or_pay':
            if player.check_stats_multi(2):
                stats_to_remove = {}
                for i in range(2):
                    s = player.get_random_stat(1)
                    if s:
                        stat_name = list(s.keys())[0]
                        stats_to_remove[stat_name] = stats_to_remove.get(stat_name, 0) + 1
                
                if stats_to_remove:
                    success, log_msg = player.remove_stats(stats_to_remove)
                    self.log_panel.add_message(f"AI chose to pay 2 stats.", player.color)
                else:
                    player.skip_next_turn = True
                    self.log_panel.add_message(f"AI chose to skip next turn (no stats).", player.color)
            else:
                player.skip_next_turn = True
                self.log_panel.add_message(f"AI chose to skip next turn.", player.color)
                
        elif card_type == 'reroll':
            self.log_panel.add_message("AI gets to roll again!", player.color)
            self.reroll_flag = True
            self.current_turn_state = "START"
            
        elif card_type == 'swap_stats':
            p_left, p_right = player.get_adjacent_players(self.players)
            target = random.choice([p_left, p_right])
            
            stats_to_give = player.get_random_stat(1)
            stats_to_take = target.get_random_stat(1)
            
            if stats_to_give:
                success, log_msg_remove = player.remove_stats(stats_to_give)
                target.add_stats(stats_to_give)
                self.log_panel.add_message(f"AI gave {target.house_name} 1 stat.", player.color)
            if stats_to_take:
                success, log_msg_remove = target.remove_stats(stats_to_take)
                player.add_stats(stats_to_take)
                self.log_panel.add_message(f"AI took 1 stat from {target.house_name}.", player.color)

        elif card_type == 'move_to':
            player.move_to(card['value'])
            self.log_panel.add_message(f"AI moved to {BOARD_SPACES[card['value']]['name']}.", player.color)
            self.land_on_space(player)
                
        elif card_type == 'skip_next_player':
            next_player_index = (player.turn_order + 1) % len(self.players)
            next_player = next(p for p in self.players if p.turn_order == next_player_index)
            next_player.skip_next_turn = True
            self.log_panel.add_message(f"{next_player.house_name} will skip their next turn!", next_player.color)
            
        elif card_type == 'move_spaces':
            self.move_player(player, card['value'], is_reroll=True, grant_pass_start=True)
            
        elif card_type == 'add_buff':
            player.buffs.append(card['value'])
            self.log_panel.add_message(f"AI gained buff: {card['value']}", player.color)
            
        elif card_type == 'house_duel':
            p_left, p_right = player.get_adjacent_players(self.players)
            target = random.choice([p_left, p_right])
            self.log_panel.add_message(f"AI challenged {target.house_name} to a duel!", player.color)
            self.resolve_house_duel(player, target)


if __name__ == "__main__":
    game = Game()
    game.run()