# ============================================================
# DEMON SWORD DATABASE
# ============================================================
# A Python desktop application inspired by stylish action games
# Characters:
#   Vergil
#   Dante
#   Nero
#
# Built with:
#   Python
#   Tkinter
#
# This is NOT a game.
# It is a character database + showcase + combo simulator
# + style rank calculator + comparison dashboard.
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
import random
import time


# ============================================================
# COLORS
# ============================================================

BG = "#08090D"
PANEL = "#11131A"
PANEL2 = "#191C25"

WHITE = "#F2F2F2"
GRAY = "#9699A3"

RED = "#C92735"
DARK_RED = "#64151D"

BLUE = "#3D7BFF"
CYAN = "#39D5FF"

PURPLE = "#9A54FF"

GOLD = "#E6B84A"

GREEN = "#48D597"


# ============================================================
# CHARACTER DATABASE
# ============================================================

CHARACTERS = {

    "Vergil": {

        "name": "VERGIL",

        "color": BLUE,

        "description":
            "A precise and extremely fast swordsman. "
            "Vergil focuses on speed, concentration and "
            "powerful sword techniques.",

        "weapon":
            "Yamato",

        "secondary":
            "Summoned Swords",

        "style":
            "Precision / Speed",

        "power": 98,

        "speed": 100,

        "defense": 82,

        "range": 86,

        "difficulty": 95,

        "hp": 1000,

        "abilities": [
            "Judgement Cut",
            "Rapid Slash",
            "Summoned Swords",
            "Teleport",
            "Dark Slayer"
        ],

        "combos": [
            "Rapid Slash → Slash",
            "Teleport → Air Attack",
            "Yamato Combo",
            "Judgement Cut Chain"
        ]
    },


    "Dante": {

        "name": "DANTE",

        "color": RED,

        "description":
            "A highly versatile demon hunter who can "
            "combine melee weapons, firearms and several "
            "different combat styles.",

        "weapon":
            "Rebellion / Devil Sword Dante",

        "secondary":
            "Ebony & Ivory",

        "style":
            "Versatility",

        "power": 96,

        "speed": 92,

        "defense": 94,

        "range": 98,

        "difficulty": 100,

        "hp": 1200,

        "abilities": [
            "Royal Guard",
            "Trickster",
            "Gunslinger",
            "Swordmaster",
            "Devil Trigger"
        ],

        "combos": [
            "Sword → Gun → Sword",
            "Trickster → Air Combo",
            "Royal Guard Counter",
            "Style Switch Combo"
        ]
    },


    "Nero": {

        "name": "NERO",

        "color": CYAN,

        "description":
            "A powerful fighter who combines his sword "
            "with a mechanical arm and explosive attacks.",

        "weapon":
            "Red Queen",

        "secondary":
            "Blue Rose / Devil Breaker",

        "style":
            "Power / Impact",

        "power": 94,

        "speed": 84,

        "defense": 88,

        "range": 82,

        "difficulty": 78,

        "hp": 1150,

        "abilities": [
            "Exceed",
            "Buster",
            "Devil Bringer",
            "Blue Rose",
            "Devil Trigger"
        ],

        "combos": [
            "Exceed → Red Queen",
            "Buster → Air Attack",
            "Blue Rose → Sword",
            "Devil Breaker Combo"
        ]
    }
}


# ============================================================
# APPLICATION
# ============================================================

class DemonSwordApp:

    def __init__(self, root):

        self.root = root

        self.root.title("DEMON SWORD DATABASE")

        self.root.geometry("1200x760")

        self.root.minsize(1000, 650)

        self.root.configure(bg=BG)


        # Current character

        self.selected_character = "Vergil"


        # Combo variables

        self.combo_count = 0

        self.combo_score = 0

        self.combo_start_time = None

        self.combo_history = []


        # Style score

        self.style_score = 0


        # Build interface

        self.create_header()

        self.create_sidebar()

        self.create_main_area()

        self.show_dashboard()


    # ========================================================
    # HEADER
    # ========================================================

    def create_header(self):

        header = tk.Frame(
            self.root,
            bg="#0D0F15",
            height=75
        )

        header.pack(
            side="top",
            fill="x"
        )

        header.pack_propagate(False)


        title = tk.Label(
            header,
            text="DEMON SWORD",
            bg="#0D0F15",
            fg=WHITE,
            font=("Arial", 27, "bold")
        )

        title.pack(
            side="left",
            padx=25
        )


        subtitle = tk.Label(
            header,
            text="CHARACTER DATABASE",
            bg="#0D0F15",
            fg=GRAY,
            font=("Arial", 11)
        )

        subtitle.pack(
            side="left",
            padx=10
        )


        self.status_label = tk.Label(
            header,
            text="SYSTEM ONLINE",
            bg="#0D0F15",
            fg=GREEN,
            font=("Arial", 10, "bold")
        )

        self.status_label.pack(
            side="right",
            padx=25
        )


    # ========================================================
    # SIDEBAR
    # ========================================================

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg=PANEL,
            width=220
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)


        # Navigation title

        nav_title = tk.Label(
            self.sidebar,
            text="NAVIGATION",
            bg=PANEL,
            fg=GRAY,
            font=("Arial", 10, "bold")
        )

        nav_title.pack(
            pady=(25, 15)
        )


        self.add_nav_button(
            "DASHBOARD",
            self.show_dashboard
        )

        self.add_nav_button(
            "CHARACTERS",
            self.show_characters
        )

        self.add_nav_button(
            "SHOWCASE",
            self.show_showcase
        )

        self.add_nav_button(
            "COMPARE",
            self.show_compare
        )

        self.add_nav_button(
            "COMBO LAB",
            self.show_combo_lab
        )

        self.add_nav_button(
            "STYLE RANK",
            self.show_style_rank
        )

        self.add_nav_button(
            "HISTORY",
            self.show_history
        )

        self.add_nav_button(
            "ABOUT",
            self.show_about
        )


    def add_nav_button(
        self,
        text,
        command
    ):

        button = tk.Button(
            self.sidebar,
            text=text,
            command=command,
            bg=PANEL,
            fg=WHITE,
            activebackground=PANEL2,
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            anchor="w",
            padx=25,
            font=("Arial", 11, "bold"),
            cursor="hand2"
        )

        button.pack(
            fill="x",
            pady=2,
            ipady=12
        )


    # ========================================================
    # MAIN AREA
    # ========================================================

    def create_main_area(self):

        self.main = tk.Frame(
            self.root,
            bg=BG
        )

        self.main.pack(
            side="right",
            fill="both",
            expand=True
        )


    def clear_main(self):

        for widget in self.main.winfo_children():

            widget.destroy()


    # ========================================================
    # PAGE TITLE
    # ========================================================

    def page_title(
        self,
        title,
        subtitle=""
    ):

        frame = tk.Frame(
            self.main,
            bg=BG
        )

        frame.pack(
            fill="x",
            padx=35,
            pady=(30, 20)
        )


        tk.Label(
            frame,
            text=title,
            bg=BG,
            fg=WHITE,
            font=("Arial", 26, "bold")
        ).pack(
            anchor="w"
        )


        if subtitle:

            tk.Label(
                frame,
                text=subtitle,
                bg=BG,
                fg=GRAY,
                font=("Arial", 11)
            ).pack(
                anchor="w",
                pady=(5, 0)
            )


    # ========================================================
    # DASHBOARD
    # ========================================================

    def show_dashboard(self):

        self.clear_main()

        self.page_title(
            "DASHBOARD",
            "Combat intelligence and character database"
        )


        # Main character card

        card = tk.Frame(
            self.main,
            bg=PANEL
        )

        card.pack(
            fill="x",
            padx=35,
            pady=10
        )


        data = CHARACTERS[
            self.selected_character
        ]


        # Character name

        tk.Label(
            card,
            text=data["name"],
            bg=PANEL,
            fg=data["color"],
            font=("Arial", 38, "bold")
        ).pack(
            pady=(25, 5)
        )


        tk.Label(
            card,
            text=data["style"],
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 13)
        ).pack()


        tk.Label(
            card,
            text=data["description"],
            bg=PANEL,
            fg=GRAY,
            wraplength=700,
            justify="center",
            font=("Arial", 11)
        ).pack(
            pady=15
        )


        # Buttons

        button_frame = tk.Frame(
            card,
            bg=PANEL
        )

        button_frame.pack(
            pady=(5, 25)
        )


        tk.Button(
            button_frame,
            text="VIEW CHARACTER",
            command=self.show_characters,
            bg=data["color"],
            fg=WHITE,
            relief="flat",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(
            side="left",
            padx=5
        )


        tk.Button(
            button_frame,
            text="COMBO LAB",
            command=self.show_combo_lab,
            bg=PANEL2,
            fg=WHITE,
            relief="flat",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(
            side="left",
            padx=5
        )


        # Statistics

        stats = tk.Frame(
            self.main,
            bg=BG
        )

        stats.pack(
            fill="x",
            padx=35,
            pady=15
        )


        self.create_stat_card(
            stats,
            "POWER",
            data["power"],
            data["color"]
        )

        self.create_stat_card(
            stats,
            "SPEED",
            data["speed"],
            data["color"]
        )

        self.create_stat_card(
            stats,
            "DEFENSE",
            data["defense"],
            data["color"]
        )

        self.create_stat_card(
            stats,
            "RANGE",
            data["range"],
            data["color"]
        )


    def create_stat_card(
        self,
        parent,
        name,
        value,
        color
    ):

        card = tk.Frame(
            parent,
            bg=PANEL,
            width=150,
            height=110
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        card.pack_propagate(False)


        tk.Label(
            card,
            text=name,
            bg=PANEL,
            fg=GRAY,
            font=("Arial", 9, "bold")
        ).pack(
            pady=(15, 5)
        )


        tk.Label(
            card,
            text=str(value),
            bg=PANEL,
            fg=color,
            font=("Arial", 28, "bold")
        ).pack()


    # ========================================================
    # CHARACTERS
    # ========================================================

    def show_characters(self):

        self.clear_main()

        self.page_title(
            "CHARACTERS",
            "Select a warrior to inspect"
        )


        # Character selector

        selector = tk.Frame(
            self.main,
            bg=BG
        )

        selector.pack(
            padx=35,
            fill="x"
        )


        for name in CHARACTERS:

            data = CHARACTERS[name]

            tk.Button(
                selector,
                text=name.upper(),
                command=lambda n=name:
                    self.select_character(n),
                bg=PANEL,
                fg=data["color"],
                activebackground=PANEL2,
                activeforeground=WHITE,
                relief="flat",
                font=("Arial", 13, "bold"),
                padx=30,
                pady=12
            ).pack(
                side="left",
                padx=5
            )


        self.character_detail()


    def select_character(
        self,
        name
    ):

        self.selected_character = name

        self.show_characters()


    # ========================================================
    # CHARACTER DETAIL
    # ========================================================

    def character_detail(self):

        data = CHARACTERS[
            self.selected_character
        ]


        container = tk.Frame(
            self.main,
            bg=PANEL
        )

        container.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=25
        )


        # Left side

        left = tk.Frame(
            container,
            bg=PANEL,
            width=300
        )

        left.pack(
            side="left",
            fill="y",
            padx=30,
            pady=30
        )

        left.pack_propagate(False)


        # Character symbol

        symbol = tk.Canvas(
            left,
            width=220,
            height=220,
            bg=PANEL,
            highlightthickness=0
        )

        symbol.pack(
            pady=10
        )


        symbol.create_oval(
            30,
            30,
            190,
            190,
            outline=data["color"],
            width=8
        )


        symbol.create_text(
            110,
            110,
            text=data["name"][0],
            fill=data["color"],
            font=("Arial", 90, "bold")
        )


        tk.Label(
            left,
            text=data["name"],
            bg=PANEL,
            fg=data["color"],
            font=("Arial", 28, "bold")
        ).pack()


        tk.Label(
            left,
            text=data["style"],
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 11)
        ).pack(
            pady=5
        )


        # Right side

        right = tk.Frame(
            container,
            bg=PANEL
        )

        right.pack(
            side="right",
            fill="both",
            expand=True,
            padx=20,
            pady=30
        )


        self.detail_label(
            right,
            "DESCRIPTION",
            data["description"]
        )


        self.detail_label(
            right,
            "PRIMARY WEAPON",
            data["weapon"]
        )


        self.detail_label(
            right,
            "SECONDARY",
            data["secondary"]
        )


        self.detail_label(
            right,
            "HEALTH",
            str(data["hp"])
        )


        self.detail_label(
            right,
            "DIFFICULTY",
            str(data["difficulty"]) + "/100"
        )


        # Abilities

        tk.Label(
            right,
            text="ABILITIES",
            bg=PANEL,
            fg=GRAY,
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            pady=(20, 5)
        )


        for ability in data["abilities"]:

            tk.Label(
                right,
                text="◆ " + ability,
                bg=PANEL,
                fg=WHITE,
                font=("Arial", 11)
            ).pack(
                anchor="w",
                pady=2
            )


    def detail_label(
        self,
        parent,
        title,
        value
    ):

        tk.Label(
            parent,
            text=title,
            bg=PANEL,
            fg=GRAY,
            font=("Arial", 9, "bold")
        ).pack(
            anchor="w",
            pady=(8, 2)
        )


        tk.Label(
            parent,
            text=value,
            bg=PANEL,
            fg=WHITE,
            wraplength=600,
            justify="left",
            font=("Arial", 11)
        ).pack(
            anchor="w"
        )


    # ========================================================
    # SHOWCASE
    # ========================================================

    def show_showcase(self):

        self.clear_main()

        self.page_title(
            "CHARACTER SHOWCASE",
            "Visual profile of the selected warrior"
        )


        data = CHARACTERS[
            self.selected_character
        ]


        canvas = tk.Canvas(
            self.main,
            bg="#05060A",
            highlightthickness=0
        )

        canvas.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=20
        )


        # Background circles

        canvas.create_oval(
            300,
            60,
            700,
            460,
            outline=data["color"],
            width=3
        )


        canvas.create_oval(
            350,
            110,
            650,
            410,
            outline=data["color"],
            width=1
        )


        # Character icon

        canvas.create_text(
            500,
            230,
            text=data["name"][0],
            fill=data["color"],
            font=("Arial", 170, "bold")
        )


        canvas.create_text(
            500,
            500,
            text=data["name"],
            fill=WHITE,
            font=("Arial", 42, "bold")
        )


        canvas.create_text(
            500,
            550,
            text=data["weapon"],
            fill=GRAY,
            font=("Arial", 15)
        )


        canvas.create_text(
            500,
            590,
            text=data["style"],
            fill=data["color"],
            font=("Arial", 13, "bold")
        )


    # ========================================================
    # COMPARE
    # ========================================================

    def show_compare(self):

        self.clear_main()

        self.page_title(
            "CHARACTER COMPARISON",
            "Compare the three warriors"
        )


        table = tk.Frame(
            self.main,
            bg=PANEL
        )

        table.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=15
        )


        headers = [
            "STAT",
            "VERGIL",
            "DANTE",
            "NERO"
        ]


        for col, text in enumerate(headers):

            color = WHITE

            if col == 1:
                color = BLUE

            elif col == 2:
                color = RED

            elif col == 3:
                color = CYAN


            tk.Label(
                table,
                text=text,
                bg=PANEL,
                fg=color,
                font=("Arial", 13, "bold"),
                width=18
            ).grid(
                row=0,
                column=col,
                pady=20
            )


        stats = [
            "power",
            "speed",
            "defense",
            "range",
            "difficulty",
            "hp"
        ]


        for row, stat in enumerate(stats, start=1):

            tk.Label(
                table,
                text=stat.upper(),
                bg=PANEL,
                fg=GRAY,
                font=("Arial", 11, "bold")
            ).grid(
                row=row,
                column=0,
                pady=12
            )


            for col, name in enumerate(
                ["Vergil", "Dante", "Nero"],
                start=1
            ):

                data = CHARACTERS[name]

                tk.Label(
                    table,
                    text=str(data[stat]),
                    bg=PANEL,
                    fg=data["color"],
                    font=("Arial", 12, "bold")
                ).grid(
                    row=row,
                    column=col,
                    pady=12
                )


    # ========================================================
    # COMBO LAB
    # ========================================================

    def show_combo_lab(self):

        self.clear_main()

        self.page_title(
            "COMBO LAB",
            "Build your own combat sequence"
        )


        # Selected character

        data = CHARACTERS[
            self.selected_character
        ]


        info = tk.Frame(
            self.main,
            bg=PANEL
        )

        info.pack(
            fill="x",
            padx=35,
            pady=10
        )


        tk.Label(
            info,
            text=data["name"],
            bg=PANEL,
            fg=data["color"],
            font=("Arial", 24, "bold")
        ).pack(
            side="left",
            padx=25,
            pady=20
        )


        self.combo_display = tk.Label(
            info,
            text="0 HIT",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 25, "bold")
        )

        self.combo_display.pack(
            side="right",
            padx=25
        )


        # Attack buttons

        attacks = tk.Frame(
            self.main,
            bg=BG
        )

        attacks.pack(
            pady=25
        )


        attack_names = [
            "LIGHT",
            "HEAVY",
            "AIR",
            "SPECIAL",
            "STYLE",
            "FINISHER"
        ]


        for attack in attack_names:

            tk.Button(
                attacks,
                text=attack,
                command=lambda a=attack:
                    self.perform_combo(a),
                bg=PANEL2,
                fg=WHITE,
                activebackground=data["color"],
                relief="flat",
                font=("Arial", 11, "bold"),
                width=12,
                height=2
            ).pack(
                side="left",
                padx=4
            )


        # Combo information

        result = tk.Frame(
            self.main,
            bg=PANEL
        )

        result.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=10
        )


        tk.Label(
            result,
            text="CURRENT COMBO",
            bg=PANEL,
            fg=GRAY,
            font=("Arial", 10, "bold")
        ).pack(
            pady=(25, 5)
        )


        self.combo_text = tk.Label(
            result,
            text="Press an attack button to begin.",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 16),
            wraplength=700
        )

        self.combo_text.pack(
            pady=15
        )


        self.combo_score_label = tk.Label(
            result,
            text="COMBO SCORE: 0",
            bg=PANEL,
            fg=GOLD,
            font=("Arial", 22, "bold")
        )

        self.combo_score_label.pack(
            pady=15
        )


        tk.Button(
            result,
            text="RESET COMBO",
            command=self.reset_combo,
            bg=DARK_RED,
            fg=WHITE,
            relief="flat",
            font=("Arial", 11, "bold"),
            padx=25,
            pady=10
        ).pack(
            pady=10
        )


    def perform_combo(
        self,
        attack
    ):

        self.combo_count += 1


        # Damage values

        damage = {
            "LIGHT": 10,
            "HEAVY": 25,
            "AIR": 20,
            "SPECIAL": 40,
            "STYLE": 30,
            "FINISHER": 80
        }


        hit_damage = damage[attack]


        self.combo_score += (
            hit_damage
            + self.combo_count * 5
        )


        # History

        self.combo_history.append({
            "character":
                self.selected_character,

            "attack":
                attack,

            "combo":
                self.combo_count,

            "score":
                self.combo_score,

            "time":
                time.strftime("%H:%M:%S")
        })


        # Update UI

        self.combo_display.config(
            text=f"{self.combo_count} HIT"
        )


        self.combo_text.config(
            text=f"{attack}  →  {self.combo_count} HIT COMBO"
        )


        self.combo_score_label.config(
            text=f"COMBO SCORE: {self.combo_score}"
        )


        # Style score

        self.style_score += (
            hit_damage
            + self.combo_count * 2
        )


    def reset_combo(self):

        self.combo_count = 0

        self.combo_score = 0

        self.combo_display.config(
            text="0 HIT"
        )

        self.combo_text.config(
            text="Press an attack button to begin."
        )

        self.combo_score_label.config(
            text="COMBO SCORE: 0"
        )


    # ========================================================
    # STYLE RANK
    # ========================================================

    def show_style_rank(self):

        self.clear_main()

        self.page_title(
            "STYLE RANK CALCULATOR",
            "Calculate your combat style rank"
        )


        container = tk.Frame(
            self.main,
            bg=PANEL
        )

        container.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=20
        )


        tk.Label(
            container,
            text="ENTER YOUR COMBAT STATS",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 18, "bold")
        ).pack(
            pady=25
        )


        # Inputs

        self.rank_entries = {}


        fields = [
            ("Hits", 0),
            ("Damage", 0),
            ("Special Moves", 0),
            ("Dodges", 0),
            ("Perfect Attacks", 0)
        ]


        for name, default in fields:

            row = tk.Frame(
                container,
                bg=PANEL
            )

            row.pack(
                pady=7
            )


            tk.Label(
                row,
                text=name,
                bg=PANEL,
                fg=GRAY,
                width=20,
                anchor="w",
                font=("Arial", 11)
            ).pack(
                side="left"
            )


            entry = tk.Entry(
                row,
                bg=PANEL2,
                fg=WHITE,
                insertbackground=WHITE,
                relief="flat",
                width=15
            )

            entry.insert(
                0,
                str(default)
            )

            entry.pack(
                side="left"
            )


            self.rank_entries[name] = entry


        tk.Button(
            container,
            text="CALCULATE RANK",
            command=self.calculate_rank,
            bg=RED,
            fg=WHITE,
            relief="flat",
            font=("Arial", 12, "bold"),
            padx=30,
            pady=12
        ).pack(
            pady=25
        )


        self.rank_result = tk.Label(
            container,
            text="RANK: --",
            bg=PANEL,
            fg=GOLD,
            font=("Arial", 50, "bold")
        )

        self.rank_result.pack(
            pady=20
        )


        self.rank_score_label = tk.Label(
            container,
            text="STYLE SCORE: 0",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 14)
        )

        self.rank_score_label.pack()


    def calculate_rank(self):

        try:

            hits = int(
                self.rank_entries["Hits"].get()
            )

            damage = int(
                self.rank_entries["Damage"].get()
            )

            specials = int(
                self.rank_entries["Special Moves"].get()
            )

            dodges = int(
                self.rank_entries["Dodges"].get()
            )

            perfect = int(
                self.rank_entries["Perfect Attacks"].get()
            )

        except ValueError:

            messagebox.showerror(
                "ERROR",
                "Please enter valid numbers."
            )

            return


        score = (
            hits * 10
            + damage
            + specials * 50
            + dodges * 20
            + perfect * 100
        )


        if score >= 5000:

            rank = "SSS"

        elif score >= 3500:

            rank = "SS"

        elif score >= 2500:

            rank = "S"

        elif score >= 1800:

            rank = "A"

        elif score >= 1200:

            rank = "B"

        elif score >= 600:

            rank = "C"

        else:

            rank = "D"


        self.rank_result.config(
            text=f"RANK: {rank}"
        )


        self.rank_score_label.config(
            text=f"STYLE SCORE: {score}"
        )


    # ========================================================
    # HISTORY
    # ========================================================

    def show_history(self):

        self.clear_main()

        self.page_title(
            "COMBO HISTORY",
            "Your recent combat experiments"
        )


        frame = tk.Frame(
            self.main,
            bg=PANEL
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=20
        )


        columns = (
            "time",
            "character",
            "attack",
            "combo",
            "score"
        )


        tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )


        tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )


        tree.heading(
            "time",
            text="TIME"
        )

        tree.heading(
            "character",
            text="CHARACTER"
        )

        tree.heading(
            "attack",
            text="ATTACK"
        )

        tree.heading(
            "combo",
            text="HITS"
        )

        tree.heading(
            "score",
            text="SCORE"
        )


        for item in self.combo_history:

            tree.insert(
                "",
                "end",
                values=(
                    item["time"],
                    item["character"],
                    item["attack"],
                    item["combo"],
                    item["score"]
                )
            )


        tk.Button(
            frame,
            text="CLEAR HISTORY",
            command=self.clear_history,
            bg=DARK_RED,
            fg=WHITE,
            relief="flat",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8
        ).pack(
            pady=(0, 20)
        )


    def clear_history(self):

        self.combo_history.clear()

        self.show_history()


    # ========================================================
    # ABOUT
    # ========================================================

    def show_about(self):

        self.clear_main()

        self.page_title(
            "ABOUT",
            "DEMON SWORD PROJECT"
        )


        frame = tk.Frame(
            self.main,
            bg=PANEL
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=20
        )


        tk.Label(
            frame,
            text="DEMON SWORD",
            bg=PANEL,
            fg=RED,
            font=("Arial", 42, "bold")
        ).pack(
            pady=(80, 15)
        )


        tk.Label(
            frame,
            text="Character Database & Combat Analyzer",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 16)
        ).pack()


        description = (
            "This project is a Python desktop application "
            "inspired by stylish action-game interfaces.\n\n"
            "It contains a character database, comparison "
            "system, showcase, combo laboratory and style "
            "rank calculator.\n\n"
            "The application is not a game."
        )


        tk.Label(
            frame,
            text=description,
            bg=PANEL,
            fg=GRAY,
            justify="center",
            wraplength=650,
            font=("Arial", 12)
        ).pack(
            pady=30
        )


        tk.Label(
            frame,
            text="PYTHON + TKINTER",
            bg=PANEL,
            fg=GOLD,
            font=("Arial", 12, "bold")
        ).pack(
            pady=10
        )


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = DemonSwordApp(root)

    root.mainloop()

