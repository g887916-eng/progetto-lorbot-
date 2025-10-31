# Overview

This is a Discord bot built using Python and the discord.py library. The bot implements a comprehensive moderation and staff management system with automated role creation, slash commands, and a complete warning/mute/ticket system. It's designed to help Discord server administrators manage staff roles, moderate users, and handle community reports efficiently.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
- **Technology**: discord.py library (commands.Bot framework)
- **Command System**: Hybrid approach using both traditional prefix commands (!) and modern slash commands (app_commands)
- **Rationale**: Slash commands provide better user experience with auto-completion and validation, while prefix commands offer backward compatibility

## Permission Model
- **Approach**: Role-based access control with hierarchical staff roles
- **Design**: Automated role creation on guild join with predefined permission sets
- **Key Roles**: Owner (full permissions) and Major Admin (administrative permissions)
- **Rationale**: Standardizes staff structure across servers and ensures consistent permission management

## Bot Intents Configuration
- **Required Intents**: 
  - `message_content`: Enables reading message content for prefix commands
  - `members`: Allows tracking and managing server members
  - `guilds`: Provides server-level event handling
- **Rationale**: These intents enable core functionality for moderation and staff management while respecting Discord's privacy model

## Event-Driven Architecture
- **Key Events**:
  - `on_ready`: Bot initialization and slash command synchronization
  - `on_guild_join`: Automatic staff role provisioning
- **Design Pattern**: Event handlers manage lifecycle and server-specific setup
- **Rationale**: Ensures bot is properly configured in each server it joins without manual intervention

## Configuration Management
- **Approach**: Environment variables for sensitive data (bot token)
- **Storage**: Secrets panel for TOKEN storage
- **Rationale**: Separates credentials from code for security and deployment flexibility

# External Dependencies

## Discord API
- **Library**: discord.py (discordpy)
- **Purpose**: Primary interface for Discord bot functionality
- **Documentation**: https://discordpy.readthedocs.io/
- **Features Used**: Bot commands, slash commands, permissions, role management, event handling

## Python Runtime
- **Version**: Python 3.x (compatible with discord.py stable release)
- **Standard Libraries**: os, datetime, re, json, asyncio
- **Purpose**: Core language features for async operations, data processing, and environment management

## Discord Bot Account
- **Requirement**: Bot token from Discord Developer Portal
- **Setup**: Requires following Discord's bot account creation process
- **Configuration**: Token stored as environment variable `TOKEN`

# Recent Changes

## October 30, 2025 - Complete Moderation System
- Added comprehensive user warning system with `/warn` and `/unwarn` commands
- Implemented mute system with `/mute` and `/unmute` using "Mutato" role
- Created ticket system with `/ticket` for user reports and appeals
- Added `/closeticket` for staff to manage ticket channels
- All warn data persisted in `user_warns.json`
- Staff strike system with automatic demotion at 3 strikes
- Ban command with temporary/permanent duration support

# Features

## Staff Management
### Automated Role Creation
When the bot joins a server, it automatically creates these staff roles:
1. **Trial** (Green) - Entry-level staff, basic moderation
2. **Helper** (Light Green) - Handles moderation, timeout up to 1d
3. **Mod** (Light Blue) - Ban/kick permissions, event organization with supervision
4. **Head Mod** (Blue) - Independent event organization, full mod powers
5. **Admin** (Orange) - Server management, event organization, provini
6. **Major Admin** (Dark Orange) - Administrator permissions, staff meeting organization
7. **Owner** (Red) - Full permissions

### Staff Strike System (`/strike`)
- Only Owner and Major Admin can issue strikes
- Tracks strikes per staffer in `staff_strikes.json`
- Automatic demotion after 3 strikes
- Strike counter resets after demotion
- Selects highest staff role for accurate demotion

## User Moderation
### Warning System
- `/warn` - Issue warnings to users (Helper+)
- `/unwarn` - Remove one or all warns (Mod+)
- Persistent warn tracking in `user_warns.json`
- DM notifications for warn actions

### Mute System
- `/mute` - Assign "Mutato" role to restrict user access (Helper+)
- `/unmute` - Remove mute role (Helper+)
- Muted users can only access unmute/unwarn channels
- DM notifications for mute actions

### Ban System
- `/ban` - Ban users with duration support (staff with ban permissions)
- Supports temporary bans (1h, 30m, 7d, etc.) and permanent bans
- DM notification to banned user
- Tracks duration (manual unban required for temporary bans)

## Ticket System
### Ticket Creation (`/ticket`)
Available to all users with ticket type options:
- **Segnalazione Utente** - Report problematic users
- **Richiesta Unwarn** - Appeal warn removal
- **Richiesta Unmute** - Appeal mute removal
- **Altro** - General support requests

### Ticket Management
- Automatic category creation ("📩 TICKETS")
- Private channels with staff access
- `/closeticket` - Staff can close tickets (5-second delay before deletion)
- Proper permission overwrites for privacy

## Data Persistence
- **staff_strikes.json** - Staff strike records
- **user_warns.json** - User warning records
- Both files excluded from version control (.gitignore)