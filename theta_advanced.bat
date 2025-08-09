@echo off
setlocal enabledelayedexpansion
title Theta - Frostline Training Assistant (Advanced)
color 0B

:: Banner
echo.
echo  =============================================
echo      THETA - FROSTLINE TRAINING ASSISTANT
echo             ADVANCED LAUNCHER
echo  =============================================
echo.

:: Menu
:menu
echo  Choose an option:
echo.
echo  [1] Run Theta normally
echo  [2] Run Theta in debug mode
echo  [3] Setup environment (install dependencies)
echo  [4] Create/update virtual environment
echo  [5] Database maintenance
echo  [6] Check training categories
echo  [7] Export logs
echo  [8] Backup system
echo  [9] Discord Commands Utility
echo  [Q] Quit
echo.

set /p choice="Enter option: "

if "%choice%"=="1" goto run_normal
if "%choice%"=="2" goto run_debug
if "%choice%"=="3" goto setup_env
if "%choice%"=="4" goto create_venv
if "%choice%"=="5" goto db_maintenance
if "%choice%"=="6" goto check_categories
if "%choice%"=="7" goto export_logs
if "%choice%"=="8" goto backup_system
if "%choice%"=="9" goto discord_commands
if /i "%choice%"=="Q" goto end
goto menu

:run_normal
cls
echo  =============================================
echo     THETA - FROSTLINE TRAINING ASSISTANT
echo  =============================================
echo.
echo  Running Theta in normal mode...
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo  Starting bot at %time% on %date%
echo  Press Ctrl+C to stop the bot
echo.

python Main.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo  The bot has stopped with error code %ERRORLEVEL%
    echo.
    choice /C YN /M "Do you want to restart the bot?"
    if %ERRORLEVEL% equ 1 (
        echo  Restarting bot...
        goto run_normal
    )
)

pause
goto menu

:run_debug
cls
echo  =============================================
echo     THETA - FROSTLINE TRAINING ASSISTANT
echo               DEBUG MODE
echo  =============================================
echo.
echo  Running Theta in DEBUG mode...
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

:: Set debug environment variables
set PYTHONPATH=%CD%
set LOG_LEVEL=DEBUG

echo  Starting bot with enhanced debugging at %time% on %date%
echo  Press Ctrl+C to stop the bot
echo.

python Main.py --debug

if %ERRORLEVEL% neq 0 (
    echo.
    echo  The bot has stopped with error code %ERRORLEVEL%
    echo  Check the logs for detailed error information.
    echo.
)

pause
goto menu

:setup_env
cls
echo  =============================================
echo       INSTALLING DEPENDENCIES
echo  =============================================
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo  Installing required packages...
pip install -r requirements.txt

echo.
echo  Dependencies installed successfully!
pause
goto menu

:create_venv
cls
echo  =============================================
echo       VIRTUAL ENVIRONMENT SETUP
echo  =============================================
echo.

if exist venv (
    echo  Virtual environment already exists.
    set /p update="Update it? (Y/N): "
    if /i "!update!"=="Y" (
        echo  Updating virtual environment...
        python -m venv venv --upgrade
    ) else (
        echo  Virtual environment not updated.
        pause
        goto menu
    )
) else (
    echo  Creating new virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo  Virtual environment ready!
pause
goto menu

:db_maintenance
cls
echo  =============================================
echo         DATABASE MAINTENANCE
echo  =============================================
echo.

echo  Select a database operation:
echo.
echo  [1] Initialize database
echo  [2] View training categories
echo  [3] View training modules
echo  [4] Reset user progress
echo  [5] Return to main menu
echo.

set /p db_choice="Enter option: "

if "%db_choice%"=="1" (
    echo  Initializing database...
    if exist "venv\Scripts\activate.bat" (
        call venv\Scripts\activate.bat
    )
    python -c "from database import create_tables; create_tables(); print('Database initialized successfully')"
)

if "%db_choice%"=="2" (
    echo  Retrieving training categories...
    if exist "venv\Scripts\activate.bat" (
        call venv\Scripts\activate.bat
    )
    python -c "from database import get_db, TrainingCategory; db = get_db(); categories = db.query(TrainingCategory).all(); print('\nTraining Categories:'); [print(f'- {c.name}: {c.description}') for c in categories]"
)

if "%db_choice%"=="3" (
    echo  Retrieving training modules...
    if exist "venv\Scripts\activate.bat" (
        call venv\Scripts\activate.bat
    )
    python -c "from database import get_db, TrainingModule, TrainingCategory; db = get_db(); modules = db.query(TrainingModule).all(); categories = {c.id: c.name for c in db.query(TrainingCategory).all()}; print('\nTraining Modules:'); [print(f'- {m.title} ({categories.get(m.category_id, \"Unknown\")}): {m.difficulty}') for m in modules]"
)

if "%db_choice%"=="4" (
    set /p user_id="Enter Discord user ID to reset (or ALL for all users): "
    
    if /i "%user_id%"=="ALL" (
        set /p confirm="Are you sure you want to reset ALL user progress? (Y/N): "
        if /i "!confirm!"=="Y" (
            if exist "venv\Scripts\activate.bat" (
                call venv\Scripts\activate.bat
            )
            python -c "from database import get_db, UserProgress; db = get_db(); db.query(UserProgress).delete(); db.commit(); print('All user progress has been reset')"
        )
    ) else (
        if exist "venv\Scripts\activate.bat" (
            call venv\Scripts\activate.bat
        )
        python -c "from database import get_db, UserProgress; db = get_db(); count = db.query(UserProgress).filter_by(user_id='%user_id%').delete(); db.commit(); print(f'Deleted {count} progress records for user {user_id}')"
    )
)

if "%db_choice%"=="5" (
    goto menu
)

pause
goto db_maintenance

:check_categories
cls
echo  =============================================
echo       TRAINING CATEGORY MANAGEMENT
echo  =============================================
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo  Retrieving training categories and topics...
python -c "from database import get_db, TrainingCategory, TrainingModule; db = get_db(); categories = db.query(TrainingCategory).all(); print('\nTraining Categories:'); [print(f'\n{c.name.upper()}:\n  Description: {c.description}\n  Topics: {[m.title for m in db.query(TrainingModule).filter_by(category_id=c.id).all()]}') for c in categories]"

echo.
pause
goto menu

:export_logs
cls
echo  =============================================
echo            LOG MANAGEMENT
echo  =============================================
echo.

echo  Select a log operation:
echo.
echo  [1] View recent logs
echo  [2] Export logs to file
echo  [3] Clear logs
echo  [4] Return to main menu
echo.

set /p log_choice="Enter option: "

if "%log_choice%"=="1" (
    echo  Displaying last 50 log entries:
    echo.
    
    if exist theta.log (
        powershell -Command "Get-Content theta.log -Tail 50"
    ) else (
        echo  No log file found.
    )
)

if "%log_choice%"=="2" (
    for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
    set log_date=%datetime:~0,8%_%datetime:~8,6%
    
    if not exist logs mkdir logs
    
    if exist theta.log (
        copy theta.log "logs\theta_log_%log_date%.log"
        echo  Logs exported to logs\theta_log_%log_date%.log
    ) else (
        echo  No log file found.
    )
)

if "%log_choice%"=="3" (
    set /p confirm="Are you sure you want to clear the logs? (Y/N): "
    if /i "!confirm!"=="Y" (
        if exist theta.log (
            echo. > theta.log
            echo  Logs cleared.
        ) else (
            echo  No log file found.
        )
    )
)

if "%log_choice%"=="4" (
    goto menu
)

pause
goto export_logs

:backup_system
cls
echo  =============================================
echo           BACKUP SYSTEM
echo  =============================================
echo.

echo  Select what to backup:
echo.
echo  [1] Backup database
echo  [2] Backup bot files
echo  [3] Full backup (database + files)
echo  [4] Return to main menu
echo.

set /p backup_choice="Enter option: "

if "%backup_choice%"=="1" goto backup_db
if "%backup_choice%"=="2" goto backup_files
if "%backup_choice%"=="3" goto backup_full
if "%backup_choice%"=="4" goto menu
goto backup_system

:backup_db
echo.
echo  Backing up database...

:: Get date and time in format YYYY-MM-DD_HHMMSS
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set backupdate=%datetime:~0,4%-%datetime:~4,2%-%datetime:~6,2%_%datetime:~8,2%%datetime:~10,2%%datetime:~12,2%

:: Create backups directory if it doesn't exist
if not exist "backups\database" mkdir backups\database

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

:: Database backup using Python
python -c "import sqlite3, shutil, os; shutil.copy('theta.db', 'backups/database/theta_db_%backupdate%.db') if os.path.exists('theta.db') else print('Database file not found')"

echo  Database backed up to backups\database\theta_db_%backupdate%.db
pause
goto backup_system

:backup_files
echo.
echo  Backing up bot files...

:: Get date and time in format YYYY-MM-DD_HHMMSS
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set backupdate=%datetime:~0,4%-%datetime:~4,2%-%datetime:~6,2%_%datetime:~8,2%%datetime:~10,2%%datetime:~12,2%

:: Create backups directory if it doesn't exist
if not exist "backups\files" mkdir backups\files

:: Create a zip file with all project files
if exist "venv\Scripts\activate.bat" (
    echo  Excluding virtual environment from backup...
    powershell -Command "Compress-Archive -Path *.*, */*, -DestinationPath 'backups\files\theta_files_%backupdate%.zip' -Force -Exclude venv/*, __pycache__/*, *.pyc, .git/*, .vscode/*"
) else (
    powershell -Command "Compress-Archive -Path *.*, */*, -DestinationPath 'backups\files\theta_files_%backupdate%.zip' -Force -Exclude __pycache__/*, *.pyc, .git/*, .vscode/*"
)

echo  Files backed up to backups\files\theta_files_%backupdate%.zip
pause
goto backup_system

:backup_full
echo.
echo  Performing full backup (database + files)...

:: Get date and time in format YYYY-MM-DD_HHMMSS
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set backupdate=%datetime:~0,4%-%datetime:~4,2%-%datetime:~6,2%_%datetime:~8,2%%datetime:~10,2%%datetime:~12,2%

:: Create backups directory if it doesn't exist
if not exist "backups\full" mkdir backups\full

:: Backup database
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

python -c "import sqlite3, shutil, os; shutil.copy('theta.db', 'theta_db_temp.db') if os.path.exists('theta.db') else print('Database file not found')"

:: Create a zip file with all project files including the database
if exist "venv\Scripts\activate.bat" (
    echo  Excluding virtual environment from backup...
    powershell -Command "Compress-Archive -Path *.*, */*, -DestinationPath 'backups\full\theta_full_%backupdate%.zip' -Force -Exclude venv/*, __pycache__/*, *.pyc, .git/*, .vscode/*"
) else (
    powershell -Command "Compress-Archive -Path *.*, */*, -DestinationPath 'backups\full\theta_full_%backupdate%.zip' -Force -Exclude __pycache__/*, *.pyc, .git/*, .vscode/*"
)

:: Remove the temporary database file
if exist theta_db_temp.db del theta_db_temp.db

echo  Full backup completed to backups\full\theta_full_%backupdate%.zip
pause
goto backup_system

:discord_commands
cls
echo  =============================================
echo       DISCORD COMMANDS UTILITY
echo  =============================================
echo.

echo  Select an operation:
echo.
echo  [1] Generate new invite link with command permissions
echo  [2] Force global command sync
echo  [3] Clear and re-register all commands
echo  [4] Get command registration status
echo  [5] Return to main menu
echo.

set /p cmd_choice="Enter option: "

if "%cmd_choice%"=="1" (
    cls
    echo  Generating invite link with proper scopes...
    echo.
    
    if exist "venv\Scripts\activate.bat" (
        call venv\Scripts\activate.bat
    )
    
    python -c "import discord; import os; from dotenv import load_dotenv; load_dotenv(); print(discord.utils.oauth_url(int(os.getenv('BOT_ID') or os.getenv('CLIENT_ID') or input('Enter bot client ID: ')), permissions=discord.Permissions(send_messages=True, embed_links=True, attach_files=True, add_reactions=True, use_external_emojis=True, manage_messages=True, read_message_history=True), scopes=['bot', 'applications.commands']))" > invite_link.txt
    
    echo  Invite link generated and saved to invite_link.txt
    echo.
    type invite_link.txt
    echo.
    echo  Make sure to use this link when adding the bot to servers.
    echo  It includes the 'applications.commands' scope required for slash commands.
)

if "%cmd_choice%"=="2" (
    cls
    echo  Forcing global command synchronization...
    echo  This will register all commands globally, which may take up to an hour to propagate.
    echo.
    
    if exist "venv\Scripts\activate.bat" (
        call venv\Scripts\activate.bat
    )
    
    python -c "import asyncio, discord, os; from discord.ext import commands; from dotenv import load_dotenv; load_dotenv(); TOKEN = os.getenv('DISCORD_TOKEN'); class TempBot(commands.Bot): async def setup_hook(self): await self.tree.sync(); print('Commands synced globally!'); exit(); intents = discord.Intents.default(); intents.message_content = True; bot = TempBot(command_prefix='!', intents=intents); bot.run(TOKEN)"
)

if "%cmd_choice%"=="3" (
    cls
    echo  WARNING: This will clear and re-register all commands.
    echo  This is useful if commands are stuck or not appearing correctly.
    echo  Commands may take up to an hour to propagate globally after this operation.
    echo.
    set /p confirm="Are you sure you want to continue? (Y/N): "
    
    if /i "!confirm!"=="Y" (
        if exist "venv\Scripts\activate.bat" (
            call venv\Scripts\activate.bat
        )
        
        python -c "import asyncio, discord, os; from discord.ext import commands; from dotenv import load_dotenv; load_dotenv(); TOKEN = os.getenv('DISCORD_TOKEN'); GUILD_ID = int(os.getenv('Development_Guild_ID') or 0); class TempBot(commands.Bot): async def setup_hook(self): print('Clearing all commands...'); self.tree.clear_commands(guild=None); await self.tree.sync(); print('Commands cleared globally.'); if GUILD_ID: self.tree.clear_commands(guild=discord.Object(id=GUILD_ID)); await self.tree.sync(guild=discord.Object(id=GUILD_ID)); print(f'Commands cleared in development guild.'); print('\nRun the bot normally to re-register all commands.'); exit(); intents = discord.Intents.default(); bot = TempBot(command_prefix='!', intents=intents); bot.run(TOKEN)"
        
        echo.
        echo  Command registration has been reset.
        echo  Please restart the bot normally to register commands again.
    )
)

if "%cmd_choice%"=="4" (
    cls
    echo  Checking command registration status...
    echo.
    
    if exist "venv\Scripts\activate.bat" (
        call venv\Scripts\activate.bat
    )
    
    python -c "import asyncio, discord, os; from discord.ext import commands; from dotenv import load_dotenv; load_dotenv(); TOKEN = os.getenv('DISCORD_TOKEN'); GUILD_ID = int(os.getenv('Development_Guild_ID') or 0); class TempBot(commands.Bot): async def setup_hook(self): cmds = await self.tree.fetch_commands(); print(f'Global commands: {len(cmds)}'); for cmd in cmds: print(f' - {cmd.name}: {cmd.description}'); if GUILD_ID: try: guild_cmds = await self.tree.fetch_commands(guild=discord.Object(id=GUILD_ID)); print(f'\nGuild commands ({GUILD_ID}): {len(guild_cmds)}'); for cmd in guild_cmds: print(f' - {cmd.name}: {cmd.description}'); except Exception as e: print(f'Error fetching guild commands: {e}'); print('\nNOTE: Commands may take up to an hour to propagate globally.'); await self.close(); intents = discord.Intents.default(); bot = TempBot(command_prefix='!', intents=intents); bot.run(TOKEN)"
)

if "%cmd_choice%"=="5" (
    goto menu
)

pause
goto discord_commands

:end
echo.
echo  Goodbye!
timeout /t 2 > nul
exit
