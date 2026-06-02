import os
import platform
import shlex
import shutil
import subprocess
from pathlib import Path


def current_platform():
    return platform.system().lower()


def is_windows():
    return current_platform() == "windows"


def is_linux():
    return current_platform() == "linux"


def is_macos():
    return current_platform() == "darwin"


def launch_path(path):
    if is_windows():
        os.startfile(str(path))
        return True
    if is_macos():
        subprocess.Popen(["open", str(path)])
        return True
    opener = shutil.which("xdg-open")
    if opener:
        subprocess.Popen([opener, str(path)])
        return True
    return False


def launch_command(command):
    if not command:
        return False
    if isinstance(command, str):
        args = shlex.split(command)
    else:
        args = [str(item) for item in command]
    if not args:
        return False
    executable = shutil.which(args[0]) or args[0]
    subprocess.Popen([executable, *args[1:]])
    return True


def open_terminal():
    if is_windows():
        os.startfile("cmd.exe")
        return "Command Prompt açılıyor."
    if is_macos():
        subprocess.Popen(["open", "-a", "Terminal"])
        return "Terminal açılıyor."
    for candidate in ["x-terminal-emulator", "gnome-terminal", "konsole", "xfce4-terminal", "xterm"]:
        terminal = shutil.which(candidate)
        if terminal:
            subprocess.Popen([terminal])
            return "Terminal açılıyor."
    return "Bu sistemde güvenli bir terminal uygulaması bulamadım."


def safe_exists(path):
    try:
        return Path(path).exists()
    except OSError:
        return False
