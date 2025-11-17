import pygame
import random
from settings import *
from settings import KEY_TRANSLATION

class Player:
    """Class to represent a player (human or AI)."""
    def __init__(self, player_id, house_name, is_ai=False):
        self.player_id = player_id
        self.house_name = house_name
        self.is_ai = is_ai
        
        house_data = HOUSES[house_name]
        self.color = house_data["color"]
        self.ability_name = house_data["ability_name"]
        
        self.reset()

    def reset(self):
        """Resets all player stats and state for a new game."""
        self.stats = {
            "Courage": 0,
            "Loyalty": 0,
            "Wisdom": 0,
            "Ambitious": 0
        }
        self.vp = 0
        self.position = 0
        self.owned_subjects = []
        self.doubled_subjects = []
        self.skip_next_turn = False
        self.buffs = []
        self.pass_start_count = 0
        self.turn_order = 0
        self.ability_used = False
        self.passed_start_this_move = False
        self.action_taken_this_turn = False


    def _translate_cost(self, cost_dict):
        """Helper to translate short keys (C, W) to full names (Courage, Wisdom)."""
        translated = {}
        for key, value in cost_dict.items():
            full_name = KEY_TRANSLATION.get(key, key)
            translated[full_name] = translated.get(full_name, 0) + value
        return translated

    def check_stats(self, cost_dict):
        """Check if player has enough stats to pay a cost (short keys)."""
        cost = self._translate_cost(cost_dict)
        for stat, value in cost.items():
            if self.stats.get(stat, 0) < value:
                return False
        return True
        
    def check_stats_multi(self, amount):
        """Check if player has at least 'amount' of any single stat."""
        if self.house_name == "Gryffindor":
            return any(s > amount for s in self.stats.values())
        return sum(self.stats.values()) >= amount

    def remove_stats(self, stats_to_remove, force=False):
        """Remove stats from player (full names). Returns success and log message."""
        stats_to_remove = self._translate_cost(stats_to_remove)
        
        if not force and not self.check_stats(stats_to_remove):
            return False, "failed to pay (not enough stats)"
        
        log_msg = "paid "
        items = []
        for stat, value in stats_to_remove.items():
            if stat in self.stats:
                self.stats[stat] -= value
                items.append(f"{value} {stat}")

        log_msg += ", ".join(items)
        return True, log_msg

    def add_stats(self, stats_to_add):
        """Add stats to player (full names). Returns log message."""
        stats_to_add = self._translate_cost(stats_to_add)
        log_msg = "gained "
        items = []
        for stat, value in stats_to_add.items():
            if stat in self.stats:
                self.stats[stat] += value
                items.append(f"{value} {stat}")
        log_msg += ", ".join(items)
        return log_msg
        
    def get_random_stat_to_steal(self):
        """Returns the name of a random stat the player has > 0 of."""
        available_stats = [stat for stat, value in self.stats.items() if value > 0]
        if not available_stats:
            return None
        return random.choice(available_stats)

    def get_random_stat(self, amount):
        """Returns a dictionary of 'amount' random stats to be removed, prioritizing stats > 0."""
        stats_to_remove = {}
        
        # Create a list of stats the player actually has
        available_stats = []
        for stat, value in self.stats.items():
            available_stats.extend([stat] * value)

        if not available_stats:
            return {}

        for _ in range(amount):
            if not available_stats:
                break
            
            chosen_stat = random.choice(available_stats)
            stats_to_remove[chosen_stat] = stats_to_remove.get(chosen_stat, 0) + 1
            available_stats.remove(chosen_stat)
            
        return stats_to_remove

    def get_move_path(self, steps):
        """Generate a list of space indices for the player to move through (counter-clockwise)."""
        path = []
        current_pos = self.position
        self.passed_start_this_move = False
        
        num_spaces = len(BOARD_SPACES)

        for _ in range(steps):
            # Move counter-clockwise
            current_pos = (current_pos - 1 + num_spaces) % num_spaces
            path.append(current_pos)
            if current_pos == 0:
                self.passed_start_this_move = True
        
        final_position = path[-1] if path else self.position
        # A "pass" only counts if you don't land on the start space.
        if self.passed_start_this_move and final_position == 0:
            self.passed_start_this_move = False
            
        self.position = final_position
        return path

    def move_to(self, position, no_pass_bonus=False):
        """Teleport player to a specific space."""
        self.position = position
        self.passed_start_this_move = False # Teleporting never grants a pass bonus
        if no_pass_bonus:
            # This flag is specifically for cards like "Lost from Marauder's Map"
            # to prevent the landing-on-start bonus.
            self.buffs.append("no_start_bonus")


    def get_rent(self, space_data, is_doubled=False):
        """Calculate rent based on GDD formula."""
        cost = self._translate_cost(space_data['cost'])
        total_required = sum(cost.values())
        rent = total_required // 2
        if is_doubled:
            rent *= 2
        return max(1, rent)

    def master_subject(self, space_index, space_data, log_panel, use_ravenclaw, use_slytherin, final_cost):
        """Master a subject, pay cost, and gain VP."""
        success, log_msg_cost = self.remove_stats(final_cost)
        
        if use_ravenclaw:
            log_panel.add_message(f"{self.house_name} used Wisdom Insight!", self.color)
            
        self.owned_subjects.append(space_index)
        self.vp += space_data['vp']
        log_msg_vp = f"mastered {space_data['name']} and gained {space_data['vp']} VP!"
        
        if use_slytherin:
            self.vp += 1
            log_panel.add_message(f"{self.house_name} used Ambition's Edge for +1 VP!", self.color)
            
        return f"{log_msg_cost} and {log_msg_vp}"

    def get_adjacent_players(self, all_players):
        """Find the players to the left and right in turn order."""
        num_players = len(all_players)
        left_order = (self.turn_order - 1 + num_players) % num_players
        right_order = (self.turn_order + 1) % num_players
        
        p_left = next(p for p in all_players if p.turn_order == left_order)
        p_right = next(p for p in all_players if p.turn_order == right_order)
        
        return p_left, p_right