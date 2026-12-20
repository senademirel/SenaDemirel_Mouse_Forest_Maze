import tkinter as tk
import random
import math
import os
import sys
from walls import MAZES

try:
    import winsound
except ImportError:
    winsound = None

try:
    import ctypes
except ImportError:
    ctypes = None

SCALE = 2
WIDTH = 480
HEIGHT = 360
STEP = 3
FRAME_MS = 33
MOUSE_RADIUS = 8
WALL_HALF = 4
START_X = 67
START_Y = 339
DOOR_X = 440
DOOR_Y = 40

FOLDER = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(FOLDER, "assets")
SOUNDS = os.path.join(FOLDER, "sounds")

root = tk.Tk()
root.title("Mouse's Forest Maze")
root.resizable(False, False)
canvas = tk.Canvas(root, width=WIDTH * SCALE, height=HEIGHT * SCALE, highlightthickness=0)
canvas.pack()

image_names = [
    "bg_menu", "bg_levels", "maze1", "maze2", "maze3", "maze4", "maze5",
    "btn_classic", "btn_melon", "btn_home",
    "btn_level1", "btn_level2", "btn_level3", "btn_level4", "btn_level5",
    "mouse_up", "mouse_down", "mouse_left", "mouse_right",
    "cat_up", "cat_down", "cat_left", "cat_right",
    "watermelon", "door", "hearts_1", "hearts_2", "hearts_3", "pause", "play",
    "card_complete", "card_win", "card_ohno", "card_timesover", "card_paused",
]
images = {}
for name in image_names:
    images[name] = tk.PhotoImage(file=os.path.join(ASSETS, name + ".png"))

buttons_menu = {
    "classic": (240, 180, 124, 37),
    "melon": (240, 260, 134, 37),
}
buttons_levels = {
    "level1": (80, 180, 32, 35),
    "level2": (160, 180, 32, 35),
    "level3": (240, 180, 32, 35),
    "level4": (320, 180, 32, 35),
    "level5": (400, 180, 32, 35),
    "home": (35, 30, 25, 27),
}
pause_button = (452, 336, 17, 18)

game = {
    "screen": "menu",
    "mod": 0,
    "level": 1,
    "lives": 3,
    "time": 60,
    "watermelon": 0,
    "high_score": 0,
    "best_score": 0,
    "x": START_X,
    "y": START_Y,
    "direction": "right",
    "trail": [],
    "cat_x": START_X,
    "cat_y": START_Y,
    "cat_direction": "right",
    "cat_wait": 0,
    "melon_x": 0,
    "melon_y": 0,
    "paused": False,
    "frames": 0,
    "card": "",
    "card_frames": 0,
    "after_card": "",
    "keys": set(),
}


def mci(command):
    if sys.platform != "win32" or ctypes is None:
        return 1
    try:
        return ctypes.windll.winmm.mciSendStringW(command, None, 0, None)
    except Exception:
        return 1


def load_sounds():
    for name in ["music", "boing", "collect", "tick", "tock"]:
        path = os.path.join(SOUNDS, name + ".wav")
        mci('open "' + path + '" type mpegvideo alias ' + name)
    mci("setaudio music volume to 400")


def play_sound(name):
    if mci("play " + name + " from 0") != 0 and winsound is not None:
        path = os.path.join(SOUNDS, name + ".wav")
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)


def start_music():
    if mci("play music from 0 repeat") != 0 and winsound is not None:
        path = os.path.join(SOUNDS, "music.wav")
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)


def distance_to_segment(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    length = dx * dx + dy * dy
    if length == 0:
        t = 0
    else:
        t = ((px - x1) * dx + (py - y1) * dy) / length
        t = max(0, min(1, t))
    nearest_x = x1 + t * dx
    nearest_y = y1 + t * dy
    return math.hypot(px - nearest_x, py - nearest_y)


def touching_wall(x, y):
    limit = 8 + MOUSE_RADIUS
    if x < limit or x > WIDTH - limit or y < limit or y > HEIGHT - limit:
        return True
    for wall in MAZES[game["level"] - 1]:
        if distance_to_segment(x, y, wall[0], wall[1], wall[2], wall[3]) < MOUSE_RADIUS + WALL_HALF:
            return True
    return False


def inside(button, x, y):
    center_x, center_y, half_w, half_h = button
    return abs(x - center_x) <= half_w and abs(y - center_y) <= half_h


def show_menu():
    game["screen"] = "menu"


def show_levels():
    game["screen"] = "levels"


def reset_positions():
    game["x"] = START_X
    game["y"] = START_Y
    game["direction"] = "right"
    game["trail"] = []
    game["cat_x"] = START_X
    game["cat_y"] = START_Y
    game["cat_direction"] = "right"
    game["cat_wait"] = 60


def new_watermelon():
    game["melon_x"] = random.randint(20, WIDTH - 20)
    game["melon_y"] = random.randint(20, HEIGHT - 20)
    while touching_wall(game["melon_x"], game["melon_y"]):
        game["melon_x"] = random.randint(20, WIDTH - 20)
        game["melon_y"] = random.randint(20, HEIGHT - 20)


def start_game(mod, level):
    game["mod"] = mod
    game["level"] = level
    game["lives"] = 3
    game["time"] = 60
    game["watermelon"] = 0
    game["paused"] = False
    game["frames"] = 0
    game["keys"] = set()
    reset_positions()
    if mod == 2:
        new_watermelon()
    game["screen"] = "play"


def show_card(card, seconds, after):
    game["card"] = card
    game["card_frames"] = int(seconds * 1000 / FRAME_MS)
    game["after_card"] = after
    game["screen"] = "card"


def lose_life():
    play_sound("boing")
    game["lives"] = game["lives"] - 1
    if game["lives"] == 0:
        show_card("card_ohno", 2, "levels")
    else:
        reset_positions()


def reach_door():
    if game["level"] == 5:
        show_card("card_win", 3, "menu")
    else:
        show_card("card_complete", 2, "levels")


def time_over():
    game["high_score"] = game["watermelon"]
    if game["watermelon"] > game["best_score"]:
        game["best_score"] = game["watermelon"]
    show_card("card_timesover", 3, "menu")


def on_click(event):
    x = event.x / SCALE
    y = event.y / SCALE
    if game["screen"] == "menu":
        if inside(buttons_menu["classic"], x, y):
            show_levels()
        elif inside(buttons_menu["melon"], x, y):
            start_game(2, 1)
    elif game["screen"] == "levels":
        if inside(buttons_levels["home"], x, y):
            show_menu()
        for number in range(1, 6):
            if inside(buttons_levels["level" + str(number)], x, y):
                start_game(1, number)
    elif game["screen"] == "play":
        if inside(pause_button, x, y):
            game["paused"] = not game["paused"]


def key_down(event):
    key = event.keysym
    if key in ("p", "P") and game["screen"] == "play":
        game["paused"] = not game["paused"]
    else:
        game["keys"].add(key)


def key_up(event):
    game["keys"].discard(event.keysym)


def move_mouse():
    moves = {"Up": (0, -STEP), "Down": (0, STEP), "Left": (-STEP, 0), "Right": (STEP, 0)}
    moved = False
    for key in moves:
        if key in game["keys"]:
            new_x = game["x"] + moves[key][0]
            new_y = game["y"] + moves[key][1]
            game["direction"] = key.lower()
            if game["mod"] == 2 and touching_wall(new_x, new_y):
                continue
            game["x"] = new_x
            game["y"] = new_y
            moved = True
    if moved:
        game["trail"].append((game["x"], game["y"], game["direction"]))


def move_cat():
    if game["cat_wait"] > 0:
        game["cat_wait"] = game["cat_wait"] - 1
        return
    if len(game["trail"]) > 0:
        point = game["trail"].pop(0)
        game["cat_x"] = point[0]
        game["cat_y"] = point[1]
        game["cat_direction"] = point[2]


def update():
    if game["screen"] == "card":
        game["card_frames"] = game["card_frames"] - 1
        if game["card_frames"] <= 0:
            if game["after_card"] == "levels":
                show_levels()
            else:
                show_menu()
        return
    if game["screen"] != "play" or game["paused"]:
        return

    game["frames"] = game["frames"] + 1
    move_mouse()

    if game["mod"] == 1:
        move_cat()
        cat_close = game["cat_wait"] == 0 and math.hypot(game["x"] - game["cat_x"], game["y"] - game["cat_y"]) < 14
        if touching_wall(game["x"], game["y"]) or cat_close:
            lose_life()
        elif math.hypot(game["x"] - DOOR_X, game["y"] - DOOR_Y) < 20:
            reach_door()

    if game["mod"] == 2:
        if math.hypot(game["x"] - game["melon_x"], game["y"] - game["melon_y"]) < 16:
            game["watermelon"] = game["watermelon"] + 1
            play_sound("collect")
            new_watermelon()
        if game["frames"] % 30 == 0:
            game["time"] = game["time"] - 1
            if 0 < game["time"] <= 10:
                play_sound("tick")
            if game["time"] == 0:
                time_over()
        elif game["frames"] % 30 == 15 and 0 < game["time"] <= 10:
            play_sound("tock")


def picture(name, x, y):
    canvas.create_image(x * SCALE, y * SCALE, image=images[name])


def label(text, x, y, size=16, color="#24301F"):
    canvas.create_text(x * SCALE, y * SCALE, text=text, font=("Arial", size, "bold"), fill=color)


def counter(name, value, x, y):
    canvas.create_rectangle(x * SCALE, y * SCALE, (x + 90) * SCALE, (y + 22) * SCALE, fill="#E6F0FF", outline="#C4CCD9")
    canvas.create_text((x + 6) * SCALE, (y + 11) * SCALE, text=name, anchor="w", font=("Arial", 15, "bold"), fill="#575E75")
    canvas.create_rectangle((x + 58) * SCALE, (y + 3) * SCALE, (x + 86) * SCALE, (y + 19) * SCALE, fill="#FF8C1A", outline="#FF8C1A")
    canvas.create_text((x + 72) * SCALE, (y + 11) * SCALE, text=str(value), font=("Arial", 15, "bold"), fill="white")


def draw_play():
    if game["mod"] == 1:
        picture("maze" + str(game["level"]), WIDTH / 2, HEIGHT / 2)
        picture("door", DOOR_X, DOOR_Y)
        if game["cat_wait"] == 0:
            picture("cat_" + game["cat_direction"], game["cat_x"], game["cat_y"])
        picture("mouse_" + game["direction"], game["x"], game["y"])
        picture("hearts_" + str(max(game["lives"], 1)), 240, 17)
        counter("Level", game["level"], 5, 5)
    else:
        picture("maze1", WIDTH / 2, HEIGHT / 2)
        picture("watermelon", game["melon_x"], game["melon_y"])
        picture("mouse_" + game["direction"], game["x"], game["y"])
        counter("time", game["time"], 5, 5)
        counter("melons", game["watermelon"], 5, 31)
        if 0 < game["time"] <= 10:
            label("tick-tock!", 240, 20, 18, "#9A4A12")
    if game["paused"]:
        picture("card_paused", WIDTH / 2, HEIGHT / 2)
        picture("play", pause_button[0], pause_button[1])
    else:
        picture("pause", pause_button[0], pause_button[1])


def draw():
    canvas.delete("all")
    if game["screen"] == "menu":
        picture("bg_menu", WIDTH / 2, HEIGHT / 2)
        picture("btn_classic", 240, 180)
        picture("btn_melon", 240, 260)
        label("Best score: " + str(game["best_score"]), 240, 340, 14, "#1E3A1F")
    elif game["screen"] == "levels":
        picture("bg_levels", WIDTH / 2, HEIGHT / 2)
        for number in range(1, 6):
            picture("btn_level" + str(number), 80 * number, 180)
        picture("btn_home", 35, 30)
    elif game["screen"] == "play":
        draw_play()
    elif game["screen"] == "card":
        draw_play()
        picture(game["card"], WIDTH / 2, HEIGHT / 2)
        if game["card"] == "card_timesover":
            label(str(game["high_score"]), 330, 202, 22, "#E07000")
            label(str(game["best_score"]), 330, 251, 22, "#E07000")


def loop():
    update()
    draw()
    root.after(FRAME_MS, loop)


load_sounds()
start_music()
canvas.bind("<Button-1>", on_click)
root.bind("<KeyPress>", key_down)
root.bind("<KeyRelease>", key_up)
loop()
root.mainloop()
