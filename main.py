import io
import json
import os
import shutil
import sys
import threading
import time
import traceback
import urllib.request
import zipfile

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

try:
    from kivy.uix.codeinput import CodeInput
    from pygments.lexers import PythonLexer
    HAS_CODEINPUT = True
except Exception:
    HAS_CODEINPUT = False

Window.clearcolor = (0.05, 0.06, 0.09, 1)

# --- Starter Projects ---
STARTER_PROJECTS = {
    "hello_numpy.py": '''import sys
import numpy as np

print("Python Version:", sys.version.split()[0])
print("NumPy Version:", np.__version__)

arr = np.array([10, 20, 30, 40, 50])
print("Array:", arr)
print("Mean:", np.mean(arr))
print("Squared:", arr ** 2)
''',
    "snake_game.py": '''# Classic Snake Game (Touch / Button Controls)
import random
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.widget import Widget


class SnakeBoard(Widget):
    def __init__(self, on_score, **kwargs):
        super().__init__(**kwargs)
        self.on_score = on_score
        self.grid = 18
        self.reset()
        self.event = Clock.schedule_interval(self.step, 0.16)

    def reset(self):
        self.snake = [(9, 9), (8, 9), (7, 9)]
        self.direction = (1, 0)
        self.food = self.spawn_food()
        self.score = 0
        self.game_over = False
        self.on_score(0, False)

    def spawn_food(self):
        while True:
            pos = (random.randint(0, self.grid - 1), random.randint(0, self.grid - 1))
            if pos not in self.snake:
                return pos

    def set_dir(self, dx, dy):
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.direction = (dx, dy)

    def step(self, dt):
        if self.game_over:
            return
        hx, hy = self.snake[0]
        nx, ny = (hx + self.direction[0]) % self.grid, (hy + self.direction[1]) % self.grid
        if (nx, ny) in self.snake:
            self.game_over = True
            self.on_score(self.score, True)
            self.draw()
            return
        self.snake.insert(0, (nx, ny))
        if (nx, ny) == self.food:
            self.score += 10
            self.food = self.spawn_food()
            self.on_score(self.score, False)
        else:
            self.snake.pop()
        self.draw()

    def draw(self):
        self.canvas.clear()
        size = min(self.width, self.height)
        cell = size / self.grid
        ox = self.x + (self.width - size) / 2
        oy = self.y + (self.height - size) / 2
        with self.canvas:
            Color(0.08, 0.1, 0.14, 1)
            Rectangle(pos=(ox, oy), size=(size, size))
            Color(0.95, 0.3, 0.3, 1)
            Rectangle(pos=(ox + self.food[0] * cell, oy + self.food[1] * cell), size=(cell - 1, cell - 1))
            for i, (sx, sy) in enumerate(self.snake):
                Color(0.95, 0.78, 0.2, 1) if i == 0 else Color(0.2, 0.82, 0.45, 1)
                Rectangle(pos=(ox + sx * cell, oy + sy * cell), size=(cell - 1, cell - 1))

    def stop(self):
        if self.event:
            self.event.cancel()


root = BoxLayout(orientation="vertical", spacing=6, padding=6)
score_lbl = Label(text="Score: 0", size_hint_y=None, height=36, bold=True, color=(0.95, 0.78, 0.2, 1))

def update_score(s, over):
    score_lbl.text = f"GAME OVER! Score: {s}" if over else f"Score: {s}"

board = SnakeBoard(on_score=update_score)
root.add_widget(score_lbl)
root.add_widget(board)

pad = BoxLayout(orientation="vertical", size_hint_y=None, height=130, spacing=4)
row1 = BoxLayout(spacing=4)
row1.add_widget(Button(text="UP", on_press=lambda *_: board.set_dir(0, 1)))
row2 = BoxLayout(spacing=4)
row2.add_widget(Button(text="LEFT", on_press=lambda *_: board.set_dir(-1, 0)))
row2.add_widget(Button(text="RESTART", on_press=lambda *_: board.reset()))
row2.add_widget(Button(text="RIGHT", on_press=lambda *_: board.set_dir(1, 0)))
row3 = BoxLayout(spacing=4)
row3.add_widget(Button(text="DOWN", on_press=lambda *_: board.set_dir(0, -1)))
pad.add_widget(row1)
pad.add_widget(row2)
pad.add_widget(row3)
root.add_widget(pad)

# Launch the game on the built-in Game Stage!
launch_widget(root, on_stop=board.stop)
print("Snake Game launched!")
''',
    "bouncing_balls.py": '''# 60 FPS Bouncing Balls Demo
import random
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Rectangle
from kivy.uix.widget import Widget


class BallCanvas(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.balls = [
            [random.uniform(50, 300), random.uniform(50, 400),
             random.uniform(-4, 4), random.uniform(-4, 4),
             random.uniform(18, 36),
             (random.uniform(0.3, 1), random.uniform(0.3, 1), random.uniform(0.3, 1), 1)]
            for _ in range(14)
        ]
        self.event = Clock.schedule_interval(self.update, 1 / 60.0)

    def update(self, dt):
        self.canvas.clear()
        with self.canvas:
            Color(0.05, 0.07, 0.11, 1)
            Rectangle(pos=self.pos, size=self.size)
            for b in self.balls:
                b[0] += b[2]
                b[1] += b[3]
                r = b[4]
                if b[0] < self.x or b[0] + r > self.right:
                    b[2] *= -1
                if b[1] < self.y or b[1] + r > self.top:
                    b[3] *= -1
                Color(*b[5])
                Ellipse(pos=(b[0], b[1]), size=(r, r))

    def stop(self):
        if self.event:
            self.event.cancel()


demo = BallCanvas()
launch_widget(demo, on_stop=demo.stop)
print("60 FPS Bouncing Balls running on GAME tab!")
'''
}


class PythonProIDE(App):
    def build(self):
        self.title = "Python Pro IDE"
        self.base_dir = os.path.join(self.user_data_dir, "workspace")
        self.projects_dir = os.path.join(self.base_dir, "projects")
        self.packages_dir = os.path.join(self.base_dir, "site_packages")
        os.makedirs(self.projects_dir, exist_ok=True)
        os.makedirs(self.packages_dir, exist_ok=True)

        if self.packages_dir not in sys.path:
            sys.path.insert(0, self.packages_dir)

        if not os.listdir(self.projects_dir):
            for fname, content in STARTER_PROJECTS.items():
                with open(os.path.join(self.projects_dir, fname), "w", encoding="utf-8") as f:
                    f.write(content)

        self.current_file = sorted(os.listdir(self.projects_dir))[0]
        self.active_game_stop = None
        self.repl_globals = {"__name__": "__main__"}

        self.root_layout = BoxLayout(orientation="vertical", padding=8, spacing=8)

        # Top Navigation Bar
        nav = BoxLayout(size_hint_y=None, height=46, spacing=6)
        self.tab_buttons = {}
        for tab_id, label in [
            ("editor", "EDITOR"),
            ("projects", "PROJECTS"),
            ("game", "GAME / GUI"),
            ("terminal", "TERMINAL"),
        ]:
            btn = Button(
                text=label,
                bold=True,
                font_size="12sp",
                background_normal="",
                background_color=(0.14, 0.17, 0.24, 1),
                color=(0.9, 0.92, 0.96, 1),
            )
            btn.bind(on_press=lambda _, t=tab_id: self.switch_tab(t))
            self.tab_buttons[tab_id] = btn
            nav.add_widget(btn)
        self.root_layout.add_widget(nav)

        # Content Container
        self.content_area = BoxLayout(orientation="vertical")
        self.root_layout.add_widget(self.content_area)

        # Build all 4 views
        self.views = {
            "editor": self._build_editor_view(),
            "projects": self._build_projects_view(),
            "game": self._build_game_view(),
            "terminal": self._build_terminal_view(),
        }

        self.load_file(self.current_file)
        self.switch_tab("editor")
        return self.root_layout

    def switch_tab(self, tab_id):
        self.content_area.clear_widgets()
        self.content_area.add_widget(self.views[tab_id])
        for tid, btn in self.tab_buttons.items():
            if tid == tab_id:
                btn.background_color = (0.85, 0.65, 0.18, 1)
                btn.color = (0.05, 0.06, 0.09, 1)
            else:
                btn.background_color = (0.14, 0.17, 0.24, 1)
                btn.color = (0.9, 0.92, 0.96, 1)
        if tab_id == "projects":
            self.refresh_projects_list()

    # ================= EDITOR VIEW =================
    def _build_editor_view(self):
        layout = BoxLayout(orientation="vertical", spacing=6)

        top_bar = BoxLayout(size_hint_y=None, height=34, spacing=6)
        self.file_label = Label(
            text="",
            halign="left",
            valign="middle",
            color=(0.95, 0.78, 0.25, 1),
            bold=True,
            font_size="14sp",
        )
        self.file_label.bind(size=self.file_label.setter("text_size"))
        save_btn = Button(
            text="SAVE",
            size_hint_x=None,
            width=75,
            bold=True,
            background_normal="",
            background_color=(0.15, 0.45, 0.75, 1),
        )
        save_btn.bind(on_press=lambda *_: self.save_current_file(notify=True))
        top_bar.add_widget(self.file_label)
        top_bar.add_widget(save_btn)
        layout.add_widget(top_bar)

        sym_bar = BoxLayout(size_hint_y=None, height=36, spacing=3)
        for sym, ins in [("TAB", "    "), ("(", "("), (")", ")"), (":", ":"), ('"', '"'), ("=", "="), ("[", "["), ("]", "]"), ("#", "#")]:
            b = Button(
                text=sym,
                font_size="12sp",
                background_normal="",
                background_color=(0.16, 0.2, 0.28, 1),
            )
            b.bind(on_press=lambda _, s=ins: self.code_input.insert_text(s))
            sym_bar.add_widget(b)
        layout.add_widget(sym_bar)

        if HAS_CODEINPUT:
            self.code_input = CodeInput(
                lexer=PythonLexer(),
                size_hint_y=0.55,
                font_size="14sp",
                background_color=(0.09, 0.11, 0.16, 1),
                foreground_color=(0.94, 0.96, 1, 1),
            )
        else:
            self.code_input = TextInput(
                multiline=True,
                size_hint_y=0.55,
                font_size="14sp",
                background_color=(0.09, 0.11, 0.16, 1),
                foreground_color=(0.94, 0.96, 1, 1),
            )
        layout.add_widget(self.code_input)

        ctrl = BoxLayout(size_hint_y=None, height=46, spacing=8)
        self.run_btn = Button(
            text="RUN CODE",
            bold=True,
            background_normal="",
            background_color=(0.14, 0.76, 0.38, 1),
            color=(0.03, 0.15, 0.06, 1),
        )
        self.run_btn.bind(on_press=self.start_execution)

        clr_btn = Button(
            text="CLEAR",
            bold=True,
            size_hint_x=0.35,
            background_normal="",
            background_color=(0.2, 0.24, 0.32, 1),
        )
        clr_btn.bind(on_press=lambda *_: setattr(self.output_label, "text", ""))
        ctrl.add_widget(self.run_btn)
        ctrl.add_widget(clr_btn)
        layout.add_widget(ctrl)

        scroll = ScrollView(size_hint_y=0.35)
        self.output_label = Label(
            text="Ready...",
            size_hint_y=None,
            halign="left",
            valign="top",
            color=(0.82, 0.88, 0.95, 1),
            font_size="13sp",
            padding=(8, 8),
        )
        self.output_label.bind(
            width=lambda *_: setattr(self.output_label, "text_size", (self.output_label.width, None)),
            texture_size=lambda *_: setattr(self.output_label, "height", self.output_label.texture_size[1]),
        )
        scroll.add_widget(self.output_label)
        layout.add_widget(scroll)
        return layout

    def load_file(self, filename):
        self.current_file = filename
        path = os.path.join(self.projects_dir, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self.code_input.text = f.read()
        self.file_label.text = f"File: {filename}"

    def save_current_file(self, notify=False):
        path = os.path.join(self.projects_dir, self.current_file)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.code_input.text)
        if notify:
            self.output_label.color = (0.3, 0.88, 0.5, 1)
            self.output_label.text = f"Saved: {self.current_file}"

    def start_execution(self, _):
        self.save_current_file()
        self.run_btn.disabled = True
        self.run_btn.text = "RUNNING..."
        self.output_label.color = (0.95, 0.78, 0.2, 1)
        self.output_label.text = "Executing..."
        code = self.code_input.text

        if "launch_widget" in code:
            self._run_code_sync(code)
        else:
            threading.Thread(target=self._run_code_thread, args=(code,), daemon=True).start()

    def _make_exec_env(self):
        return {
            "__name__": "__main__",
            "__file__": os.path.join(self.projects_dir, self.current_file),
            "launch_widget": self.launch_game_widget,
            "STAGE": self.game_stage,
        }

    def _run_code_sync(self, code):
        start = time.time()
        buf = io.StringIO()
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = buf
        is_err = False
        try:
            exec(code, self._make_exec_env())
        except Exception:
            is_err = True
            traceback.print_exc()
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        elapsed = round(time.time() - start, 3)
        res = buf.getvalue() or f"Done in {elapsed}s (No text output)."
        self._finish_execution(res, is_err)

    def _run_code_thread(self, code):
        start = time.time()
        buf = io.StringIO()
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = buf
        is_err = False
        try:
            exec(code, self._make_exec_env())
        except Exception:
            is_err = True
            traceback.print_exc()
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        elapsed = round(time.time() - start, 3)
        res = buf.getvalue() or f"Done in {elapsed}s (No output)."
        Clock.schedule_once(lambda dt: self._finish_execution(res, is_err))

    def _finish_execution(self, text, is_err):
        self.output_label.color = (0.98, 0.42, 0.42, 1) if is_err else (0.3, 0.88, 0.5, 1)
        self.output_label.text = text
        self.run_btn.disabled = False
        self.run_btn.text = "RUN CODE"

    # ================= PROJECTS VIEW =================
    def _build_projects_view(self):
        layout = BoxLayout(orientation="vertical", spacing=8)

        new_box = BoxLayout(size_hint_y=None, height=44, spacing=6)
        self.new_file_input = TextInput(
            hint_text="new_project.py",
            multiline=False,
            background_color=(0.1, 0.13, 0.19, 1),
            foreground_color=(1, 1, 1, 1),
        )
        create_btn = Button(
            text="+ NEW",
            size_hint_x=None,
            width=95,
            bold=True,
            background_normal="",
            background_color=(0.14, 0.76, 0.38, 1),
            color=(0.03, 0.15, 0.06, 1),
        )
        create_btn.bind(on_press=self.create_new_project)
        new_box.add_widget(self.new_file_input)
        new_box.add_widget(create_btn)
        layout.add_widget(new_box)

        scroll = ScrollView()
        self.projects_list = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        self.projects_list.bind(minimum_height=self.projects_list.setter("height"))
        scroll.add_widget(self.projects_list)
        layout.add_widget(scroll)
        return layout

    def refresh_projects_list(self):
        self.projects_list.clear_widgets()
        files = sorted(os.listdir(self.projects_dir))
        for fname in files:
            row = BoxLayout(size_hint_y=None, height=48, spacing=6)
            open_btn = Button(
                text=f"  {fname}" + ("  [ACTIVE]" if fname == self.current_file else ""),
                halign="left",
                background_normal="",
                background_color=(0.14, 0.18, 0.26, 1),
                color=(0.95, 0.78, 0.25, 1) if fname == self.current_file else (0.9, 0.94, 1, 1),
            )
            open_btn.bind(size=open_btn.setter("text_size"))
            open_btn.bind(on_press=lambda _, f=fname: self.open_project(f))

            del_btn = Button(
                text="DEL",
                size_hint_x=None,
                width=65,
                bold=True,
                background_normal="",
                background_color=(0.65, 0.2, 0.22, 1),
            )
            del_btn.bind(on_press=lambda _, f=fname: self.delete_project(f))
            row.add_widget(open_btn)
            row.add_widget(del_btn)
            self.projects_list.add_widget(row)

    def create_new_project(self, _):
        name = self.new_file_input.text.strip()
        if not name:
            return
        if not name.endswith(".py"):
            name += ".py"
        path = os.path.join(self.projects_dir, name)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(f'# Project: {name}\nprint("Hello from {name}!")\n')
        self.new_file_input.text = ""
        self.open_project(name)

    def open_project(self, fname):
        self.save_current_file()
        self.load_file(fname)
        self.switch_tab("editor")

    def delete_project(self, fname):
        files = os.listdir(self.projects_dir)
        if len(files) <= 1:
            return
        path = os.path.join(self.projects_dir, fname)
        if os.path.exists(path):
            os.remove(path)
        if fname == self.current_file:
            self.load_file(sorted(os.listdir(self.projects_dir))[0])
        self.refresh_projects_list()

    # ================= GAME / GUI STAGE VIEW =================
    def _build_game_view(self):
        layout = BoxLayout(orientation="vertical", spacing=6)
        top = BoxLayout(size_hint_y=None, height=40, spacing=6)
        top.add_widget(Label(text="Live Game / GUI Stage", bold=True, color=(0.95, 0.78, 0.25, 1)))
        stop_btn = Button(
            text="STOP GAME",
            size_hint_x=None,
            width=110,
            bold=True,
            background_normal="",
            background_color=(0.75, 0.22, 0.22, 1),
        )
        stop_btn.bind(on_press=lambda *_: self.stop_game_widget())
        top.add_widget(stop_btn)
        layout.add_widget(top)

        self.game_stage = BoxLayout()
        self.game_stage.add_widget(
            Label(text="Run snake_game.py or bouncing_balls.py\nto see live games here!", halign="center")
        )
        layout.add_widget(self.game_stage)
        return layout

    def launch_game_widget(self, widget, on_stop=None):
        self.stop_game_widget(reset_msg=False)
        self.active_game_stop = on_stop
        self.game_stage.clear_widgets()
        self.game_stage.add_widget(widget)
        self.switch_tab("game")

    def stop_game_widget(self, reset_msg=True):
        if callable(self.active_game_stop):
            try:
                self.active_game_stop()
            except Exception:
                pass
        self.active_game_stop = None
        self.game_stage.clear_widgets()
        if reset_msg:
            self.game_stage.add_widget(Label(text="Game stopped.", halign="center"))

    # ================= TERMINAL & PIP VIEW =================
    def _build_terminal_view(self):
        layout = BoxLayout(orientation="vertical", spacing=6)

        scroll = ScrollView()
        self.term_output = Label(
            text="Python Pro Terminal\nCommands: pip install <pkg>, pip list, pip uninstall <pkg>, ls, python <file>, clear, help\nOr type any Python expression directly.\n",
            size_hint_y=None,
            halign="left",
            valign="top",
            color=(0.35, 0.92, 0.55, 1),
            font_size="13sp",
            padding=(8, 8),
        )
        self.term_output.bind(
            width=lambda *_: setattr(self.term_output, "text_size", (self.term_output.width, None)),
            texture_size=lambda *_: setattr(self.term_output, "height", self.term_output.texture_size[1]),
        )
        scroll.add_widget(self.term_output)
        layout.add_widget(scroll)

        cmd_row = BoxLayout(size_hint_y=None, height=44, spacing=6)
        self.term_input = TextInput(
            hint_text="pip install colorama",
            multiline=False,
            background_color=(0.09, 0.11, 0.16, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.term_input.bind(on_text_validate=self.run_terminal_cmd)
        send_btn = Button(
            text="RUN",
            size_hint_x=None,
            width=75,
            bold=True,
            background_normal="",
            background_color=(0.15, 0.55, 0.85, 1),
        )
        send_btn.bind(on_press=self.run_terminal_cmd)
        cmd_row.add_widget(self.term_input)
        cmd_row.add_widget(send_btn)
        layout.add_widget(cmd_row)
        return layout

    def term_print(self, msg):
        Clock.schedule_once(lambda dt: setattr(self.term_output, "text", self.term_output.text + "\n" + str(msg)))

    def run_terminal_cmd(self, _):
        cmd = self.term_input.text.strip()
        if not cmd:
            return
        self.term_input.text = ""
        self.term_print(f">>> {cmd}")

        parts = cmd.split()
        if cmd == "clear":
            self.term_output.text = ""
            return
        if cmd == "help":
            self.term_print(
                "Available commands:\n"
                "  pip install <pkg>   Install pure-Python package from PyPI\n"
                "  pip list            List installed user packages\n"
                "  pip uninstall <pkg> Remove a user package\n"
                "  ls                  List project files\n"
                "  python <file.py>    Run a project file\n"
                "  clear               Clear terminal"
            )
            return
        if cmd == "ls":
            self.term_print("\n".join(sorted(os.listdir(self.projects_dir))))
            return
        if len(parts) >= 2 and parts[0] == "python":
            fpath = os.path.join(self.projects_dir, parts[1])
            if os.path.exists(fpath):
                with open(fpath, "r", encoding="utf-8") as f:
                    code = f.read()
                threading.Thread(target=self._term_exec_python, args=(code,), daemon=True).start()
            else:
                self.term_print(f"File not found: {parts[1]}")
            return
        if parts[0] == "pip":
            threading.Thread(target=self._handle_pip, args=(parts[1:],), daemon=True).start()
            return

        threading.Thread(target=self._term_exec_python, args=(cmd,), daemon=True).start()

    def _term_exec_python(self, code):
        buf = io.StringIO()
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = buf
        try:
            try:
                val = eval(code, self.repl_globals)
                if val is not None:
                    print(repr(val))
            except SyntaxError:
                exec(code, self.repl_globals)
        except Exception:
            traceback.print_exc()
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        out = buf.getvalue().strip()
        if out:
            self.term_print(out)

    def _handle_pip(self, args):
        if not args:
            self.term_print("Usage: pip install <package> | pip list | pip uninstall <package>")
            return
        sub = args[0]
        if sub == "list":
            items = sorted(os.listdir(self.packages_dir))
            self.term_print("Installed in user site_packages:\n" + ("\n".join(items) if items else "(empty)"))
            return
        if sub == "uninstall" and len(args) >= 2:
            target = args[1].lower()
            removed = 0
            for item in os.listdir(self.packages_dir):
                if item.lower().startswith(target):
                    full = os.path.join(self.packages_dir, item)
                    if os.path.isdir(full):
                        shutil.rmtree(full)
                    else:
                        os.remove(full)
                    removed += 1
            self.term_print(f"Removed {removed} item(s) matching '{target}'." if removed else f"Package '{target}' not found.")
            return
        if sub == "install" and len(args) >= 2:
            pkg = args[1]
            self.term_print(f"Fetching {pkg} from PyPI...")
            try:
                url = f"https://pypi.org/pypi/{pkg}/json"
                with urllib.request.urlopen(url, timeout=15) as resp:
                    meta = json.loads(resp.read().decode("utf-8"))
                urls = meta.get("urls", [])
                wheel_url = None
                for u in urls:
                    fn = u.get("filename", "")
                    if fn.endswith("py3-none-any.whl") or fn.endswith("py2.py3-none-any.whl"):
                        wheel_url = u["url"]
                        break
                if not wheel_url:
                    self.term_print(
                        f"Note: '{pkg}' has no pure-Python wheel (it likely uses compiled C/C++ extensions).\n"
                        "To use C-extension packages on Android, add them to 'requirements' in buildozer.spec and rebuild."
                    )
                    return
                tmp_whl = os.path.join(self.base_dir, f"{pkg}.whl")
                self.term_print("Downloading wheel...")
                urllib.request.urlretrieve(wheel_url, tmp_whl)
                with zipfile.ZipFile(tmp_whl, "r") as zf:
                    zf.extractall(self.packages_dir)
                os.remove(tmp_whl)
                self.term_print(f"Successfully installed {pkg}! You can now 'import {pkg}'.")
            except Exception as e:
                self.term_print(f"Install failed: {e}")


if __name__ == "__main__":
    PythonProIDE().run()
