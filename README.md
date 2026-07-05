# SSH Menu

**A quick-connect menu for your SSH servers — pick one and you're in.**

`sshmenu.py` turns a JSON list of servers into a fast, arrow-key menu. Highlight a server and press Enter to connect, or jump straight to one by number from the command line. It can also reboot a server over SSH. CB9Lib is bundled for the styled UI.

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Requirements](#requirements)
4. [Installation](#installation)
5. [Alias Setup — Run From Anywhere](#alias-setup--run-from-anywhere)
6. [Configuration](#configuration)
7. [Usage & Examples](#usage--examples)
8. [Troubleshooting](#troubleshooting)
9. [License / Copyright](#license--copyright)

---

## Overview

Stop retyping `ssh -i ~/keys/whatever.pem user@host`. Define each server once, ordered by priority, and connect from a tidy menu — or with a single argument like `sshmenu 1`.

---

## Features

- **JSON server list** — priority-sorted, named entries.
- **Arrow-key navigation** — ↑/↓ to highlight, Enter to connect.
- **Direct connect** — `sshmenu <n>` connects to server #n immediately.
- **Reboot over SSH** — `[Shift+1-9]` sends `sudo reboot` (auto-derived from the connect command if `reboot_command` is omitted).
- **Edit config from the menu**, plus CB9-styled display.

---

## Requirements

| Requirement | Notes |
|-------------|-------|
| **macOS / Linux** | Unix terminal + an `ssh` client. |
| **Python 3.10+** | CB9Lib is **bundled** — no separate install. |
| **OpenSSH client** | `ssh` on your `PATH`; keys configured for your servers. |

---

## Installation

```bash
git clone <REPOSITORY_URL> SSHMenu
cd SSHMenu
python3 sshmenu.py
```

---

## Alias Setup — Run From Anywhere

Launch from any directory by typing `sshmenu`.

### macOS / Linux (zsh or bash)

Add to `~/.zshrc` or `~/.bashrc`:

```bash
alias sshmenu='python3 ~/path/to/SSHMenu/sshmenu.py'
```

Reload and run:

```bash
source ~/.zshrc
sshmenu
```

**Alternative — symlink onto your `PATH`:**

```bash
chmod +x ~/path/to/SSHMenu/sshmenu.py
ln -s ~/path/to/SSHMenu/sshmenu.py /usr/local/bin/sshmenu
```

> **Windows:** not supported natively — use **WSL** (which provides `ssh` and a Unix terminal).

---

## Configuration

Edit **`sshmenuConfig.json`** (ships as a sanitized sample — replace the placeholder hosts, users, and key paths):

```json
{
  "servers": [
    {
      "priority": 10,
      "name": "Example Server 1",
      "command": "ssh -i '~/path/to/your-key.pem' youruser@YOUR_SERVER_IP",
      "reboot_command": "ssh -i '~/path/to/your-key.pem' youruser@YOUR_SERVER_IP \"sudo reboot\""
    },
    {
      "priority": 20,
      "name": "Example Server 2",
      "command": "ssh youruser@YOUR_SERVER_HOST"
    }
  ]
}
```

| Key | Description |
|-----|-------------|
| `priority` | Menu order (unique per server). |
| `name` | Label shown in the menu. |
| `command` | Full `ssh` command to run (use `-i` to point at a private key). |
| `reboot_command` | Optional; if omitted, `sudo reboot` is appended to `command`. |

> **Never commit real hosts/keys.** Keep your populated config out of version control.

---

## Usage & Examples

```bash
python3 sshmenu.py       # interactive menu
python3 sshmenu.py 1     # connect directly to server #1
```

In the menu: `[↑↓]` navigate · `[Enter]` connect · number keys jump directly · `[Shift+1-9]` reboot · `[E]` edit config · `[Q/Esc]` quit.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| "Permission denied (publickey)" | Check the `-i` key path and that the key is authorized on the server. |
| Server missing from menu | Add it to `servers` with a unique `priority`. |
| Reboot does nothing | Ensure your user has passwordless `sudo reboot`, or set an explicit `reboot_command`. |

---

## License / Copyright

---
**Version:** 2.2
**Author:** Cloud Box 9 Inc.
**Maintainer / Owner:** Cloud Box 9 Inc.
**Last Updated:** Jul 5, 2026

Copyright © 2026 Cloud Box 9 Inc. All rights reserved.
