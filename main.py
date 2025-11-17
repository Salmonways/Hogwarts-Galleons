# main.py
import pygame
import sys
import random
import time
import os
import glob

from settings import *
from ui_elements import (
    Button, Popup, StatCollectPopup, QuizPopup, LogPanel, RentPopup,
    BonusCardPopup, ChoiceBonusPopup, TargetPlayerPopup, MasterSubjectPopup,
    draw_text_wrapped, HouseSelectionUI, GameOverPopup, DiceAnimation, PlayerToken,
    FelixFelicisPopup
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
        pygame.display.set_caption("Hogwarts Galleons")
        self.clock = pygame.time.Clock()

        self.game_state = "MAIN_MENU"

        self.players = []
        self.player_tokens = []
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

        # --- Popups ---
        self.generic_popup = Popup("Title", "Message")
        self.stat_collect_popup = StatCollectPopup()
        self.quiz_popup = QuizPopup()
        self.master_subject_popup = MasterSubjectPopup()
        self.bonus_simple_popup = BonusCardPopup("Title", "Effect")
        self.bonus_choice_popup = ChoiceBonusPopup()
        self.bonus_target_popup = TargetPlayerPopup()
        self.game_over_popup = GameOverPopup()
        self.rent_popup = RentPopup()
        self.felix_felicis_popup = FelixFelicisPopup()
        self.active_popup = None
        
        # --- Animations ---
        self.dice_animation = DiceAnimation(self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 80)
        self.active_animation = None

        self.dice_roll = (0, 0)
        self.current_turn_state = "START"
        self.human_player = None
        self.highlighted_spaces = None
        self.selection_mode = None # For Erised Mirror, etc.
        self.rent_owner = None
        self.swap_target = None
        self.swap_stats_cache = None
        self.bonus_card_cache = None
        self.quiz_was_correct = None
        self.felix_roll_cache = []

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
            self.bg_image = pygame.image.load(resource_path("assets/background.png")).convert()
            self.bg_image = pygame.transform.scale(self.bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
            self.game_title_img = pygame.image.load(resource_path("assets/GameTitle.png")).convert_alpha()
            self.game_title_img = pygame.transform.scale(self.game_title_img, (1000, 1000))
            self.tutorial_img = pygame.image.load(resource_path("assets/Tutorial.png")).convert()
            self.tutorial_img = pygame.transform.scale(self.tutorial_img, (SCREEN_WIDTH * 0.8, SCREEN_HEIGHT * 0.8))
        except Exception as e:
            print(f"Error loading UI images: {e}")
            self.bg_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.bg_image.fill(COLOR_DARK_GREY)
            self.game_title_img = None
            self.tutorial_img = None

        self.house_images = {}
        for house in HOUSES:
            try:
                icon_path = resource_path(f"assets/house_icon/{house}Icon.png")
                img = pygame.image.load(icon_path).convert_alpha()
                self.house_images[house] = pygame.transform.scale(img, (400, 400))
            except Exception as e:
                print(f"Could not load house icon {icon_path}: {e}")
                self.house_images[house] = None

        self.game_music_playlist = []
        try:
            music_files = glob.glob(os.path.join(resource_path("assets/music/"), "*.mp3"))
            self.game_music_playlist = [f for f in music_files if "theme1.mp3" not in os.path.basename(f)]
            if not self.game_music_playlist:
                print("Warning: No game music files found in assets/music/ (excluding theme1.mp3)")
        except Exception as e:
            print(f"Error loading game music: {e}")

    def play_menu_music(self):
        try:
            pygame.mixer.music.load(resource_path(os.path.join("assets", "music", "theme1.mp3")))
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
        self.tutorial_button = Button((SCREEN_WIDTH - 200) // 2, 500, 200, 70, "Tutorial", FONT_MEDIUM, COLOR_LIGHT_GREY, COLOR_GOLD)
        self.back_to_menu_button = Button(20, SCREEN_HEIGHT - 70, 150, 50, "Back to Menu", FONT_SMALL, COLOR_LIGHT_GREY, COLOR_GOLD)

        self.house_selection_ui = HouseSelectionUI(self.house_images)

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
        try:
            while True:
                events = pygame.event.get()
                mouse_pos = pygame.mouse.get_pos()
                dt = self.clock.tick(FPS) / 1000.0

                for event in events:
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

                    if event.type == SONG_END and self.game_state == "GAME_BOARD":
                        self.handle_song_end()

                    self.log_panel.handle_event(event)

                    if self.active_animation:
                        continue
                    
                    if self.active_popup:
                        popup_result = self.active_popup.handle_event(event)
                        if popup_result is not None:
                            self.handle_popup_result(popup_result)
                        continue

                    if self.game_state == "MAIN_MENU":
                        self.handle_menu_events(event)
                    elif self.game_state == "TUTORIAL":
                        self.handle_tutorial_events(event)
                    elif self.game_state == "HOUSE_SELECT":
                        self.handle_house_select_events(event)
                    elif self.game_state == "GAME_BOARD":
                        self.handle_game_board_events(event)

                if self.active_animation:
                    self.active_animation.update(dt)
                    if self.active_animation.is_finished:
                        self.handle_animation_finish()
                elif self.game_state == "GAME_BOARD":
                    self.update_game_board(mouse_pos)

                self.screen.fill(COLOR_BLACK)

                if self.game_state == "MAIN_MENU":
                    self.draw_main_menu(mouse_pos)
                elif self.game_state == "TUTORIAL":
                    self.draw_tutorial_page(mouse_pos)
                elif self.game_state == "HOUSE_SELECT":
                    self.draw_house_select(mouse_pos)
                elif self.game_state == "GAME_BOARD":
                    self.draw_game_board(mouse_pos)

                if self.active_popup:
                    self.active_popup.draw(self.screen, mouse_pos)
                
                if self.active_animation:
                    if isinstance(self.active_animation, PlayerToken):
                        self.active_animation.draw(self.screen, self.player_tokens)
                    else:
                        self.active_animation.draw(self.screen)

                pygame.display.flip()
        except Exception as e:
            with open("crash_log.txt", "w") as f:
                import traceback
                f.write(f"An error occurred: {e}\n")
                f.write(traceback.format_exc())
            pygame.quit()
            sys.exit()

    def handle_animation_finish(self):
        animation_type = self.active_animation.anim_type
        self.active_animation = None
        player = self.get_current_player()

        if animation_type == "DICE":
            self.move_player(player, sum(self.dice_roll), move_type='dice')
        elif animation_type == "TOKEN_MOVE":
            if player.passed_start_this_move:
                self.current_turn_state = "PASS_START_GAIN"
                self.handle_pass_start(player)
            else:
                self.current_turn_state = "ROLLED"

    def handle_popup_result(self, result):
        player = self.get_current_player()
        if not player: return

        if result == "back":
            self.active_popup = None
            if self.current_turn_state == "START_HERE_GAIN":
                self.current_turn_state = "END"
            elif self.current_turn_state in ["ACTION_COLLECT", "ACTION_MASTER", "ABILITY_GRYFFINDOR"]:
                self.current_turn_state = "ACTION"
            return

        if result == "closed":
            self.active_popup = None
            if self.current_turn_state == "START":
                if not player.is_ai: self.current_turn_state = "ROLL"
            elif self.current_turn_state in ["ROLLED", "AFTER_ACTION"]:
                self.land_on_space(player)
            elif self.current_turn_state == "START_HERE_GAIN":
                self.current_turn_state = "END"
            elif self.current_turn_state == "HAUNTED_END":
                self.current_turn_state = "END"
            elif self.current_turn_state == "NOT_ENOUGH_STATS":
                self.current_turn_state = "ACTION"
            return
        
        if isinstance(result, dict) and result.get("type") == "game_over_choice":
            self.active_popup = None
            if result['choice'] == 'rematch':
                self.game_state = "HOUSE_SELECT"
                self.play_menu_music()
            else:
                self.game_state = "MAIN_MENU"
                self.play_menu_music()
            return

        if isinstance(result, dict) and result.get("type") == "stats_chosen":
            self.active_popup = None
            stats = result.get("stats", {})
            
            if not stats:
                self.log_panel.add_message(f"{player.house_name} did not select any stats.", player.color)
                if self.current_turn_state == "ACTION_COLLECT":
                    self.current_turn_state = "ACTION"
                elif self.current_turn_state == "PASS_START_GAIN":
                    self.current_turn_state = "ROLLED"
                return

            if self.current_turn_state == "PASS_START_GAIN":
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.current_turn_state = "ROLLED"

            elif self.current_turn_state == "START_HERE_GAIN":
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.current_turn_state = "END"

            elif self.current_turn_state == "ACTION_COLLECT":
                log_msg = player.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.check_extra_turn(player)

            elif self.current_turn_state == "ABILITY_GRYFFINDOR":
                player.remove_stats(stats, force=True)
                player.add_stats({"Courage": 3})
                player.ability_used = True
                self.log_panel.add_message(f"{player.house_name} used Bravery Surge! Paid 2 stats for +3 Courage.", player.color)
                self.current_turn_state = "ACTION"
            
            elif self.current_turn_state == "RENT_PAY":
                success, log_msg = player.remove_stats(stats, force=True) 
                self.rent_owner.add_stats(stats)
                self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.log_panel.add_message(f"{self.rent_owner.house_name} gained stats from rent.", self.rent_owner.color)
                self.current_turn_state = "ACTION"
            
            elif self.current_turn_state == "QUIZ_REWARD":
                if self.quiz_was_correct:
                    log_msg = player.add_stats(stats)
                    self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                else:
                    success, log_msg = player.remove_stats(stats, force=True)
                    self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
                self.quiz_was_correct = None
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

        elif isinstance(result, dict) and result.get("type") == "rent_choice":
            self.active_popup = None
            choice = result.get("choice")
            
            if choice == "pay":
                space = BOARD_SPACES[player.position]
                is_doubled = player.position in self.rent_owner.doubled_subjects
                rent_amount = player.get_rent(space, is_doubled)
                self.stat_collect_popup.activate_mode("pay", rent_amount, player.stats)
                self.active_popup = self.stat_collect_popup
                # self.current_turn_state remains "RENT_PAY"
            
            elif choice == "hufflepuff_ability":
                player.ability_used = True
                self.log_panel.add_message(f"{player.house_name} used Unwavering Loyalty to ignore rent!", player.color)
                self.current_turn_state = "ACTION"

            elif choice == "shield_charm":
                player.buffs.remove("shield_charm")
                self.log_panel.add_message(f"{player.house_name} used a Shield Charm to block rent!", player.color)
                self.current_turn_state = "ACTION"

        elif isinstance(result, dict) and result.get("type") == "quiz_result":
            self.active_popup = None
            self.quiz_was_correct = result.get("correct")
            if self.quiz_was_correct:
                self.log_panel.add_message(f"{player.house_name} answered the quiz correctly!", player.color)
                self.stat_collect_popup.activate_mode("gain", 2, title="Correct! Gain 2 Stats")
            else:
                self.log_panel.add_message(f"{player.house_name} answered the quiz incorrectly!", player.color)
                self.stat_collect_popup.activate_mode("lose", 2, player.stats, title="Incorrect! Lose 2 Stats", force_allow=True)
            self.active_popup = self.stat_collect_popup
            self.current_turn_state = "QUIZ_REWARD"

        elif isinstance(result, dict) and result.get("type") == "master_subject_confirm":
            self.active_popup = None
            self.master_subject(player, confirmed=True, choice=result.get('choice'))

        elif result == "bonus_simple_closed":
            self.active_popup = None
            self.resolve_bonus_card(player, self.bonus_card_cache)
        
        elif isinstance(result, dict) and result.get("type") == "bonus_choice":
            self.active_popup = None
            card_type = self.bonus_card_cache['type']
            choice = result.get("choice")

            if card_type == 'choice_skip_or_pay':
                if choice == "choice1":
                    player.skip_next_turn = True
                    self.log_panel.add_message(f"{player.house_name} chose to skip their next turn.", player.color)
                    self.current_turn_state = "END"
                else:
                    self.stat_collect_popup.activate_mode("pay", 2, player.stats, force_allow=True)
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

        elif isinstance(result, dict) and result.get("type") == "felix_roll":
            self.active_popup = None
            value = result.get("value")
            if self.current_turn_state == "FELIX_ROLL_1":
                self.felix_roll_cache.append(value)
                self.current_turn_state = "FELIX_ROLL_2"
                self.felix_felicis_popup.activate(2)
                self.active_popup = self.felix_felicis_popup
            elif self.current_turn_state == "FELIX_ROLL_2":
                self.felix_roll_cache.append(value)
                player.buffs.remove("felix_felicis")
                
                die1, die2 = self.felix_roll_cache
                self.dice_roll = (die1, die2)
                self.log_panel.add_message(f"{player.house_name} used Felix Felicis to choose {die1} + {die2} = {sum(self.dice_roll)}", player.color)
                
                self.dice_animation.start(die1, die2)
                self.active_animation = self.dice_animation
                self.current_turn_state = "ANIMATING"
                self.felix_roll_cache = []

    def handle_menu_events(self, event):
        if self.start_button.handle_event(event):
            self.game_state = "HOUSE_SELECT"
        if self.tutorial_button.handle_event(event):
            self.game_state = "TUTORIAL"

    def handle_tutorial_events(self, event):
        if self.back_to_menu_button.handle_event(event):
            self.game_state = "MAIN_MENU"

    def draw_main_menu(self, mouse_pos):
        self.screen.blit(self.bg_image, (0, 0))
        if self.game_title_img:
            title_rect = self.game_title_img.get_rect(center=(SCREEN_WIDTH // 2, 200))
            self.screen.blit(self.game_title_img, title_rect)
        else:
            title_surf = FONT_TITLE.render("Hogwarts Galleons", True, COLOR_GOLD)
            title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 200))
            self.screen.blit(title_surf, title_rect)

        self.start_button.draw(self.screen, mouse_pos)
        self.tutorial_button.draw(self.screen, mouse_pos)

    def draw_tutorial_page(self, mouse_pos):
        self.screen.blit(self.bg_image, (0, 0))
        if self.tutorial_img:
            img_rect = self.tutorial_img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(self.tutorial_img, img_rect)
        self.back_to_menu_button.draw(self.screen, mouse_pos)

    def handle_house_select_events(self, event):
        result = self.house_selection_ui.handle_event(event)
        if result:
            if result['type'] == 'confirm':
                self.human_player_house = result['house']
                self.start_game()
                self.play_game_music()
            elif result['type'] == 'back':
                self.game_state = "MAIN_MENU"

    def draw_house_select(self, mouse_pos):
        self.screen.blit(self.bg_image, (0, 0))
        self.house_selection_ui.draw(self.screen, mouse_pos)

    def start_game(self):
        self.log_panel.clear()
        self.game_end_triggered = False
        self.final_turns_remaining = 0
        self.dice_roll = (0, 0)

        all_houses = list(HOUSES.keys())
        human_house = self.human_player_house
        ai_houses = [h for h in all_houses if h != human_house]

        temp_players = [Player(player_id=0, house_name=human_house, is_ai=False)]
        for i, house_name in enumerate(ai_houses):
            temp_players.append(Player(player_id=i + 1, house_name=house_name, is_ai=True))

        random.shuffle(temp_players)

        self.players = []
        self.player_tokens = []
        self.turn_order_houses = []
        for i, p in enumerate(temp_players):
            p.reset()
            p.turn_order = i
            self.players.append(p)
            self.player_tokens.append(PlayerToken(p, self.board.space_rects))
            self.turn_order_houses.append(p.house_name)
            if not p.is_ai:
                self.human_player = p

            start_stat_dict = HOUSES[p.house_name]["start_stat"]
            p.add_stats(start_stat_dict)
            stat_name = list(start_stat_dict.keys())[0]
            stat_value = list(start_stat_dict.values())[0]
            self.log_panel.add_message(f"{p.house_name} gains +{stat_value} {stat_name} by default.", p.color)

        order_text = "Turn Order: 1. {} 2. {} 3. {} 4. {}".format(*self.turn_order_houses)
        self.log_panel.add_message("--- NEW GAME STARTED ---", COLOR_GOLD)
        self.log_panel.add_message(f"Turn Order: {', '.join(self.turn_order_houses)}", COLOR_WHITE)

        self.generic_popup.activate("Turn Order", order_text)
        self.active_popup = self.generic_popup

        self.current_player_index = 0
        self.first_player_index = next((p.player_id for p in self.players if p.turn_order == 0), 0)
        
        self.game_state = "GAME_BOARD"
        self.start_player_turn(is_first_turn=True)

    def update_game_board(self, mouse_pos):
        current_player = self.get_current_player()
        if not current_player: return

        for token in self.player_tokens:
            token.update()

        if self.current_turn_state == "ROLLED":
            self.land_on_space(current_player)
            return

        if current_player.is_ai and self.active_popup is None and self.active_animation is None:
            if pygame.time.get_ticks() > self.ai_action_timer:
                if self.current_turn_state == "START": self.run_ai_turn_start(current_player)
                elif self.current_turn_state == "ROLL": self.run_ai_turn_roll(current_player)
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
        current_player = self.get_current_player()
        if not current_player or current_player.is_ai: return

        player = current_player

        if self.current_turn_state == "SELECT_SPACE":
            if event.type == pygame.MOUSEMOTION:
                space_index = self.board.get_space_at(event.pos)
                if space_index is not None:
                    self.highlighted_spaces = [space_index]
                else:
                    self.highlighted_spaces = None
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
            if self.roll_dice_button.handle_event(event): self.roll_dice(player)

        elif self.current_turn_state in ["ACTION", "EXTRA_ACTION"]:
            if self.collect_stats_button.handle_event(event):
                player.action_taken_this_turn = True
                self.stat_collect_popup.activate_mode("collect_choice")
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "ACTION_COLLECT"

            if self.current_turn_state == "ACTION":
                space_data = BOARD_SPACES[player.position]
                if space_data["type"] == "subject" and self.get_subject_owner(player.position) is None:
                    if self.master_subject_button.handle_event(event):
                        player.action_taken_this_turn = True
                        self.master_subject(player, confirmed=False)

                if self.ability_button.handle_event(event): self.use_ability(player)

        elif self.current_turn_state == "END":
            if self.end_turn_button.handle_event(event):
                self.next_turn()

    def draw_game_board(self, mouse_pos):
        self.screen.fill(COLOR_BLACK)
        self.board.draw(self.screen, self.players, self.player_tokens, self.highlighted_spaces)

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
        current_player = self.get_current_player()
        if not current_player: return

        title_surf = FONT_SMALL.render("Current Turn:", True, COLOR_GOLD)
        self.screen.blit(title_surf, (self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 10))
        player_name_surf = FONT_MEDIUM.render(current_player.house_name, True, current_player.color)
        self.screen.blit(player_name_surf, (self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 40))
        
        if not self.active_animation or self.active_animation.anim_type != "DICE":
            roll_text = f"Roll: {self.dice_roll[0]} + {self.dice_roll[1]} = {sum(self.dice_roll)}"
            roll_surf = FONT_SMALL.render(roll_text, True, COLOR_WHITE)
            self.screen.blit(roll_surf, (self.top_right_panel_rect.x + 10, self.top_right_panel_rect.y + 80))

        y_offset = self.top_right_panel_rect.y + 115
        other_title_surf = FONT_SMALL.render("Other Players:", True, COLOR_GOLD)
        self.screen.blit(other_title_surf, (self.top_right_panel_rect.x + 10, y_offset))
        y_offset += 25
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
            
            can_master = (self.current_turn_state == "ACTION" and 
                          BOARD_SPACES[player.position]["type"] == "subject" and 
                          self.get_subject_owner(player.position) is None)
            self.master_subject_button.is_disabled = not can_master

            can_use_ability = (self.current_turn_state == "ACTION" and 
                               not player.ability_used and 
                               player.house_name == "Gryffindor" and 
                               not player.action_taken_this_turn)
            self.ability_button.is_disabled = not can_use_ability
            
            self.end_turn_button.is_disabled = self.current_turn_state != "END"

            self.roll_dice_button.draw(self.screen, mouse_pos)
            self.collect_stats_button.draw(self.screen, mouse_pos)
            self.master_subject_button.draw(self.screen, mouse_pos)
            
            if player.house_name == "Gryffindor":
                self.ability_button.draw(self.screen, mouse_pos)

            self.end_turn_button.draw(self.screen, mouse_pos)

    def get_current_player(self):
        if not self.players: return None
        try:
            return next(p for p in self.players if p.turn_order == self.current_player_index)
        except StopIteration:
            return None

    def start_player_turn(self, is_first_turn=False):
        player = self.get_current_player()
        if not player: return

        self.current_turn_state = "START"
        self.dice_roll = (0, 0)
        player.action_taken_this_turn = False
        self.collect_stats_button.text = "Collect Stats"

        self.log_panel.add_message(f"- Starting turn for {player.house_name} (Turn {self.current_player_index}) -", player.color)

        if player.skip_next_turn:
            player.skip_next_turn = False
            self.log_panel.add_message(f"{player.house_name} skips their turn (skip_next_turn was True).", player.color)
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
            if "felix_felicis" in player.buffs:
                self.current_turn_state = "FELIX_ROLL_1"
                self.felix_felicis_popup.activate(1)
                self.active_popup = self.felix_felicis_popup
            elif is_first_turn and player.turn_order == 0:
                self.current_turn_state = "ROLL"
            else:
                self.generic_popup.activate("Your Turn!", f"{player.house_name}, it's your turn. Roll the dice!")
                self.active_popup = self.generic_popup

    def roll_dice(self, player):
        die1, die2 = random.randint(1, 6), random.randint(1, 6)

        self.dice_roll = (die1, die2)
        if self.dice_roll[0] == self.dice_roll[1]:
            self.log_panel.add_message(f"{player.house_name} rolled doubles!", player.color)

        self.log_panel.add_message(f"{player.house_name} rolled {die1} + {die2} = {sum(self.dice_roll)}", player.color)
        
        self.dice_animation.start(die1, die2)
        self.active_animation = self.dice_animation
        self.current_turn_state = "ANIMATING"

    def move_player(self, player, steps, move_type='dice'):
        path = player.get_move_path(steps)
        player_token = next(t for t in self.player_tokens if t.player == player)
        
        # For dice moves, use pause. For teleports, slide smoothly.
        use_pause = (move_type == 'dice')
        player_token.start_move(path, use_pause=use_pause)
        
        self.active_animation = player_token
        self.current_turn_state = "ANIMATING"

    def get_subject_owner(self, space_index):
        for p in self.players:
            if space_index in p.owned_subjects:
                return p
        return None

    def land_on_space(self, player):
        space = BOARD_SPACES[player.position]
        self.log_panel.add_message(f"{player.house_name} landed on {space['name']}", player.color)

        if space["type"] == "corner":
            if space["name"] == "Start Here!":
                if "no_start_bonus" in player.buffs:
                    player.buffs.remove("no_start_bonus")
                    self.log_panel.add_message("...but gets no bonus this time.", player.color)
                    self.current_turn_state = "END"
                else:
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
                        self.highlighted_spaces = player.owned_subjects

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

    def handle_space_selection(self, player, space_index):
        self.highlighted_spaces = None
        space_data = BOARD_SPACES[space_index]
        
        if self.selection_mode == "erised_mirror":
            self.log_panel.add_message(f"{player.house_name} teleported to {space_data['name']}!", player.color)
            
            # Update player's logical position and prevent start bonus
            player.move_to(space_index, no_pass_bonus=True)
            
            # Start a smooth slide animation
            player_token = next(t for t in self.player_tokens if t.player == player)
            player_token.start_move([space_index], use_pause=False)
            
            self.active_animation = player_token
            self.current_turn_state = "ANIMATING" # Wait for animation to finish
            # handle_animation_finish will call land_on_space after this
            
        elif self.selection_mode == "conquer_subject":
            if space_index in player.owned_subjects:
                # Clear all other doubled subjects first
                for p in self.players:
                    p.doubled_subjects.clear()
                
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

    def handle_pass_start(self, player):
        player.pass_start_count += 1
        self.log_panel.add_message(f"{player.house_name} passed Start! (Pass {player.pass_start_count})", player.color)

        if not self.game_end_triggered and player.player_id == self.first_player_index and player.pass_start_count >= 3:
            self.trigger_end_game(player)

        # Give +4 stats for passing start
        self.log_panel.add_message(f"{player.house_name} gets a bonus for passing Start!", player.color)
        if not player.is_ai:
            self.stat_collect_popup.activate_mode("gain", 4, title="Passed Start! Gain 4 Stats")
            self.active_popup = self.stat_collect_popup

    def use_ability(self, player):
        if player.ability_used:
            self.generic_popup.activate("Ability Used", "You have already used your house ability.")
            self.active_popup = self.generic_popup
            return

        house = player.house_name
        if house == "Gryffindor":
            if player.action_taken_this_turn:
                self.generic_popup.activate("Action Already Taken", "You can only use your ability before other actions.")
                self.active_popup = self.generic_popup
                return

            if player.check_stats_multi(2):
                self.log_panel.add_message(f"{player.house_name} is using Bravery Surge!", player.color)
                self.stat_collect_popup.activate_mode("pay", 2, player.stats, force_allow=True)
                self.active_popup = self.stat_collect_popup
                self.current_turn_state = "ABILITY_GRYFFINDOR"
            else:
                self.generic_popup.activate("Not Enough Stats", "You need a stat with more than 2 points to use this.")
                self.active_popup = self.generic_popup
        
        elif house == "Hufflepuff":
            self.generic_popup.activate("Passive Ability", "This ability can be used when you have to pay rent.")
            self.active_popup = self.generic_popup

        elif house == "Ravenclaw" or house == "Slytherin":
            self.generic_popup.activate("Passive Ability", "This ability is applied automatically when you master a subject.")
            self.active_popup = self.generic_popup

    def master_subject(self, player, confirmed=False, choice=None):
        player.action_taken_this_turn = True
        space_index = player.position
        space_data = BOARD_SPACES[space_index]
        
        ravenclaw_available = player.house_name == "Ravenclaw" and not player.ability_used and "W" in space_data['cost']
        library_pass_available = "library_pass" in player.buffs and "W" in space_data['cost']

        if not confirmed:
            self.master_subject_popup.activate(
                space_data['name'], space_data['cost'], space_data['vp'],
                ravenclaw_available, library_pass_available
            )
            self.active_popup = self.master_subject_popup
            self.current_turn_state = "ACTION_MASTER"
            return

        cost = space_data['cost'].copy()
        used_ravenclaw = False
        
        if choice == 'ravenclaw' and ravenclaw_available:
            cost["W"] = max(0, cost["W"] - 1)
            used_ravenclaw = True
        elif choice == 'library' and library_pass_available:
            cost["W"] = max(0, cost["W"] - 1)
            player.buffs.remove("library_pass")
            self.log_panel.add_message(f"{player.house_name} used Library Pass!", player.color)

        if not player.check_stats(cost):
            self.generic_popup.activate("Not Enough Stats!", "You don't have the stats to master this.")
            self.active_popup = self.generic_popup
            self.current_turn_state = "NOT_ENOUGH_STATS"
            return
        
        if used_ravenclaw:
            player.ability_used = True
        
        use_slytherin = player.house_name == "Slytherin" and not player.ability_used
        if use_slytherin:
            player.ability_used = True
            
        log_msg = player.master_subject(space_index, space_data, self.log_panel, used_ravenclaw, use_slytherin, cost)
        self.log_panel.add_message(f"{player.house_name} {log_msg}", player.color)
        self.check_extra_turn(player)

    def check_extra_turn(self, player):
        if "time_turner" in player.buffs:
            player.buffs.remove("time_turner")
            self.log_panel.add_message(f"{player.house_name} used Time-Turner for an extra action!", player.color)
            self.current_turn_state = "EXTRA_ACTION"
            if not player.is_ai: self.collect_stats_button.text = "Collect (Extra)"
        else:
            self.current_turn_state = "END"

    def pay_rent(self, payer, owner, space):
        self.current_turn_state = "RENT_PAY"
        self.rent_owner = owner
        
        is_doubled = payer.position in owner.doubled_subjects
        rent_amount = payer.get_rent(space, is_doubled)
        
        rent_msg = f"{payer.house_name} must pay {rent_amount} stats to {owner.house_name}."
        if is_doubled: rent_msg += " (Rent is Doubled!)"
        self.log_panel.add_message(rent_msg, payer.color)
        
        if not payer.is_ai:
            hufflepuff_available = payer.house_name == "Hufflepuff" and not payer.ability_used
            shield_available = "shield_charm" in payer.buffs
            
            if hufflepuff_available or shield_available:
                self.rent_popup.activate(rent_amount, hufflepuff_available, shield_available)
                self.active_popup = self.rent_popup
            else:
                # No options, go directly to payment
                self.stat_collect_popup.activate_mode("pay", rent_amount, payer.stats, force_allow=True)
                self.active_popup = self.stat_collect_popup

    def draw_bonus_card(self, player):
        card = random.choice(BONUS_CARDS).copy()
        self.log_panel.add_message(f"{player.house_name} drew Bonus Card: {card['title']}", player.color)
        self.log_panel.add_message(f"Effect: {card['effect']}", COLOR_GOLD)
        self.bonus_card_cache = card

        if player.is_ai:
            self.current_turn_state = "BONUS"
            return

        card_type = card['type']
        if card_type in ['stat_change', 'move_to', 'skip_next_player', 'move_spaces', 'add_buff', 'reroll', 'return_to_start']:
            self.bonus_simple_popup.activate(card['title'], card['effect'])
            self.active_popup = self.bonus_simple_popup
            self.current_turn_state = "BONUS_RESOLVE"

        elif card_type == 'choice_skip_or_pay':
            self.bonus_choice_popup.activate(card['title'], card['effect'], "Skip Turn", "Pay 2 Stats")
            self.active_popup = self.bonus_choice_popup

        elif card_type in ['swap_stats', 'house_duel']:
            opponents = [p for p in self.players if p != player]
            if not opponents:
                self.log_panel.add_message("No opponents to target!", COLOR_YELLOW)
                self.current_turn_state = "END"
                return
            self.bonus_target_popup.activate(card['title'], card['effect'], opponents)
            self.active_popup = self.bonus_target_popup

    def resolve_bonus_card(self, player, card):
        card_type = card['type']

        if card_type == 'stat_change':
            log_msg = player.add_stats(card['value'])
            self.log_panel.add_message(f"{player.house_name} {log_msg}.", player.color)
            self.current_turn_state = "END"

        elif card_type == 'move_to':
            player.move_to(card['value'], no_pass_bonus=card.get('no_pass_bonus', False))
            self.move_player(player, 0, move_type='teleport')
            self.log_panel.add_message(f"{player.house_name} moved to {BOARD_SPACES[card['value']]['name']}.", player.color)
            self.land_on_space(player)
            return

        elif card_type == 'return_to_start':
            player.move_to(0, no_pass_bonus=True)
            self.move_player(player, 0, move_type='teleport')
            self.log_panel.add_message(f"{player.house_name} returned to Start.", player.color)
            self.land_on_space(player)
            return

        elif card_type == 'skip_next_player':
            # FIX: Add a special case for "Broom Boost" if it's misidentified.
            if card['title'] == 'Broom Boost':
                self.log_panel.add_message(f"Player moves {card.get('value', 2)} extra spaces.", player.color)
                self.move_player(player, card.get('value', 2), move_type='dice')
                return

            next_player_index = (self.current_player_index + 1) % len(self.players)
            next_player = next(p for p in self.players if p.turn_order == next_player_index)
            next_player.skip_next_turn = True
            self.log_panel.add_message(f"{next_player.house_name} will skip their next turn.", COLOR_YELLOW)
            self.current_turn_state = "END"

        elif card_type == 'move_spaces':
            self.log_panel.add_message(f"Player moves {card['value']} extra spaces.", player.color)
            self.move_player(player, card['value'], move_type='dice')
            return

        elif card_type == 'add_buff':
            player.buffs.append(card['value'])
            self.log_panel.add_message(f"Player gained buff: {card['value']}.", player.color)
            self.current_turn_state = "END"

        elif card_type == 'reroll':
            self.log_panel.add_message(f"{player.house_name} gets to roll the dice again!", player.color)
            self.current_turn_state = "ROLL"
            return
        
        else:
             self.current_turn_state = "END"

    def resolve_house_duel(self, player, target):
        player_roll, target_roll = random.randint(1, 6), random.randint(1, 6)
        self.log_panel.add_message(f"{player.house_name} rolled a {player_roll}, {target.house_name} rolled a {target_roll}.", player.color)
        
        winner, loser = (player, target) if player_roll > target_roll else (target, player)
        if player_roll == target_roll:
            self.log_panel.add_message("It's a tie! Nothing happens.", player.color)
        else:
            stolen_stat = loser.get_random_stat_to_steal()
            if stolen_stat:
                loser.remove_stats({stolen_stat: 1}, force=True)
                winner.add_stats({stolen_stat: 1})
                self.log_panel.add_message(f"{winner.house_name} wins and steals 1 {stolen_stat}!", winner.color)
            else:
                self.log_panel.add_message(f"{loser.house_name} has no stats to steal!", loser.color)
        
        self.current_turn_state = "END"

    def draw_quiz_card(self, player, quiz_house):
        question = random.choice(QUIZ_QUESTIONS[quiz_house])
        self.log_panel.add_message(f"{player.house_name} must answer a {quiz_house} quiz!", player.color)
        
        if not player.is_ai:
            self.quiz_popup.activate_quiz(question)
            self.active_popup = self.quiz_popup
        else:
            self.ai_state_cache = {"question": question}

    def next_turn(self):
        self.log_panel.add_message("Advancing to next turn...", COLOR_WHITE)
        if self.game_end_triggered:
            self.final_turns_remaining -= 1
            if self.final_turns_remaining < 0:
                self.end_game()
                return

        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        self.start_player_turn()

    def trigger_end_game(self, player):
        self.game_end_triggered = True
        self.final_turns_remaining = 3 
        self.log_panel.add_message(f"--- GAME END TRIGGERED by {player.house_name} ---", COLOR_RED)
        self.log_panel.add_message("3 final turns remaining!", COLOR_RED)
        
        if not player.is_ai:
            self.generic_popup.activate("FINAL ROUNDS!", f"You passed Start 3 times! The other players get one final turn.")
            self.active_popup = self.generic_popup

    def end_game(self):
        self.log_panel.add_message("--- GAME OVER ---", COLOR_GOLD)
        self.current_turn_state = "GAME_OVER"
        
        final_scores = []
        for p in self.players:
            stat_total = sum(s for s in p.stats.values() if s > 0)
            total_score = p.vp + stat_total
            final_scores.append({
                "player": p,
                "total": total_score,
                "vp": p.vp,
                "stats": stat_total
            })
        
        final_scores.sort(key=lambda x: (x["total"], len(x["player"].owned_subjects), x["stats"] ), reverse=True)
        
        self.game_over_popup.activate(final_scores)
        self.active_popup = self.game_over_popup
        
    def get_default_board_order(self, index):
        """Return a number representing the default selection priority of a space."""
        # 1. Bottom row: left to right (indices 1-6) -> order 0-5
        if 1 <= index <= 6:
            return index - 1
        # 2. Right row: bottom to top (indices 14-7) -> order 6-13
        elif 7 <= index <= 14:
            return 6 + (14 - index)
        # 3. Top row: right to left (indices 21-15) -> order 14-20
        elif 15 <= index <= 21:
            return 14 + (21 - index)
        # 4. Left row: top to bottom (indices 22-28) -> order 21-27
        elif 22 <= index <= 28:
            return 21 + (index - 22)
        return 100 # Should not happen for subjects

    # --- AI Turn Logic ---
    def run_ai_turn_start(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        self.current_turn_state = "ROLL"

    def run_ai_turn_roll(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        self.roll_dice(player)

    def run_ai_pass_start(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        stats_to_gain = {}
        for _ in range(4):
            stat = random.choice(list(player.stats.keys()))
            stats_to_gain[stat] = stats_to_gain.get(stat, 0) + 1
        log_msg = player.add_stats(stats_to_gain)
        self.log_panel.add_message(f"AI {log_msg} from passing Start.", player.color)
        self.current_turn_state = "ROLLED"

    def run_ai_start_here(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        stats_to_gain = {}
        for _ in range(4):
            stat = random.choice(list(player.stats.keys()))
            stats_to_gain[stat] = stats_to_gain.get(stat, 0) + 1
        log_msg = player.add_stats(stats_to_gain)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.current_turn_state = "END"

    def run_ai_pay_rent(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        space = BOARD_SPACES[player.position]
        is_doubled = player.position in self.rent_owner.doubled_subjects
        rent_amount = player.get_rent(space, is_doubled)

        payment = {}
        temp_stats = player.stats.copy()
        paid_amount = 0
        
        while paid_amount < rent_amount:
            best_stat = None
            max_val = -1
            for stat, val in temp_stats.items():
                if val > max_val:
                    max_val = val
                    best_stat = stat
            
            if best_stat is None or max_val == 0: break

            payment[best_stat] = payment.get(best_stat, 0) + 1
            temp_stats[best_stat] -= 1
            paid_amount += 1

        success, log_msg = player.remove_stats(payment, force=True)
        self.rent_owner.add_stats(payment)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.log_panel.add_message(f"{self.rent_owner.house_name} gained stats from rent.", self.rent_owner.color)
        self.current_turn_state = "ACTION"

    def run_ai_quiz(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        is_correct = random.random() < 0.5
        
        if is_correct:
            self.log_panel.add_message(f"AI answered the quiz correctly!", player.color)
            stats_to_gain = {}
            for _ in range(2):
                stat = random.choice(list(player.stats.keys()))
                stats_to_gain[stat] = stats_to_gain.get(stat, 0) + 1
            log_msg = player.add_stats(stats_to_gain)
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
        self.resolve_ai_bonus_card(player, self.bonus_card_cache)

    def run_ai_extra_action(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1}
        if "study_session" in player.buffs:
            player.buffs.remove("study_session")
            stats["Ambitious"] = 1
            self.log_panel.add_message("AI used Study Session for its extra action!", player.color)
        log_msg = player.add_stats(stats)
        self.log_panel.add_message(f"AI takes an extra action to {log_msg}.", player.color)
        self.current_turn_state = "END"

    def run_ai_select_space(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        
        if self.selection_mode == "erised_mirror":
            unowned_subjects = []
            for i, space in enumerate(BOARD_SPACES):
                if space['type'] == 'subject' and self.get_subject_owner(i) is None:
                    unowned_subjects.append((i, space))

            unowned_subjects.sort(key=lambda x: (x[1]['vp'], -sum(x[1]['cost'].values())), reverse=True)

            target_space_idx = -1
            for idx, space in unowned_subjects:
                if player.check_stats(space['cost']):
                    target_space_idx = idx
                    break

            if target_space_idx == -1:
                target_space_idx = random.randint(1, 27) if not unowned_subjects else unowned_subjects[0][0]

            self.log_panel.add_message(f"AI chose to move to {BOARD_SPACES[target_space_idx]['name']}.", player.color)
            self.handle_space_selection(player, target_space_idx)

        elif self.selection_mode == "conquer_subject":
            if not player.owned_subjects:
                self.log_panel.add_message(f"AI has no subjects to conquer.", player.color)
                self.current_turn_state = "END"
                return

            owned_subject_details = []
            for subj_idx in player.owned_subjects:
                space_data = BOARD_SPACES[subj_idx]
                details = {
                    'index': subj_idx,
                    'vp': space_data['vp'],
                    'cost': sum(space_data['cost'].values()),
                    'is_top_row': 15 <= subj_idx <= 21,  # For Gryffindor
                    'default_order': self.get_default_board_order(subj_idx)
                }
                owned_subject_details.append(details)

            # Sorting based on house personality
            if player.house_name == "Gryffindor":
                owned_subject_details.sort(key=lambda x: (-x['is_top_row'], x['default_order']))
            elif player.house_name == "Hufflepuff":
                owned_subject_details.sort(key=lambda x: (x['cost'], x['default_order']))
            elif player.house_name == "Ravenclaw":
                owned_subject_details.sort(key=lambda x: (-x['vp'], x['default_order']))
            elif player.house_name == "Slytherin":
                owned_subject_details.sort(key=lambda x: (-x['cost'], x['default_order']))
            else:
                owned_subject_details.sort(key=lambda x: x['default_order'])

            subject_to_double = owned_subject_details[0]['index']

            # Clear any existing doubled subjects across all players
            for p in self.players:
                p.doubled_subjects.clear()

            player.doubled_subjects.append(subject_to_double)
            self.log_panel.add_message(f"AI chose to double the rent on {BOARD_SPACES[subject_to_double]['name']}.", player.color)
            self.current_turn_state = "END"

    def run_ai_action(self, player):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        space = BOARD_SPACES[player.position]

        # --- House-specific passive ability logic ---
        if not player.ability_used:
            if player.house_name == "Gryffindor" and player.pass_start_count >= 2 and player.check_stats_multi(2):
                stats_to_pay = player.get_random_stat(2)
                if stats_to_pay:
                    player.remove_stats(stats_to_pay, force=True)
                    player.add_stats({"Courage": 3})
                    player.ability_used = True
                    self.log_panel.add_message("AI used Bravery Surge!", player.color)
                    self.check_extra_turn(player)
                    return
            elif player.house_name == "Hufflepuff" and len([p for p in self.players if p != player and len(p.owned_subjects) > 0]) >= 2:
                 player.ability_used = True
                 player.buffs.append("hufflepuff_rent_block")
                 self.log_panel.add_message("AI activated Unwavering Loyalty.", player.color)

        # --- Main Action Logic: Master Subject vs. Collect Stats ---
        if space["type"] == "subject" and self.get_subject_owner(player.position) is None:
            cost = space['cost'].copy()
            should_buy = False

            # --- House-specific buying logic ---
            if player.house_name == "Slytherin":
                # High-VP subjects are a priority.
                if space['vp'] >= 4:
                    should_buy = True
                # Otherwise, still a decent chance.
                elif random.random() < 0.7:
                    should_buy = True

            elif player.house_name == "Ravenclaw":
                # Will only consider buying if it can afford it.
                if player.check_stats(cost):
                    # If affordable, has a good chance of buying.
                    if random.random() < 0.8:
                        should_buy = True
            
            elif player.house_name == "Hufflepuff":
                # Less aggressive, lower chance to buy.
                if random.random() < 0.4:
                    should_buy = True

            else: # Gryffindor (default behavior)
                if random.random() < 0.6:
                    should_buy = True
            
            # --- Execute Buy Action ---
            if should_buy:
                # Check for discounts (Ravenclaw ability or Library Pass)
                use_ravenclaw = player.house_name == "Ravenclaw" and not player.ability_used and "W" in cost
                if use_ravenclaw:
                    cost["W"] = max(0, cost["W"] - 1)

                if player.check_stats(cost):
                    if use_ravenclaw: player.ability_used = True
                    use_slytherin = player.house_name == "Slytherin" and not player.ability_used
                    if use_slytherin: player.ability_used = True
                    
                    log_msg = player.master_subject(player.position, space, self.log_panel, use_ravenclaw, use_slytherin, cost)
                    self.log_panel.add_message(f"AI {log_msg}", player.color)
                    self.check_extra_turn(player)
                    return

        # --- Default Action: Collect Stats ---
        stats = {"Courage": 1, "Loyalty": 1, "Wisdom": 1}
        if "study_session" in player.buffs:
            player.buffs.remove("study_session")
            stats["Ambitious"] = 1
            self.log_panel.add_message("AI used Study Session!", player.color)
        log_msg = player.add_stats(stats)
        self.log_panel.add_message(f"AI {log_msg}.", player.color)
        self.check_extra_turn(player)
    
    def resolve_ai_bonus_card(self, player, card):
        self.ai_action_timer = pygame.time.get_ticks() + self.ai_delay
        card_type = card['type']

        if card_type == 'choice_skip_or_pay':
            if sum(player.stats.values()) > 5:
                stats_to_pay = player.get_random_stat(2)
                if stats_to_pay:
                    player.remove_stats(stats_to_pay, force=True)
                    self.log_panel.add_message(f"AI chose to pay stats.", player.color)
            else:
                player.skip_next_turn = True
                self.log_panel.add_message("AI chose to skip its next turn.", player.color)
            self.current_turn_state = "END"

        elif card_type in ['swap_stats', 'house_duel']:
            opponents = [p for p in self.players if p != player]
            if opponents:
                target = random.choice(opponents)
                self.log_panel.add_message(f"AI targets {target.house_name}.", player.color)
                if card_type == 'house_duel':
                    self.resolve_house_duel(player, target)
                    return
                elif card_type == 'swap_stats':
                    my_stats = player.get_random_stat(2)
                    target_stats = target.get_random_stat(2)
                    if my_stats: player.remove_stats(my_stats, force=True); target.add_stats(my_stats)
                    if target_stats: target.remove_stats(target_stats, force=True); player.add_stats(target_stats)
                    self.log_panel.add_message(f"AI swapped stats with {target.house_name}.", player.color)
            self.current_turn_state = "END"
        else:
            self.resolve_bonus_card(player, card)


if __name__ == "__main__":
    game = Game()
    game.run()