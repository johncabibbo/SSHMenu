# Menu SSH

Interactive SSH server menu and connection manager.

## Project Information

- **Version:** Latest
- **Category:** SSH Management Tool
- **OS:** Mac/Linux
- **Maintainer:** Cloud Box 9 Inc.

## Description

Menu SSH provides an interactive menu interface for managing and connecting to SSH servers. Store server configurations, quickly connect with saved credentials, and manage multiple server profiles.

## Features

- **Server Profile Management** - Save and organize SSH connection details
- **Quick Connect** - Single-keypress server selection
- **Credential Storage** - Securely store connection information
- **SSH Key Support** - Use SSH keys or passwords
- **Custom Commands** - Execute commands on connection
- **Connection History** - Track SSH sessions
- **Port Forwarding** - Configure tunnels and forwarding

## Scripts

### menussh.sh
Main SSH menu and connection manager.

**Usage:**
```bash
./menussh.sh
```

**Interactive Menu:**
- Displays numbered list of server profiles
- Select server to connect
- Edit profiles
- Add new servers
- Remove servers
- Quit

## Requirements

- SSH client (ssh command)
- Bash shell
- Configuration file (menussh.conf or servers.json)

## Server Profile Configuration

Each profile stores:
- Server hostname/IP
- Port number (default: 22)
- Username
- Authentication method (password/key)
- SSH key path
- Custom connection options
- Description/notes

## Connection Methods

### Password Authentication
```
User: john
Host: example.com
Port: 22
Auth: Password
```

### SSH Key Authentication
```
User: admin
Host: server.example.com
Port: 2222
Auth: Key
Key Path: ~/.ssh/id_rsa
```

## Port Forwarding

Configure local and remote port forwarding:
```
Local: 8080:localhost:80
Remote: 3306:database.internal:3306
```

## Usage Examples

### Quick Connect
```bash
./menussh.sh
# Select server number
# Automatically connects with saved credentials
```

### Add New Server
```bash
./menussh.sh --add
# Follow prompts to add server details
```

### Edit Server
```bash
./menussh.sh --edit [profile_name]
# Update server configuration
```

## Configuration File

Servers stored in JSON format:
```json
{
  "servers": [
    {
      "name": "Production Server",
      "host": "prod.example.com",
      "port": 22,
      "user": "admin",
      "auth_method": "key",
      "key_path": "~/.ssh/prod_key"
    }
  ]
}
```

## Security Notes

- SSH keys recommended over passwords
- Use ssh-agent for key management
- Restrict config file permissions (chmod 600)
- Never commit credentials to version control

## Copyright

Copyright © 2025 Cloud Box 9 Inc. All rights reserved.
