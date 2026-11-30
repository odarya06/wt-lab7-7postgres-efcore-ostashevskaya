#!/usr/bin/env python3
"""Снимок окна Visual Studio Code после выполнения команды в интегрированном терминале.

Использование:
    python3 docs/tools/vscode-shot.py <имя.png> <команда> [задержка_сек]
    python3 docs/tools/vscode-shot.py <имя.png> --file <путь> [строка]

В первом варианте окно Visual Studio Code выводится на передний план, фокус
устанавливается кликом в область терминала, терминал очищается (Cmd+K),
вводится команда, выполняется ожидание, после чего снимается окно редактора.

Во втором варианте файл открывается в редакторе (с переходом к строке,
если указана) и снимается окно редактора.
"""
import os
import subprocess
import sys
import time

import Quartz

SHOTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "screenshots"
)

# Точка клика по панели интегрированного терминала (глобальные координаты).
TERMINAL_CLICK = (900, 400)

CODE_BIN = "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"

# Состояние панели инстегрированного терминала ("open"/"closed"), которое
# скрипт ведёт сам: Cmd+J переключает панель, поэтому перед каждой операцией
# панель приводится к нужному состоянию.
PANEL_STATE_FILE = "/tmp/vscode-shot-panel-state.txt"


def panel_state() -> str:
    try:
        with open(PANEL_STATE_FILE) as handle:
            state = handle.read().strip()
        if state in ("open", "closed"):
            return state
    except OSError:
        pass
    return "open"


def set_panel_state(state: str) -> None:
    with open(PANEL_STATE_FILE, "w") as handle:
        handle.write(state)


def ensure_panel(state: str) -> None:
    """Приводит панель терминала к состоянию open/closed (Cmd+J — переключатель)."""
    if panel_state() == state:
        return
    # Отмена незавершённой сочетанной последовательности (chord), если она есть.
    applescript('tell application "System Events" to key code 53')
    time.sleep(0.4)
    # Cmd+J — View: Toggle Panel (key code 38 = J).
    applescript('tell application "System Events" to key code 38 using {command down}')
    time.sleep(1.2)
    set_panel_state(state)


def applescript(script: str) -> None:
    subprocess.run(["osascript", "-e", script], check=True, capture_output=True)


def key_event(code: int, flags: int = 0) -> None:
    """Нажатие физической клавиши по key code (не зависит от раскладки)."""
    source = Quartz.CGEventSourceCreate(Quartz.kCGEventSourceStateCombinedSessionState)
    for is_down in (True, False):
        event = Quartz.CGEventCreateKeyboardEvent(source, code, is_down)
        if flags:
            Quartz.CGEventSetFlags(event, flags)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
        time.sleep(0.04)


def current_layout() -> str:
    result = subprocess.run(
        ["defaults", "read", os.path.expanduser(
            "~/Library/Preferences/com.apple.HIToolbox.plist"),
         "AppleCurrentKeyboardLayoutInputSourceID"],
        capture_output=True, text=True, check=False,
    )
    return result.stdout.strip()


def ensure_english_layout() -> None:
    """Переключает раскладку на английскую (нужна для посимвольного ввода)."""
    for _ in range(3):
        if current_layout().endswith("ABC"):
            return
        key_event(49, Quartz.kCGEventFlagMaskControl)  # Ctrl+Space
        time.sleep(1.0)


# Раскладка US: символ -> (key code, нужен ли Shift).
KEYCODES = {
    "a": (0, 0), "s": (1, 0), "d": (2, 0), "f": (3, 0), "h": (4, 0),
    "g": (5, 0), "z": (6, 0), "x": (7, 0), "c": (8, 0), "v": (9, 0),
    "b": (11, 0), "q": (12, 0), "w": (13, 0), "e": (14, 0), "r": (15, 0),
    "y": (16, 0), "t": (17, 0), "1": (18, 0), "2": (19, 0), "3": (20, 0),
    "4": (21, 0), "6": (22, 0), "5": (23, 0), "=": (24, 0), "9": (25, 0),
    "7": (26, 0), "-": (27, 0), "8": (28, 0), "0": (29, 0), "]": (30, 0),
    "o": (31, 0), "u": (32, 0), "[": (33, 0), "i": (34, 0), "p": (35, 0),
    "l": (37, 0), "j": (38, 0), "'": (39, 0), "k": (40, 0), ";": (41, 0),
    "\\": (42, 0), ",": (43, 0), "/": (44, 0), "n": (45, 0), "m": (46, 0),
    ".": (47, 0), " ": (49, 0), "`": (50, 0),
    "~": (50, 1), "!": (18, 1), "@": (19, 1), "#": (20, 1), "$": (21, 1),
    "%": (23, 1), "^": (22, 1), "&": (26, 1), "*": (28, 1), "(": (25, 1),
    ")": (29, 1), "_": (27, 1), "+": (24, 1), "{": (33, 1), "}": (30, 1),
    "|": (42, 1), ":": (41, 1), '"': (39, 1), "<": (43, 1), ">": (47, 1),
    "?": (44, 1),
    "\n": (36, 0), "\t": (48, 0),
}


def type_text(text: str) -> bool:
    """Вводит ASCII-текст посимвольно. Возвращает False, если есть неподдерживаемые символы."""
    for ch in text:
        if ch.isalpha() and ch.isupper():
            code, _ = KEYCODES[ch.lower()]
            key_event(code, Quartz.kCGEventFlagMaskShift)
            continue
        if ch not in KEYCODES:
            return False
        code, shift = KEYCODES[ch]
        key_event(code, Quartz.kCGEventFlagMaskShift if shift else 0)
    return True


def vs_window_id() -> int:
    opts = Quartz.kCGWindowListOptionOnScreenOnly | Quartz.kCGWindowListExcludeDesktopElements
    for _ in range(20):
        windows = Quartz.CGWindowListCopyWindowInfo(opts, Quartz.kCGNullWindowID) or []
        for window in windows:
            owner = str(window.get("kCGWindowOwnerName") or "")
            if owner in ("Visual Studio Code", "Code") and window.get("kCGWindowName"):
                return int(window["kCGWindowNumber"])
        time.sleep(0.3)
    raise SystemExit("Окно Visual Studio Code не найдено")


def click(point) -> None:
    for event_type in (Quartz.kCGEventLeftMouseDown, Quartz.kCGEventLeftMouseUp):
        event = Quartz.CGEventCreateMouseEvent(
            None, event_type, point, Quartz.kCGMouseButtonLeft
        )
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
        time.sleep(0.08)


def capture(name: str) -> str:
    """Снимает окно Visual Studio Code и возвращает путь к файлу."""
    window_id = vs_window_id()
    os.makedirs(SHOTS_DIR, exist_ok=True)
    path = os.path.join(SHOTS_DIR, name)
    subprocess.run(["screencapture", "-x", "-o", "-l", str(window_id), path], check=True)
    return path


def shot_file(name: str, file_path: str, line: str = "") -> str:
    """Открывает файл в редакторе (с закрытой панелью терминала) и снимает окно."""
    applescript('tell application "Visual Studio Code" to activate')
    time.sleep(1.0)

    ensure_panel("closed")

    target = file_path if not line else f"{file_path}:{line}"
    subprocess.run([CODE_BIN, "-g", target], check=False)
    time.sleep(2.5)

    applescript('tell application "Visual Studio Code" to activate')
    time.sleep(0.8)
    return capture(name)


def shot_command(name: str, command: str, delay: float) -> str:
    """Выполняет команду в интегрированном терминале и снимает окно."""
    applescript('tell application "Visual Studio Code" to activate')
    time.sleep(1.0)

    ensure_panel("open")

    # Фокус в интегрированный терминал.
    click(TERMINAL_CLICK)
    time.sleep(0.9)
    # Сброс возможного выделения мышью и незавершённых chord-последовательностей.
    key_event(53)
    time.sleep(0.3)
    click(TERMINAL_CLICK)
    time.sleep(0.6)

    # Очистка терминала (Cmd+K, key code 40 = K).
    key_event(40, Quartz.kCGEventFlagMaskCommand)
    time.sleep(0.6)

    # Ввод команды: ASCII печатается посимвольно (не зависит от bracketed paste),
    # команды с кириллицей вставляются из буфера обмена.
    if all(ord(ch) < 128 for ch in command):
        ensure_english_layout()
        type_text(command)
    else:
        ensure_english_layout()
        subprocess.run(["pbcopy"], input=command.encode(), check=True)
        key_event(9, Quartz.kCGEventFlagMaskCommand)
        time.sleep(1.0)
    time.sleep(0.4)
    key_event(36)

    time.sleep(delay)

    applescript('tell application "Visual Studio Code" to activate')
    time.sleep(0.5)
    return capture(name)


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)

    name = sys.argv[1]

    if sys.argv[2] == "--file":
        if len(sys.argv) < 4:
            raise SystemExit(__doc__)
        path = shot_file(name, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
    else:
        command = sys.argv[2]
        delay = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
        path = shot_command(name, command, delay)

    print(path)


if __name__ == "__main__":
    main()
