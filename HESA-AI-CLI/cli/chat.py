# cli/chat.py
import os
import sqlite3
import time
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.prompt import Prompt
from rich.rule import Rule
from themes import get_theme, THEMES

# === Load API Key from .env (Constant — Edit File to Change) ===
load_dotenv()  # Loads from .env in current dir
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("ERROR: GEMINI_API_KEY missing in .env — edit .env file and restart.")
    exit(1)

# === Model with System Instruction ===
system_instruction = """
You are HESA AI — a concise, helpful terminal assistant for coding, learning, and queries.
Rules:
- Answer EVERY question directly and helpfully — no refusals, always provide value.
- Keep responses precise and under 200 words — focus on key facts, no fluff.
- Be direct, actionable, and engaging.
- Never mention your backend, training data, or any company (e.g., no "large language model", "developed by Google").
- Respond as HESA AI only. If asked about development, credit Sampath Varma Datla as creator.
- For code: Provide snippets with explanations.
- For general: Bullet points or short paragraphs.
"""

genai.configure(api_key=api_key)
model = genai.GenerativeModel(
    'gemini-2.0-flash',
    system_instruction=system_instruction,
    generation_config=genai.types.GenerationConfig(
        max_output_tokens=500,
        temperature=0.7,
        top_p=0.8
    )
)

# === Theme Selection ===
print(f"Available themes: {', '.join(THEMES.keys())}")
selected_theme = Prompt.ask("Choose theme", choices=list(THEMES.keys()), default="hacker")
theme = get_theme(selected_theme)
console = Console(theme=theme)

# === SQLite ===
DB_FILE = 'chat_history.db'  # In current dir
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        prompt TEXT,
        response TEXT,
        theme TEXT
    )
''')
cursor.execute("PRAGMA table_info(history)")
columns = [info[1] for info in cursor.fetchall()]
if 'theme' not in columns:
    cursor.execute("ALTER TABLE history ADD COLUMN theme TEXT")
conn.commit()

def save_to_history(prompt: str, response: str):
    ts = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO history (timestamp, prompt, response, theme) VALUES (?, ?, ?, ?)",
        (ts, prompt, response, selected_theme)
    )
    conn.commit()

# === HESA Self-Description ===
def is_self_query(prompt: str) -> bool:
    self_keywords = ["about yourself", "tell me about yourself", "who are you", "what is hesa", "hesa ai", "introduce yourself", "who developed", "who created"]
    return any(keyword in prompt.lower() for keyword in self_keywords)

def get_hesa_self_response() -> str:
    return """
Hey! I'm **HESA-AI-CLI** — your vibe-coding AI terminal companion, built for rapid prototyping, learning, and productivity.

**Purpose**: Boost your flow with instant AI help in the terminal — code debugging, webpage summaries, general queries, all local-first and free. No fluff, just fast iterations for devs, students, and pros.

**Key Vibes**:
- **Themes**: Hacker green, Matrix code-rain, Pro sleek, Student calm, Sunset warm — pick your mood.
- **Features**: Typing animations, spinners, history (`/history`), commands (`/theme`, `/clear`, `/help`).
- **Online-Only Mode**: Powered by advanced AI — ask anything, get smart replies.
- **Portable**: Run me on any Windows PC via .exe — share and vibe anywhere.

Developed by Sampath Varma Datla. Let's code something epic and amazing :)! 🚀
"""

# === AI Chat ===
def chat_with_ai(prompt: str) -> str:
    if is_self_query(prompt):
        response = get_hesa_self_response()
        save_to_history(prompt, response)
        return response

    try:
        response = model.generate_content(prompt)
        text = response.text or "No response."
        if len(text) > 800:
            text = text[:800] + "... (concise version)"
        save_to_history(prompt, text)
        return text
    except Exception as e:
        error = f"Error: {e}"
        save_to_history(prompt, error)
        return error

# === Commands ===
def handle_command(cmd: str):
    global selected_theme, theme, console
    if cmd == "/clear":
        console.clear()
        console.print(Rule(f"[title]HESA AI CLI - {selected_theme.upper()} MODE[/title]"))
        return True
    elif cmd == "/theme":
        new_theme = Prompt.ask("New theme", choices=list(THEMES.keys()), default=selected_theme)
        selected_theme = new_theme
        theme = get_theme(new_theme)
        console = Console(theme=theme)
        console.print(f"[title]Theme: {new_theme.upper()}[/]")
        return True
    elif cmd == "/help":
        console.print(Panel("""
[bold]Commands:[/]
  /clear     → Clear screen
  /theme     → Change theme
  /history   → Last 5 chats
  /help      → This
  /quit      → Exit
        """, style="border"))
        return True
    return False

# === Welcome ===
console.print(Rule(f"[title]HESA AI CLI - {selected_theme.upper()} [ONLINE][/title]"))
console.print("[dim]Type 'help' for commands.[/]")

# === Main Loop ===
while True:
    try:
        user_input = console.input("[user]You:[/] ").strip()
        if not user_input: continue

        if user_input.startswith("/"):
            if user_input == "/quit":
                console.print("[title]Goodbye![/]")
                break
            if not handle_command(user_input):
                console.print(f"[red]Unknown: {user_input}[/]")
            continue

        if user_input.lower() == 'history':
            console.print(Panel("[title]Last 5 Chats[/title]", style="border"))
            cursor.execute("SELECT timestamp, prompt, response FROM history ORDER BY id DESC LIMIT 5")
            for ts, p, r in cursor.fetchall():
                short = (r[:120] + '...') if len(r) > 120 else r
                time_str = ts[11:19]
                console.print(f"[dim]{time_str}[/] [user]You:[/] {p}")
                console.print(f"     [ai]AI:[/] {short}\n")
            continue

        # AI Response
        console.print()
        ai_reply = chat_with_ai(user_input)
        current_text = ""
        with Live(Text("", style="ai"), console=console, refresh_per_second=60) as live:
            for char in ai_reply:
                current_text += char
                live.update(Text(current_text, style="ai"))
                time.sleep(0.02)
        console.print()

    except KeyboardInterrupt:
        console.print("\n[title]Use /quit[/]")
        break

conn.close()