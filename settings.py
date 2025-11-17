# v2.6

# settings.py
# This file stores all the game data, constants, and settings.
# THIS VERSION USES THE USER'S FINAL 28-SPACE BOARD

import pygame
import sys
import os

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# --- Core Game Settings ---
SCREEN_WIDTH = 1366
SCREEN_HEIGHT = 768
FPS = 60
GAME_TITLE = "Hogwarts Galleons"

# --- Colors ---
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_RED = (200, 0, 0)
COLOR_GREEN = (0, 160, 0)
COLOR_BLUE = (0, 100, 200)
COLOR_GOLD = (218, 165, 32)
COLOR_DARK_GREY = (50, 50, 50)
COLOR_LIGHT_GREY = (180, 180, 180)
COLOR_PURPLE = (100, 0, 180)
COLOR_YELLOW = (230, 230, 0) # Added for Hufflepuff/Muggle Studies
COLOR_HIGHLIGHT = (100, 255, 100, 100) # Semi-transparent green for highlighting

STAT_COLORS = {
    "Courage": COLOR_RED,
    "Loyalty": COLOR_YELLOW,
    "Wisdom": COLOR_BLUE,
    "Ambitious": COLOR_GREEN
}

CONFETTI_COLORS = [
    COLOR_RED,
    COLOR_YELLOW,
    COLOR_BLUE,
    COLOR_GREEN,
    COLOR_GOLD,
    COLOR_PURPLE
]


KEY_TRANSLATION = {
    "C": "Courage",
    "L": "Loyalty",
    "W": "Wisdom",
    "A": "Ambitious"
}
# --- Fonts ---
try:
    pygame.font.init()
    FONT_TITLE = pygame.font.Font(resource_path("assets/font.ttf"), 52)
    FONT_MEDIUM = pygame.font.Font(resource_path("assets/font.ttf"), 20)
    FONT_SMALL = pygame.font.Font(resource_path("assets/font.ttf"), 18)
    FONT_TINY = pygame.font.Font(resource_path("assets/font.ttf"), 16)
    FONT_LOG = pygame.font.Font(resource_path("assets/font.ttf"), 14)
except IOError:
    print("Font file 'assets/font.ttf' not found. Using default font.")
    FONT_TITLE = pygame.font.Font(None, 80)
    FONT_MEDIUM = pygame.font.Font(None, 40)
    FONT_SMALL = pygame.font.Font(None, 30)
    FONT_TINY = pygame.font.Font(None, 20)
    FONT_LOG = pygame.font.Font(None, 18)

# --- Player and House Data ---
HOUSES = {
    "Gryffindor": {
        "start_stat": {"Courage": 1},
        "color": STAT_COLORS["Courage"],
        "ability_name": "Bravery Surge",
        "ability_desc": "Pay any 2 stats to gain +3 Courage. (Once per game)",
        "image": "assets/gryffindor.png"
    },
    "Hufflepuff": {
        "start_stat": {"Loyalty": 1},
        "color": STAT_COLORS["Loyalty"],
        "ability_name": "Unwavering Loyalty",
        "ability_desc": "Ignore paying rent once. (Once per game)",
        "image": "assets/hufflepuff.png"
    },
    "Ravenclaw": {
        "start_stat": {"Wisdom": 1},
        "color": STAT_COLORS["Wisdom"],
        "ability_name": "Wisdom Insight",
        "ability_desc": "Reduce the Wisdom cost by 1 when buying a Subject. (Once per game)",
        "image": "assets/ravenclaw.png"
    },
    "Slytherin": {
        "start_stat": {"Ambitious": 1},
        "color": STAT_COLORS["Ambitious"],
        "ability_name": "Ambition's Edge",
        "ability_desc": "Gain +1 additional VP when mastering a Subject. (Once per game)",
        "image": "assets/slytherin.png"
    }
}

# --- Game Board Data ---
# USER'S FINAL 28-SPACE BOARD
BOARD_SPACES = [
    # 0: Corner (Bottom-Left)
    {"name": "Start Here!", "type": "corner", "image": "assets/corners/start.png"},

    # 1–6: Bottom Row (L → R) - 6 spaces
    {"name": "Astronomy Tower", "type": "subject", "cost": {"A": 4}, "vp": 9, "color": COLOR_GREEN, "image": "assets/subjects/astronomy_tower.png"},
    {"name": "Bonus", "type": "bonus_cell", "color": COLOR_GOLD, "image": "assets/cells/bonus.png", "description": "Draw a card, effect immediately"},
    {"name": "DADA Advanced", "type": "subject", "cost": {"C": 4, "W": 1}, "vp": 10, "color": COLOR_RED, "image": "assets/subjects/dada_advanced.png"},
    {"name": "Muggle Studies", "type": "subject", "cost": {"L": 3, "W": 1}, "vp": 5, "color": COLOR_YELLOW, "image": "assets/subjects/muggle_studies.png"},
    {"name": "Quiz", "type": "quiz_cell", "quiz_house": "Slytherin", "color": COLOR_GOLD, "image": "assets/cells/quiz_green.png", "description": "If correct +2 stats, otherwise -2 stats"},
    {"name": "Library", "type": "subject", "cost": {"W": 2, "L": 2}, "vp": 6, "color": COLOR_BLUE, "image": "assets/subjects/library.png"},

    # 7: Corner (Bottom-Right)
    {"name": "Erised Mirror", "type": "corner", "image": "assets/corners/erised_mirror.png"},

    # 8–13: Right Row (Bottom → Top) - 6 spaces
    {"name": "Chamber of Secrets", "type": "subject", "cost": {"A": 5}, "vp": 10, "color": COLOR_GREEN, "image": "assets/subjects/chamber_of_secrets.png"},
    {"name": "Quiz", "type": "quiz_cell", "quiz_house": "Ravenclaw", "color": COLOR_GOLD, "image": "assets/cells/quiz_blue.png", "description": "If correct +2 stats, otherwise -2 stats"},
    {"name": "Great Hall", "type": "subject", "cost": {"L": 4}, "vp": 9, "color": COLOR_YELLOW, "image": "assets/subjects/great_hall.png"},
    {"name": "Bonus", "type": "bonus_cell", "color": COLOR_GOLD, "image": "assets/cells/bonus.png", "description": "Draw a card, effect immediately"},
    {"name": "Quidditch Match", "type": "subject", "cost": {"C": 3, "L": 2}, "vp": 7, "color": COLOR_RED , "image": "assets/subjects/quidditch_match.png"},
    {"name": "Transfiguration", "type": "subject", "cost": {"W": 3, "C": 1}, "vp": 6, "color": COLOR_BLUE, "image": "assets/subjects/transfiguration.png"},

    # 14: Corner (Top-Right)
    {"name": "Conquer Subject", "type": "corner", "image": "assets/corners/conquer_subject.png"},

    # 15–20: Top Row (R → L) - 6 spaces
    {"name": "Quiz", "type": "quiz_cell", "quiz_house": "Hufflepuff", "color": COLOR_GOLD, "image": "assets/cells/quiz_yellow.png", "description": "If correct +2 stats, otherwise -2 stats"},
    {"name": "Enchantment Workshop", "type": "subject", "cost": {"A": 3, "W": 1, "L": 2}, "vp": 8, "color": COLOR_GREEN, "image": "assets/subjects/enchantment_workshop.png"},
    {"name": "Forbidden Forest", "type": "subject", "cost": {"C": 2, "A": 1, "L": 3}, "vp": 8, "color": COLOR_RED, "image": "assets/subjects/forbidden_forest.png"},
    {"name": "Bonus", "type": "bonus_cell", "color": COLOR_GOLD, "image": "assets/cells/bonus.png", "description": "Draw a card, effect immediately"},
    {"name": "Care of Magical Creatures", "type": "subject", "cost": {"L": 3, "C": 1}, "vp": 5, "color": COLOR_YELLOW, "image": "assets/subjects/care_of_magical_creatures.png"},
    {"name": "History of Magic", "type": "subject", "cost": {"W": 2, "L": 1}, "vp": 4, "color": COLOR_BLUE, "image": "assets/subjects/history_of_magic.png"},

    # 21: Corner (Top-Left)
    {"name": "Haunted!", "type": "corner", "image": "assets/corners/haunted.png"},

    # 22–27: Left Row (Top → Bottom) - 6 spaces
    {"name": "Flying Class", "type": "subject", "cost": {"C": 2, "A": 1}, "vp": 5, "color": COLOR_RED, "image": "assets/subjects/flying_class.png"},
    {"name": "Quiz", "type": "quiz_cell", "quiz_house": "Gryffindor", "color": COLOR_GOLD, "image": "assets/cells/quiz_red.png", "description": "If correct +2 stats, otherwise -2 stats"},
    {"name": "Arithmancy", "type": "subject", "cost": {"A": 3, "W": 1}, "vp": 6, "color": COLOR_GREEN, "image": "assets/subjects/arithmancy.png"},
    {"name": "Herbology", "type": "subject", "cost": {"L": 3, "W": 1}, "vp": 5, "color": COLOR_YELLOW, "image": "assets/subjects/herbology.png"},
    {"name": "Bonus", "type": "bonus_cell", "color": COLOR_GOLD, "image": "assets/cells/bonus.png", "description": "Draw a card, effect immediately"},
    {"name": "Potions Class", "type": "subject", "cost": {"W": 3, "A": 2}, "vp": 7, "color": COLOR_BLUE, "image": "assets/subjects/potions_class.png"},
]

# --- Bonus Card Data ---
# Added 'type' and 'target' fields for game logic
BONUS_CARDS = [
    {"title": "Detention with Snape", "effect": "Lose -1 W and -1 C.", "type": "stat_change", "value": {"Wisdom": -1, "Courage": -1}},
    {"title": "Golden Snitch Bonus", "effect": "Gain +2 A and +2 L.", "type": "stat_change", "value": {"Ambitious": 2, "Loyalty": 2}},
    {"title": "Skip or Pay", "effect": "Choose skip 1 turn or pay 2 stats (any types).", "type": "choice_skip_or_pay", "value": 2},
    {"title": "Reroll the Dice", "effect": "Roll again immediately and move.", "type": "reroll"},
    {"title": "Potion Stat Swap", "effect": "Swap 2 stats with left or right player (you choose side).", "type": "swap_stats", "value": 2},
    {"title": "Patronus Charm Success", "effect": "Gain +2 W and +1 C.", "type": "stat_change", "value": {"Wisdom": 2, "Courage": 1}},
    {"title": "Lost from the Marauder’s Map", "effect": "Return to Start (no Start bonus).", "type": "move_to", "value": 0, "no_pass_bonus": True},
    {"title": "Locomotor Mortis", "effect": "The next player skips their next turn.", "type": "skip_next_player"},
    {"title": "Broom Boost", "effect": "Move +2 spaces now.", "type": "move_spaces", "value": 2},
    {"title": "Library Pass", "effect": "Your next Subject purchase costs -1 W (min 0).", "type": "add_buff", "value": "library_pass"},
    {"title": "Felix Felicis", "effect": "On your next roll, choose the rolled value or 6.", "type": "add_buff", "value": "felix_felicis"},
    {"title": "Shield Charm", "effect": "Ignore the next Rent you would pay.", "type": "add_buff", "value": "shield_charm"},
    {"title": "Study Session", "effect": "On your next Collect Stats, take +1 extra stat(any stat).", "type": "add_buff", "value": "study_session"},
    {"title": "House Duel", "effect": "You vs. chosen player: both roll; higher steals 1 random stat.", "type": "house_duel"},
    {"title": "Time-Turner", "effect": "On your next turn, after moving, you may take an extra action: Collect Stats (only).", "type": "add_buff", "value": "time_turner"},
]

# --- Quiz Question Data ---
QUIZ_QUESTIONS = {
    "Gryffindor": [
        {"q": "What is the symbol of Gryffindor House?", "o": ["Snake", "Lion", "Badger", "Eagle"], "correct": 1},
        {"q": "What color represents Gryffindor?", "o": ["Green", "Blue", "Red", "Yellow"], "correct": 2},
        {"q": "Who founded Gryffindor House?", "o": ["Godric Gryffindor", "Helga Hufflepuff", "Rowena Ravenclaw", "Salazar Slytherin"], "correct": 0},
        {"q": "What is Gryffindor House known for?", "o": ["Courage", "Kindness", "Intelligence", "Ambition"], "correct": 0},
        {"q": "What guards the entrance to Gryffindor Tower?", "o": ["The Fat Lady", "The Grey Lady", "Nearly Headless Nick", "Peeves"], "correct": 0},
        {"q": "Which common room is behind a portrait?", "o": ["Slytherin", "Gryffindor", "Ravenclaw", "Hufflepuff"], "correct": 1},
        {"q": "Who is the ghost of Gryffindor House?", "o": ["Fat Friar", "Grey Lady", "Bloody Baron", "Nearly Headless Nick"], "correct": 3},
        {"q": "What is a password for Gryffindor Tower?", "o": ["Alohomora", "Caput Draconis", "Expelliarmus", "Lumos"], "correct": 1},
        {"q": "Which Weasley is not in Gryffindor?", "o": ["Fred", "Percy", "Bill", "None – all are Gryffindor"], "correct": 3},
        {"q": "Who was Head of Gryffindor in Harry’s time?", "o": ["Dumbledore", "McGonagall", "Snape", "Flitwick"], "correct": 1},
        {"q": "What item chooses students’ Houses?", "o": ["Magic Wand", "Sorting Hat", "Marauder’s Map", "Crystal Ball"], "correct": 1},
        {"q": "What color is the Gryffindor scarf?", "o": ["Red and Gold", "Green and Silver", "Blue and Bronze", "Yellow and Black"], "correct": 0},
        {"q": "Who was Seeker for Gryffindor?", "o": ["Harry Potter", "Cedric Diggory", "Draco Malfoy", "Oliver Wood"], "correct": 0},
        {"q": "Who was Harry’s best friend from Gryffindor?", "o": ["Luna Lovegood", "Ron Weasley", "Cho Chang", "Draco Malfoy"], "correct": 1},
        {"q": "What is the symbol on the Gryffindor flag?", "o": ["Snake", "Lion", "Badger", "Owl"], "correct": 1},
        {"q": "Which value best describes a Gryffindor?", "o": ["Bravery", "Greed", "Logic", "Patience"], "correct": 0},
        {"q": "Who was Quidditch Captain before Harry?", "o": ["Fred", "George", "Oliver Wood", "Percy"], "correct": 2},
        {"q": "What do Gryffindors do in challenges?", "o": ["Run away", "Hide", "Face it bravely", "Ignore it"], "correct": 2},
        {"q": "Who was the first Gryffindor Harry met?", "o": ["Hermione", "Ron", "Neville", "Seamus"], "correct": 1},
        {"q": "What does the Sorting Hat say of Gryffindor?", "o": ["“They value brains”", "“They value courage”", "“They value loyalty”", "“They value ambition”"], "correct": 1}
    ],
    "Hufflepuff": [
        {"q": "What is the Hufflepuff animal symbol?", "o": ["Badger", "Owl", "Cat", "Toad"], "correct": 0},
        {"q": "What colors represent Hufflepuff?", "o": ["Red and Gold", "Green and Silver", "Blue and Bronze", "Yellow and Black"], "correct": 3},
        {"q": "Who founded Hufflepuff House?", "o": ["Godric Gryffindor", "Helga Hufflepuff", "Salazar Slytherin", "Rowena Ravenclaw"], "correct": 1},
        {"q": "What is Hufflepuff known for?", "o": ["Loyalty", "Wisdom", "Bravery", "Ambition"], "correct": 0},
        {"q": "Who is the ghost of Hufflepuff?", "o": ["Fat Friar", "Bloody Baron", "Grey Lady", "Nearly Headless Nick"], "correct": 0},
        {"q": "Where is the Hufflepuff common room entrance?", "o": ["Near the kitchens", "Near the Great Hall", "In the Library", "In the Dungeon"], "correct": 0},
        {"q": "Which Hufflepuff was in the Triwizard Tournament?", "o": ["Cedric Diggory", "Harry Potter", "Fleur Delacour", "Viktor Krum"], "correct": 0},
        {"q": "What plant is linked to Hufflepuff?", "o": ["Mandrake", "Devil’s Snare", "Dittany", "Mimbulus Mimbletonia"], "correct": 0},
        {"q": "Who taught Herbology?", "o": ["Professor Sprout", "Professor Snape", "Professor Flitwick", "Professor McGonagall"], "correct": 0},
        {"q": "What values do Hufflepuff students share?", "o": ["Bravery", "Loyalty", "Intelligence", "Ambition"], "correct": 1},
        {"q": "How do you enter the Hufflepuff common room?", "o": ["Tapping pattern", "Password", "Riddle", "Ask nicely"], "correct": 0},
        {"q": "Which ghost is friendly to everyone?", "o": ["Bloody Baron", "Fat Friar", "Moaning Myrtle", "Peeves"], "correct": 1},
        {"q": "Who represents the “fair and kind” House?", "o": ["Hufflepuff", "Slytherin", "Ravenclaw", "Gryffindor"], "correct": 0},
        {"q": "What does Hufflepuff value most?", "o": ["Courage", "Loyalty", "Power", "Wit"], "correct": 1},
        {"q": "What element is associated with Hufflepuff?", "o": ["Air", "Earth", "Fire", "Water"], "correct": 1},
        {"q": "Which Hufflepuff was a Quidditch Captain?", "o": ["Cedric Diggory", "Ernie Macmillan", "Susan Bones", "Zacharias Smith"], "correct": 0},
        {"q": "What is Helga Hufflepuff famous for?", "o": ["Butterbeer", "Hogwarts Kitchen recipes", "Sorting Hat", "Polyjuice Potion"], "correct": 1},
        {"q": "What trait is NOT typical of Hufflepuffs?", "o": ["Hard-working", "Loyal", "Selfish", "Fair"], "correct": 2},
        {"q": "Which house is most accepting of everyone?", "o": ["Gryffindor", "Hufflepuff", "Ravenclaw", "Slytherin"], "correct": 1},
        {"q": "What is said about Hufflepuffs?", "o": ["“They never give up”", "“They are fair and true”", "“They love rules”", "“They seek glory”"], "correct": 1}
    ],
    "Ravenclaw": [
        {"q": "What animal represents Ravenclaw (in the books)?", "o": ["Eagle", "Crow", "Owl", "Raven"], "correct": 0},
        {"q": "What colors belong to Ravenclaw (in the books)?", "o": ["Blue and Bronze", "Green and Silver", "Yellow and Black", "Red and Gold"], "correct": 0},
        {"q": "Who founded Ravenclaw House?", "o": ["Rowena Ravenclaw", "Helga Hufflepuff", "Godric Gryffindor", "Salazar Slytherin"], "correct": 0},
        {"q": "What is Ravenclaw known for?", "o": ["Intelligence", "Loyalty", "Ambition", "Courage"], "correct": 0},
        {"q": "What is the ghost of Ravenclaw House?", "o": ["Grey Lady", "Fat Friar", "Bloody Baron", "Nearly Headless Nick"], "correct": 0},
        {"q": "What must you do to enter Ravenclaw Tower?", "o": ["Password", "Solve a riddle", "Knock three times", "Say “Open”"], "correct": 1},
        {"q": "Who is the daughter of Rowena Ravenclaw?", "o": ["Helena Ravenclaw", "Luna Lovegood", "Cho Chang", "Moaning Myrtle"], "correct": 0},
        {"q": "Which student is famously from Ravenclaw?", "o": ["Luna Lovegood", "Hermione Granger", "Ginny Weasley", "Lavender Brown"], "correct": 0},
        {"q": "What is the element of Ravenclaw?", "o": ["Air", "Fire", "Water", "Earth"], "correct": 0},
        {"q": "What bird appears on the Ravenclaw crest?", "o": ["Eagle", "Crow", "Raven", "Owl"], "correct": 0},
        {"q": "What kind of people does Ravenclaw attract?", "o": ["Brave", "Wise", "Loyal", "Ambitious"], "correct": 1},
        {"q": "Who taught Charms?", "o": ["Professor Flitwick", "Professor Snape", "Professor McGonagall", "Professor Sprout"], "correct": 0},
        {"q": "What quality does the Sorting Hat say about Ravenclaw?", "o": ["Clever mind", "Brave heart", "Kind soul", "Cunning plan"], "correct": 0},
        {"q": "What item did Rowena Ravenclaw create?", "o": ["Diadem", "Sword", "Cup", "Locket"], "correct": 0},
        {"q": "Where is the Ravenclaw common room located?", "o": ["In a tower", "In the basement", "Near the Great Hall", "By the lake"], "correct": 0},
        {"q": "Which trait do Ravenclaws value most?", "o": ["Wisdom", "Courage", "Loyalty", "Power"], "correct": 0},
        {"q": "Which magical object was Rowena’s lost treasure?", "o": ["The Diadem", "The Cup", "The Ring", "The Cloak"], "correct": 0},
        {"q": "What does Ravenclaw’s ghost help with?", "o": ["Knowledge and clues", "Cooking", "Quidditch", "Passwords"], "correct": 0},
        {"q": "What is the motto of Ravenclaw?", "o": ["“Wit beyond measure...”", "“Courage above all”", "“Loyal and true”", "“Ambition leads to power”"], "correct": 0},
        {"q": "What is a common stereotype of Ravenclaws?", "o": ["They love books", "They love sweets", "They skip class", "They dislike rules"], "correct": 0}
    ],
    "Slytherin": [
        {"q": "What is the symbol of Slytherin?", "o": ["Snake", "Lion", "Badger", "Eagle"], "correct": 0},
        {"q": "What colors represent Slytherin?", "o": ["Green and Silver", "Blue and Bronze", "Red and Gold", "Yellow and Black"], "correct": 0},
        {"q": "Who founded Slytherin House?", "o": ["Salazar Slytherin", "Godric Gryffindor", "Helga Hufflepuff", "Rowena Ravenclaw"], "correct": 0},
        {"q": "What is Slytherin known for?", "o": ["Ambition", "Loyalty", "Bravery", "Intelligence"], "correct": 0},
        {"q": "What is the ghost of Slytherin House?", "o": ["Bloody Baron", "Grey Lady", "Fat Friar", "Nearly Headless Nick"], "correct": 0},
        {"q": "Where is the Slytherin common room located?", "o": ["Dungeon under the lake", "In a tower", "Near the library", "By the courtyard"], "correct": 0},
        {"q": "Who is the famous Slytherin rival of Harry?", "o": ["Draco Malfoy", "Cedric Diggory", "Neville Longbottom", "Dean Thomas"], "correct": 0},
        {"q": "What magic can many Slytherins speak?", "o": ["Parseltongue", "Occlumency", "Animagus", "Apparition"], "correct": 0},
        {"q": "What element is associated with Slytherin?", "o": ["Water", "Fire", "Earth", "Air"], "correct": 0},
        {"q": "What kind of students are in Slytherin?", "o": ["Brave", "Ambitious", "Lazy", "Forgetful"], "correct": 1},
        {"q": "What creature represents Slytherin House?", "o": ["Snake", "Owl", "Phoenix", "Frog"], "correct": 0},
        {"q": "What magical object belonged to Salazar Slytherin?", "o": ["Locket", "Sword", "Diadem", "Cup"], "correct": 0},
        {"q": "Which Professor was Head of Slytherin House?", "o": ["Severus Snape", "McGonagall", "Sprout", "Flitwick"], "correct": 0},
        {"q": "Which dark wizard came from Slytherin?", "o": ["Voldemort", "Grindelwald", "Lockhart", "Lupin"], "correct": 0},
        {"q": "Which trait do Slytherins admire?", "o": ["Ambition", "Laziness", "Honesty", "Fear"], "correct": 0},
        {"q": "What entrance leads to the Slytherin common room?", "o": ["Hidden wall in dungeon", "Portrait", "Statue", "Spiral staircase"], "correct": 0},
        {"q": "What is a password for Slytherin common room?", "o": ["Pureblood", "Open Sesame", "Serpent", "Pride"], "correct": 0},
        {"q": "Who became a good Slytherin?", "o": ["Severus Snape", "Bellatrix", "Lucius", "Crabbe"], "correct": 0},
        {"q": "What magical creature do Slytherins respect?", "o": ["Basilisk", "Unicorn", "Hippogriff", "Goblin"], "correct": 0},
        {"q": "What is the reputation of Slytherins?", "o": ["Ambitious and clever", "Lazy and kind", "Shy and quiet", "Always cheerful"], "correct": 0}
    ]
}
