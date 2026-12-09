import tkinter as tk
import random
import time
import math
import os
from PIL import Image, ImageTk

WIDTH = 850
HEIGHT = 600

BG = "#151827"
WHITE = "#F2F2F2"
PLAYER_COLOR = "#55D6BE"
GROUND_COLOR = "#626A82"
PLATFORM_COLOR = "#8A91A8"
DANGER_COLOR = "#E65C70"
HIDDEN_COLOR = "#C9A65B"

GRAVITY = 0.65
JUMP_POWER = -12.5
MOVE_SPEED = 5

LEVELS = [
    {
        "name": "THE BEGINNING",
        "hint": "Some platforms are invisible. Get close to reveal them!",
        "start": (50, 460),
        "goal": (760, 460),
        "platforms": [
            (0, 540, 850, 60, "normal"),
            (170, 465, 100, 18, "normal"),
            (310, 390, 100, 18, "invisible"),
            (470, 320, 100, 18, "normal"),
            (630, 390, 100, 18, "invisible"),
        ]
    },
    {
        "name": "DON'T TRUST THE FLOOR",
        "hint": "Red platforms disappear shortly after you land!",
        "start": (50, 460),
        "goal": (760, 460),
        "platforms": [
            (0, 540, 850, 60, "normal"),
            (150, 465, 100, 18, "crumble"),
            (300, 390, 100, 18, "normal"),
            (440, 320, 100, 18, "crumble"),
            (590, 390, 100, 18, "normal"),
            (730, 465, 100, 18, "crumble"),
        ]
    },
    {
        "name": "NEVER LOOK BACK",
        "hint": "Golden platforms disappear when you're looking toward them!",
        "start": (50, 460),
        "goal": (760, 460),
        "platforms": [
            (0, 540, 850, 60, "normal"),
            (150, 465, 100, 18, "gaze"),
            (300, 390, 100, 18, "normal"),
            (450, 320, 100, 18, "gaze"),
            (600, 390, 100, 18, "normal"),
            (740, 465, 100, 18, "gaze"),
        ]
    },
    {
        "name": "MOVING TARGET",
        "hint": "Watch the moving platform and time your jumps!",
        "start": (50, 460),
        "goal": (760, 460),
        "platforms": [
            (0, 540, 850, 60, "normal"),
            (150, 450, 100, 18, "normal"),
            (300, 365, 100, 18, "moving"),
            (470, 300, 100, 18, "normal"),
            (640, 390, 100, 18, "moving"),
        ]
    }
]


class FloorIsLying:

    def __init__(self, root):

        self.root = root
        self.root.title("THE FLOOR IS LYING")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG,
            highlightthickness=0
        )

        self.canvas.pack()
                

        folder = os.path.dirname(os.path.abspath(__file__))
        img = Image.open(os.path.join(folder, "Images", "char.png")).convert("RGBA")
        img = img.resize((28, 38))

        self.player_img_right = ImageTk.PhotoImage(img)
        self.player_img_left = ImageTk.PhotoImage(
            img.transpose(Image.FLIP_LEFT_RIGHT)
        )

        self.keys = set()
        

        self.keys = set()

        self.level = 0
        self.deaths = 0
        self.won = False
        self.game_over = False

        self.root.bind("<KeyPress>", self.key_down)
        self.root.bind("<KeyRelease>", self.key_up)

        self.load_level()
        self.update_game()

    
    def load_level(self):

        data = LEVELS[self.level]

        self.player_x = float(data["start"][0])
        self.player_y = float(data["start"][1])

        self.player_w = 28
        self.player_h = 38

        self.vx = 0
        self.vy = 0

        self.facing = 1
        self.on_ground = False

        self.platforms = []

        for x, y, w, h, kind in data["platforms"]:

            platform = {
                "x": float(x),
                "y": float(y),
                "w": float(w),
                "h": float(h),
                "kind": kind,
                "original_x": float(x),
                "direction": 1,
                "active": True,
                "timer": 0
            }

            self.platforms.append(platform)

        self.won = False
        self.game_over = False

 

    def key_down(self, event):

        key = event.keysym.lower()

        self.keys.add(key)

        if key == "r":
            self.restart()

        if key == "space" and self.game_over:
            self.restart()

        if key == "space" and self.won:
            self.next_level()

    def key_up(self, event):

        self.keys.discard(event.keysym.lower())


    def restart(self):

        if self.won:
            self.load_level()
        else:
            self.deaths += 1
            self.load_level()

    def next_level(self):

        if self.level < len(LEVELS) - 1:

            self.level += 1
            self.load_level()

        else:

            self.game_over = True
            self.won = False


    def move_player(self):

        self.vx = 0

        if "a" in self.keys or "left" in self.keys:

            self.vx = -MOVE_SPEED
            self.facing = -1

        if "d" in self.keys or "right" in self.keys:

            self.vx = MOVE_SPEED
            self.facing = 1

        # Jump
        if (
            ("space" in self.keys or "w" in self.keys or "up" in self.keys)
            and self.on_ground
        ):

            self.vy = JUMP_POWER
            self.on_ground = False

        old_bottom = self.player_y + self.player_h

        # Horizontal movement
        self.player_x += self.vx

        self.player_x = max(
            0,
            min(WIDTH - self.player_w, self.player_x)
        )

        # Gravity
        self.vy += GRAVITY
        self.player_y += self.vy

        new_bottom = self.player_y + self.player_h

        self.on_ground = False

        # Platform collision
        if self.vy >= 0:

            for p in self.platforms:

                if not p["active"]:
                    continue

                px = p["x"]
                py = p["y"]
                pw = p["w"]

                player_left = self.player_x
                player_right = self.player_x + self.player_w

                overlap = (
                    player_right > px
                    and player_left < px + pw
                )

                crossed_platform = (
                    old_bottom <= py + 5
                    and new_bottom >= py
                )

                # Gaze platforms disappear when looked at
                if p["kind"] == "gaze":

                    center = px + pw / 2
                    player_center = self.player_x + self.player_w / 2

                    distance = abs(center - player_center)

                    looking_at = (
                        (center - player_center) * self.facing > 0
                        and distance < 260
                    )

                    if looking_at:
                        continue

                if overlap and crossed_platform:

                    self.player_y = py - self.player_h
                    self.vy = 0
                    self.on_ground = True

                    # Crumbling platform
                    if p["kind"] == "crumble":

                        p["timer"] += 1

                        if p["timer"] > 35:
                            p["active"] = False

                    break

        # Moving platforms
        for p in self.platforms:

            if p["kind"] == "moving" and p["active"]:

                p["x"] += p["direction"] * 2

                if abs(p["x"] - p["original_x"]) > 65:

                    p["direction"] *= -1

        # Fall detection
        if self.player_y > HEIGHT:

            self.deaths += 1
            self.load_level()

    # ======================================
    # INVISIBLE PLATFORM VISIBILITY
    # ======================================

    def is_visible(self, p):

        if p["kind"] == "normal":
            return True

        if p["kind"] == "invisible":

            center = p["x"] + p["w"] / 2
            player_center = self.player_x + self.player_w / 2

            distance = math.sqrt(
                (center - player_center) ** 2
                + (p["y"] - self.player_y) ** 2
            )

            return distance < 145

        if p["kind"] == "crumble":
            return True

        if p["kind"] == "gaze":

            center = p["x"] + p["w"] / 2
            player_center = self.player_x + self.player_w / 2

            distance = abs(center - player_center)

            looking_at = (
                (center - player_center) * self.facing > 0
                and distance < 260
            )

            return not looking_at

        return True

    def draw_platforms(self):

        for p in self.platforms:

            if not p["active"]:
                continue

            x = p["x"]
            y = p["y"]
            w = p["w"]
            h = p["h"]

            visible = self.is_visible(p)

            if not visible:

                # Small hint for hidden platforms
                if p["kind"] == "invisible":

                    self.canvas.create_text(
                        x + w / 2,
                        y,
                        text="?",
                        fill="#555C72",
                        font=("Arial", 14, "bold")
                    )

                continue

            if p["kind"] == "normal":

                color = PLATFORM_COLOR

            elif p["kind"] == "invisible":

                color = HIDDEN_COLOR

            elif p["kind"] == "crumble":

                color = DANGER_COLOR

            elif p["kind"] == "gaze":

                color = "#D8B45B"

            elif p["kind"] == "moving":

                color = "#61A8E8"

            else:

                color = PLATFORM_COLOR

            self.canvas.create_rectangle(
                x, y, x + w, y + h,
                fill=color,
                outline=""
            )

            # Platform details
            self.canvas.create_line(
                x, y, x + w, y,
                fill="#FFFFFF",
                width=2
            )

            if p["kind"] == "crumble":

                self.canvas.create_text(
                    x + w / 2,
                    y - 13,
                    text="!",
                    fill=DANGER_COLOR,
                    font=("Arial", 12, "bold")
                )

    def draw_player(self):

        if self.facing == 1:
            img = self.player_img_right
        else:
            img = self.player_img_left

        self.canvas.create_image(
            self.player_x,
            self.player_y,
            image=img,
            anchor="nw"
        )

       
    def draw_goal(self):

        gx, gy = LEVELS[self.level]["goal"]

        self.canvas.create_rectangle(
            gx, gy - 42,
            gx + 35, gy + 38,
            fill="#7D5AE8",
            outline="#BBA7FF",
            width=3
        )

        self.canvas.create_text(
            gx + 17,
            gy - 52,
            text="EXIT",
            fill=WHITE,
            font=("Arial", 10, "bold")
        )


    def draw_hud(self):

        data = LEVELS[self.level]

        self.canvas.create_text(
            20, 20,
            anchor="nw",
            text=f"LEVEL {self.level + 1}: {data['name']}",
            fill=WHITE,
            font=("Arial", 15, "bold")
        )

        self.canvas.create_text(
            WIDTH - 20, 20,
            anchor="ne",
            text=f"DEATHS: {self.deaths}",
            fill="#F17B85",
            font=("Arial", 13, "bold")
        )

        self.canvas.create_text(
            WIDTH / 2, 48,
            text=data["hint"],
            fill="#A9B0C7",
            font=("Arial", 10)
        )

        self.canvas.create_text(
            WIDTH / 2, HEIGHT - 17,
            text="A / D or ARROWS: MOVE     SPACE: JUMP     R: RESTART",
            fill="#777F99",
            font=("Arial", 10)
        )


    def check_goal(self):

        gx, gy = LEVELS[self.level]["goal"]

        player_center = self.player_x + self.player_w / 2

        if (
            gx - 10 < player_center < gx + 45
            and abs(self.player_y + self.player_h - (gy + 38)) < 70
        ):

            self.won = True


    def draw_overlay(self, title, subtitle, color):

        self.canvas.create_rectangle(
            0, 0, WIDTH, HEIGHT,
            fill="#080B15",
            stipple="gray50",
            outline=""
        )

        self.canvas.create_text(
            WIDTH / 2, HEIGHT / 2 - 55,
            text=title,
            fill=color,
            font=("Arial", 32, "bold")
        )

        self.canvas.create_text(
            WIDTH / 2, HEIGHT / 2 + 5,
            text=subtitle,
            fill=WHITE,
            font=("Arial", 14)
        )

        self.canvas.create_text(
            WIDTH / 2, HEIGHT / 2 + 65,
            text="PRESS SPACE TO CONTINUE",
            fill="#A9B0C7",
            font=("Arial", 12, "bold")
        )


    def draw(self):

        self.canvas.delete("all")

        # Background decoration
        for i in range(0, WIDTH, 50):

            self.canvas.create_line(
                i, 0, i, HEIGHT,
                fill="#1C2133"
            )

        for i in range(0, HEIGHT, 50):

            self.canvas.create_line(
                0, i, WIDTH, i,
                fill="#1C2133"
            )

        self.draw_platforms()
        self.draw_goal()
        self.draw_player()
        self.draw_hud()

        if self.won:

            if self.level == len(LEVELS) - 1:

                self.draw_overlay(
                    "YOU ESCAPED!",
                    f"You completed all levels! Total deaths: {self.deaths}",
                    "#55D6BE"
                )

            else:

                self.draw_overlay(
                    "LEVEL COMPLETE!",
                    "You found the exit!",
                    "#55D6BE"
                )

        if self.game_over:

            self.draw_overlay(
                "GAME COMPLETED!",
                f"Congratulations! Total deaths: {self.deaths}",
                "#55D6BE"
            )

 
    def update_game(self):

        if not self.won and not self.game_over:

            self.move_player()
            self.check_goal()

        self.draw()

        self.root.after(16, self.update_game)

if __name__ == "__main__":

    root = tk.Tk()

    game = FloorIsLying(root)

    root.mainloop()