import pygame
import random
from settings import *

# --- BUG 3 FIX: Add key translation ---
KEY_TRANSLATION = {
    "C": "Courage",
    "L": "Loyalty",
    "W": "Wisdom",
    "A": "Ambitious"
}

class Player:
    """Class to represent a player (human or AI)."""
    def __init__(self, player_id, house_name, is_ai=False):
        self.player_id = player_id
        self.house_name = house_name
        self.is_ai = is_ai
        
        house_data = HOUSES[house_name]
        self.color = house_data["color"]
        self.ability_name = house_data["ability_name"]
        self.ability_used = False
        
        self.stats = {
            "Courage": 0,
            "Loyalty": 0,
            "Wisdom": 0,
            "Ambitious": 0
        }
        
        self.vp = 0
        self.position = 0
        self.owned_subjects = []
        self.doubled_subjects = [] # For Conquer Subject
        self.skip_next_turn = False
        self.buffs = []
        self.pass_start_count = 0
        self.turn_order = 0 # Will be set by Game

    def _translate_cost(self, cost_dict):
        """Helper to translate short keys (C, W) to full names (Courage, Wisdom)."""
        translated = {}
        for key, value in cost_dict.items():
            if key in KEY_TRANSLATION:
                translated[KEY_TRANSLATION[key]] = value
            else:
                translated[key] = value # Keep full names if they exist
        return translated

    def check_stats(self, cost_dict):
        """Check if player has enough stats to pay a cost (short keys)."""
        cost = self._translate_cost(cost_dict)
        for stat, value in cost.items():
            if self.stats.get(stat, 0) < value:
                return False
        return True
        
    def check_stats_multi(self, amount):
        """Check if player has at least 'amount' of any stats combined."""
        return sum(self.stats.values()) >= amount

    def remove_stats(self, stats_to_remove):
        """Remove stats from player (full names). Returns success and log message."""
        stats_to_remove = self._translate_cost(stats_to_remove)
        if not self.check_stats(stats_to_remove):
            return False, "failed to pay (not enough stats)"
        
        log_msg = "paid "
        items = []
        for stat, value in stats_to_remove.items():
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
        
    def get_random_stat(self, amount):
        """Removes and returns a dict of 'amount' random stats."""
        # Find stats we actually have
        available_stats = [stat for stat, count in self.stats.items() if count > 0]
        if not available_stats:
            return None

        stats_to_remove = {}
        for _ in range(amount):
            if not available_stats: break # Stop if we run out
            stat_name = random.choice(available_stats)
            stats_to_remove[stat_name] = stats_to_remove.get(stat_name, 0) + 1
            # We don't remove it from our internal pool yet, just from the 'available' list
            # to avoid picking it again if we only have 1
            if self.stats[stat_name] < stats_to_remove.get(stat_name, 0) + 1:
                available_stats.remove(stat_name)
        
        return stats_to_remove


    def move(self, steps, is_teleport=False):
        """Move the player counter-clockwise and check for passing Start."""
        new_position = self.position - steps
        passed_start = False
        
        if new_position < 0:
            if not is_teleport: # GDD: "Not granted by teleports"
                passed_start = True
            
        self.position = new_position % len(BOARD_SPACES)
        return passed_start

    def move_to(self, position):
        """Teleport player to a specific space. Does not grant pass bonus."""
        self.position = position
        # Teleporting does not grant pass bonus
        
    def get_rent(self, space_data, is_doubled=False):
        """Calculate rent based on GDD formula."""
        cost = self._translate_cost(space_data['cost'])
        total_required = sum(cost.values())
        rent = total_required // 2 # Floor division
        if is_doubled:
            rent *= 2
        return max(1, rent) # Rent is at least 1

    def master_subject(self, space_index, space_data, log_panel, use_ravenclaw, use_slytherin):
        """Master a subject, pay cost, and gain VP."""
        cost_dict = space_data['cost'].copy()
        
        if use_ravenclaw and "W" in cost_dict:
            cost_dict["W"] = max(0, cost_dict["W"] - 1)
            log_panel.add_message(f"{self.house_name} used Wisdom Insight!", self.color)
            
        success, log_msg = self.remove_stats(cost_dict)
        
        self.owned_subjects.append(space_index)
        self.vp += space_data['vp']
        log_msg_vp = f"mastered {space_data['name']} and gained {space_data['vp']} VP!"
        
        if use_slytherin:
            self.vp += 1
            log_panel.add_message(f"{self.house_name} used Ambition's Edge for +1 VP!", self.color)
            
        return f"{log_msg} and {log_msg_vp}"

    def get_adjacent_players(self, all_players):
        """Find the players to the left and right in turn order."""
        num_players = len(all_players)
        left_order = (self.turn_order - 1 + num_players) % num_players
        right_order = (self.turn_order + 1) % num_players
        
        p_left = next(p for p in all_players if p.turn_order == left_order)
        p_right = next(p for p in all_players if p.turn_order == right_order)
        
        return p_left, p_right