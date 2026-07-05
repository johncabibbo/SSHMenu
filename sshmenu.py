#!/opt/homebrew/opt/python@3.12/libexec/bin/python3
# =============================================================================
# Filename: sshmenu.py
# Project: SSH Menu
# Version: 2.2
# Last Modified Date: 2026-05-02
# Category: Menu
# OS: Mac
# Maintainer: Cloud Box 9 Inc.
# -----------------------------------------------------------------------------
# Description:
#   Quick access to commonly used SSH commands.
#
#   Features:
#     • JSON-based server configuration (sshmenuConfig.json)
#     • Priority-sorted menu display
#     • Up/down arrow navigation with highlighted selection
#     • Direct execution with command line argument
#     • Interactive menu with CB9Lib styled display
#     • Edit config file from menu
#     • Reboot server via [Shift+N] (sends sudo reboot over SSH)
#
# Usage:
#   ./sshmenu.py           # Interactive menu
#   ./sshmenu.py 1         # Direct connect to server #1
#
# Notes:
#   • Configuration stored in sshmenuConfig.json
#   • Uses CB9Lib for consistent Cloud Box 9 styling
#   • Reboot command auto-derived from connect command if reboot_command
#     is not specified in the config (appends "sudo reboot" to the SSH command)
# -----------------------------------------------------------------------------
# Revision History:
# -----------------------------------------------------------------------------
# v2.2 (2026-05-02)
#   • Added up/down arrow navigation with highlighted selection row
#   • Replaced buffered input with hybrid input (arrows instant, text waits Enter)
#   • Enter on highlighted row connects; number keys still jump directly
#   • Updated footer legend to show [↑↓] Navigate
# -----------------------------------------------------------------------------
# v2.1 (2026-05-02)
#   • Added reboot option: [Shift+1-9] sends sudo reboot to each server
#   • Auto-derives reboot command from connect command if reboot_command not
#     specified in config; supports explicit reboot_command per server entry
#   • Updated footer to CB9 standard (= separators + copyright line)
#   • Replaced custom show_exit() with CB9Lib exit_screen()
#   • Fixed sys.path.insert to expand ~ correctly
# -----------------------------------------------------------------------------
# v2.0 (2026-01-30)
#   • Converted from Bash to Python
#   • Integrated CB9Lib library for styling
#   • Converted CSV config to JSON format
#   • Added ESC key support for exit
# -----------------------------------------------------------------------------
# v1.03 (2026-01-14)
#   • Lines of - and = now extend to full terminal width
#   • Dynamic width resampling on every screen clear
# -----------------------------------------------------------------------------
# v1.02 (2026-01-14)
#   • Added [E] Edit option to edit config file from menu
#   • Config reloads automatically after editing
# -----------------------------------------------------------------------------
# v1.01 (2026-01-14)
#   • Added standard Cloud Box 9 header and footer styling
#   • Added ANSI color support
# -----------------------------------------------------------------------------
# v1.0 (2025-09-30)
#   • Initial release
# =============================================================================

import os
import sys
import subprocess
import shutil
import termios
import tty
import fcntl

# Add CB9Lib to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # bundled CB9Lib (self-contained)

from CB9Lib import *

# -----------------------------------------------------------------------------
# Global Constants
# -----------------------------------------------------------------------------
SCRIPT_NAME  = "SSH Menu"
VERSION      = "v2.2"
SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE  = os.path.join(SCRIPT_DIR, "sshmenuConfig.json")

# Shift+1–9 on a US keyboard
SHIFT_DIGITS = {'!': 1, '@': 2, '#': 3, '$': 4, '%': 5,
                '^': 6, '&': 7, '*': 8, '(': 9}

# -----------------------------------------------------------------------------
# Raw Key Input (hybrid: arrows/ESC/Enter instant; text waits for Enter)
# -----------------------------------------------------------------------------
def _get_key():
    """Read one keypress; decode arrow-key escape sequences."""
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            old_flags = fcntl.fcntl(fd, fcntl.F_GETFL)
            fcntl.fcntl(fd, fcntl.F_SETFL, old_flags | os.O_NONBLOCK)
            try:
                n1 = sys.stdin.read(1)
                if n1 == "[":
                    n2 = sys.stdin.read(1)
                    ch = f"\x1b[{n2}"
                else:
                    ch += n1
            except IOError:
                pass
            finally:
                fcntl.fcntl(fd, fcntl.F_SETFL, old_flags)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def get_input_hybrid(prompt="Option: "):
    """
    Hybrid input: arrows/ESC/Enter respond instantly; all other keys
    accumulate in a buffer and submit on Enter.

    Returns 'UP', 'DOWN', 'ESC', '' (bare Enter), or a text string.
    """
    print(f"{BOLD}{WHITE}{prompt}{RESET}", end="", flush=True)
    buf = ""
    while True:
        ch = _get_key()
        if   ch == "\x1b[A":                 print(); return "UP"
        elif ch == "\x1b[B":                 print(); return "DOWN"
        elif ch == "\x1b":                   print(); return "ESC"
        elif ch in ("\r", "\n"):             print(); return buf.strip()
        elif ch in ("\x7f", "\x08"):         # backspace
            if buf:
                buf = buf[:-1]
                print("\b \b", end="", flush=True)
        elif ch == "\x03":                   print(); raise KeyboardInterrupt
        elif ch.isprintable():
            buf += ch
            print(ch, end="", flush=True)


# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
def load_servers():
    config = load_json_config(CONFIG_FILE)
    if not config or 'servers' not in config:
        return []
    return sorted(config['servers'], key=lambda x: x.get('priority', 999))


def get_reboot_command(server):
    if server.get('reboot_command'):
        return server['reboot_command']
    cmd = server.get('command', '')
    return (cmd + ' "sudo reboot"') if cmd else ''


def edit_config():
    editors = ['code', 'subl', 'open -e', 'nano']
    for editor in editors:
        try:
            if editor == 'open -e':
                subprocess.run(['open', '-e', CONFIG_FILE])
                print(color_text("Opening config in TextEdit...", fg=GREEN))
                return True
            elif shutil.which(editor.split()[0]):
                subprocess.run([editor, CONFIG_FILE])
                print(color_text(f"Opening config in {editor}...", fg=GREEN))
                return True
        except Exception:
            continue
    print(color_text("No suitable editor found.", fg=RED))
    return False


# -----------------------------------------------------------------------------
# Display
# -----------------------------------------------------------------------------
def show_header(subtitle=""):
    header(SCRIPT_NAME, VERSION, subtitle)


def show_menu(servers, selected_idx):
    """Render server list; highlight the currently selected row."""
    print()
    for i, server in enumerate(servers):
        name = server.get('name', 'Unknown')
        num  = color_text(f"{i+1:2d})", fg=BRIGHT_YELLOW)
        if i == selected_idx:
            marker = color_text("►", fg=CYAN, style=BOLD)
            label  = color_text(f" {name}", fg=CYAN, style=BOLD)
        else:
            marker = " "
            label  = f" {name}"
        print(f" {marker} {num}{label}")
    print()


def show_footer():
    width = shutil.get_terminal_size().columns
    print("=" * width)
    print(color_text(
        " [↑↓] Navigate  [Enter] Connect  [Shift+1-9] Reboot  [E] Edit  [H] Help  [Q/ESC] Quit",
        fg=BRIGHT_YELLOW
    ))
    print("=" * width)
    print(color_text(
        " Copyright © 2026 Cloud Box 9 Inc. All rights reserved.",
        fg=DIM
    ))


def show_connecting(server_name, command):
    clear_screen()
    width = shutil.get_terminal_size().columns
    print("=" * width)
    print(f" {BOLD}{CYAN}Connecting:{RESET} {server_name}")
    print("=" * width)
    print()
    print(color_text(f"Command: {command}", fg=DIM))
    print()


def show_help():
    clear_screen()
    show_header("Help")
    print()
    print(color_text(" SSH Menu — Quick SSH Connection Manager", fg=CYAN, style=BOLD))
    print()
    print(color_text(" Navigation:", fg=BRIGHT_YELLOW))
    print("   [↑] / [↓]   Move selection up / down")
    print("   [Enter]      Connect to highlighted server")
    print("   [1-9]        Jump directly to server by number and connect")
    print("   [Shift+1-9]  Reboot server by number  (! @ # $ % ^ & * ()")
    print("   [E]          Edit configuration file")
    print("   [H]          Show this help")
    print("   [Q] / [ESC]  Quit")
    print()
    print(color_text(" Usage:", fg=BRIGHT_YELLOW))
    print("   ./sshmenu.py           Interactive menu")
    print("   ./sshmenu.py 1         Direct connect to server #1")
    print()
    print(color_text(" Config:", fg=BRIGHT_YELLOW))
    print(f"   File: {CONFIG_FILE}")
    print("   Fields: priority, name, command, reboot_command (optional)")
    print("   If reboot_command is omitted, 'sudo reboot' is appended to command.")
    print()
    pause("Press Enter to return to menu...")


# -----------------------------------------------------------------------------
# Actions
# -----------------------------------------------------------------------------
def connect_to_server(server):
    name    = server.get('name', 'Unknown')
    command = server.get('command', '')
    if not command:
        print(color_text("Error: No command specified for this server.", fg=RED))
        pause()
        return
    show_connecting(name, command)
    os.execvp('bash', ['bash', '-c', command])


def reboot_server(server):
    name = server.get('name', 'Unknown')
    cmd  = get_reboot_command(server)
    if not cmd:
        print(color_text(f"Error: No reboot command available for {name}.", fg=RED))
        pause()
        return

    clear_screen()
    width = shutil.get_terminal_size().columns
    print("=" * width)
    print(f" {BOLD}{RED}Reboot:{RESET} {name}")
    print("=" * width)
    print()
    print(color_text(f" Command: {cmd}", fg=DIM))
    print()

    if not confirm(f" Reboot {name}? This will restart the server.", default=False):
        print(color_text(" Reboot cancelled.", fg=YELLOW))
        pause()
        return

    print()
    print(color_text(f" Sending reboot command to {name}...", fg=CYAN))
    print()
    try:
        subprocess.run(['bash', '-c', cmd], timeout=30)
    except subprocess.TimeoutExpired:
        pass  # expected — server goes offline mid-connection
    except Exception as e:
        print(color_text(f" Error: {e}", fg=RED))

    print()
    print(color_text(f" Reboot command sent to {name}.", fg=GREEN))
    pause()


def direct_connect(servers, index):
    idx = index - 1
    if 0 <= idx < len(servers):
        connect_to_server(servers[idx])
    else:
        print(color_text("Invalid selection.", fg=RED))
        sys.exit(2)


# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
def main():
    scriptStart(SCRIPT_NAME)

    if not file_exists(CONFIG_FILE):
        print(color_text(f"Config file not found: {CONFIG_FILE}", fg=RED, style=BOLD))
        sys.exit(1)

    servers = load_servers()
    if not servers:
        print(color_text("No servers found in configuration.", fg=RED, style=BOLD))
        sys.exit(1)

    # Direct connection via CLI argument
    if len(sys.argv) >= 2:
        try:
            direct_connect(servers, int(sys.argv[1]))
            return
        except ValueError:
            print(color_text("Invalid argument. Use a number to select a server.", fg=RED))
            sys.exit(2)

    selected_idx = 0

    # Interactive menu loop
    while True:
        show_header()
        show_menu(servers, selected_idx)
        show_footer()

        try:
            choice = get_input_hybrid()
        except KeyboardInterrupt:
            choice = 'q'

        # Arrow navigation
        if choice == "UP":
            selected_idx = (selected_idx - 1) % len(servers)
            continue
        if choice == "DOWN":
            selected_idx = (selected_idx + 1) % len(servers)
            continue

        # ESC / bare Enter → quit or connect
        if choice == "ESC" or choice.lower() == 'q':
            exit_screen(SCRIPT_NAME, VERSION)
            scriptEnd(SCRIPT_NAME)
            sys.exit(0)

        # Bare Enter → connect to highlighted server
        if choice == '':
            connect_to_server(servers[selected_idx])
            continue

        if choice.lower() == 'e':
            edit_config()
            pause("Press Enter to reload configuration...")
            servers = load_servers()
            selected_idx = min(selected_idx, max(0, len(servers) - 1))
            continue

        if choice.lower() == 'h':
            show_help()
            continue

        # [Shift+1-9] — reboot
        if choice in SHIFT_DIGITS:
            idx = SHIFT_DIGITS[choice] - 1
            if 0 <= idx < len(servers):
                reboot_server(servers[idx])
            else:
                print(color_text("Invalid choice.", fg=RED))
                pause()
            continue

        # [1-9] — jump and connect
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(servers):
                selected_idx = idx
                connect_to_server(servers[idx])
            else:
                print(color_text("Invalid choice.", fg=RED))
                pause()
            continue

        print(color_text("Use ↑↓ to navigate, Enter to connect, or Q to quit.", fg=RED))
        pause()


if __name__ == "__main__":
    main()
