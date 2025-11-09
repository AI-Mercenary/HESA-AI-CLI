# cli/themes.py
from rich.theme import Theme

THEMES = {
    "hacker": {
        "user": "bold green on black",
        "ai": "bright_green",
        "title": "bold bright_green",
        "border": "bright_green",
        "spinner": "green"
    },
    "student": {
        "user": "bold blue",
        "ai": "cyan",
        "title": "bold cyan",
        "border": "blue",
        "spinner": "blue"
    },
    "pro": {
        "user": "bold white",
        "ai": "bright_white",
        "title": "bold bright_white",
        "border": "bright_white",
        "spinner": "white"
    },
    "matrix": {
        "user": "bold #00ff00",
        "ai": "#00ff41",
        "title": "bold #00ff00",
        "border": "#00ff00",
        "spinner": "green"
    },
    "sunset": {
        "user": "bold #ff6b6b",
        "ai": "#f7b731",
        "title": "bold #ff6b6b",
        "border": "#ff6b6b",
        "spinner": "yellow"
    }
}

def get_theme(name: str):
    if name not in THEMES:
        name = "hacker"
    config = THEMES[name]
    return Theme({
        "user": config["user"],
        "ai": config["ai"],
        "title": config["title"],
        "border": config["border"],
        "spinner": config["spinner"]
    })