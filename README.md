# Theta - Frostline Internal Training Bot

A Discord bot designed to provide training and assistance for Frostline staff in cybersecurity, ethics, operating systems, virus types, and networking.

## Features

- **Interactive Training**: Access training content on a variety of topics with adjustable difficulty levels
- **Category-Based Knowledge**: Specialized information in five main categories:
  - Cybersecurity
  - Ethics
  - Operating Systems
  - Virus Types
  - Networking
- **Quiz System**: Test your knowledge with AI-generated quizzes
- **Progress Tracking**: Track completed training modules
- **AI-Powered Assistance**: Ask questions on any technical topic

## Installation

1. Ensure you have Python 3.8+ installed
2. Clone this repository
3. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set up a PostgreSQL database with the credentials specified in your `.env` file

5. Make sure your `.env` file contains all necessary variables (see Configuration section)

## Configuration

Create a `.env` file in the root directory with the following variables:

```env
# Discord bot settings
DISCORD_TOKEN=your_discord_bot_token
Development_Guild_ID=your_guild_id

# AI settings (for local DeepSeek R1 chatbot)
Local_model=your_model_name
AI_API_URL=http://127.0.0.1:5000
ai_api_path=/v1/chat/completions

# Database connection settings
DB_HOST=localhost
DB_PORT=5432
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_NAME=thetatraining
```

## Usage

### Starting the Bot

You can start the bot in several ways:

1. **Basic method**:

   ```bash
   python Main.py
   ```

2. **Using the simple launcher**:

   ```bash
   run_theta_bot.bat
   ```

3. **Using the advanced launcher**:

   ```bash
   theta_advanced.bat
   
   The advanced launcher provides additional tools for:

   - Running in normal or debug mode
   - Setting up the environment
   - Managing the database
   - Checking training categories
   - Managing logs
   - Backup and restore
   - Discord command utilities

### Command Registration

When first adding the bot to a server, ensure you use an OAuth2 URL that includes the `applications.commands` scope. If commands don't appear:

1. Run `theta_advanced.bat` and select option 9 (Discord Commands Utility)
2. Generate a proper invite link with command permissions (option 1)
3. Force global command sync (option 2) if necessary

Note that global commands may take up to an hour to propagate to all servers.

### Discord Commands

Use the following commands in your Discord server:

- `/help` - Display available commands
- `/categories` - List all training categories
- `/topics [category]` - List topics for a specific category
- `/train [category] [topic] [difficulty]` - Start training on a specific topic
- `/quiz [topic]` - Take a quiz on a specific topic
- `/progress` - View your training progress
- `/ask [question]` - Ask a question about any technical topic

## Training Categories

### Cybersecurity

- Network Security
- Secure Coding Practices
- Security Incident Response
- Vulnerability Assessment
- Penetration Testing
- And more...

### Ethics

- Ethical Hacking
- Data Privacy
- Responsible Disclosure
- Intellectual Property
- Professional Ethics
- And more...

### Operating Systems

- Windows Architecture
- Linux Fundamentals
- macOS Security Features
- Mobile OS Comparison
- Embedded Systems
- And more...

### Virus Types

- Ransomware Analysis
- Trojan Horse Varieties
- Worm Propagation
- Rootkit Detection
- Spyware Prevention
- And more...

### Networking

- TCP/IP Fundamentals
- Network Topologies
- Routing Protocols
- Firewall Configuration
- DNS Management
- And more...

## Database Schema

The bot uses a PostgreSQL database with the following schema:

- `training_categories`: Stores training categories
- `training_modules`: Stores training modules for each category
- `module_questions`: Stores quiz questions for each module
- `user_progress`: Tracks user completion of modules

## AI Model

This bot is designed to use a local DeepSeek R1 chatbot instance. Make sure the API is accessible at the URL specified in your `.env` file.
