# Theta - Frostline Internal Training Assistant
# Discord bot for cybersecurity training, ethics, OS types, virus types, and networking

import os
import discord
from discord import app_commands
from discord.ext import commands
import asyncio
import json
from dotenv import load_dotenv
import logging
from datetime import datetime

# Import our custom modules
from database import create_tables, get_db, TrainingCategory, TrainingModule, ModuleQuestion, UserProgress
from Ai_connection import AIConnection
from Ai_speech import SpeechHandler

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("theta.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("theta-bot")

# Load environment variables
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
DEVELOPMENT_GUILD_ID = int(os.getenv('Development_Guild_ID'))

# Initialize discord intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# Initialize bot client
class ThetaBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=intents)
        self.ai_connection = AIConnection()
        self.speech_handler = SpeechHandler()
        
        # Dictionary to track active training sessions
        self.active_sessions = {}
        
        # Standard footer for all embeds
        self.footer_text = "Powered by Frostline Workforce Development / Frostlinesolutions.com"
        self.footer_icon = None  # Can be set to a URL for an icon image if desired
    
    async def setup_hook(self):
        # First register commands globally
        logger.info("Registering commands globally (this may take up to an hour to propagate)")
        await self.tree.sync()
        
        # Then sync to development guild for instant testing
        self.dev_guild = discord.Object(id=DEVELOPMENT_GUILD_ID)
        self.tree.copy_global_to(guild=self.dev_guild)
        await self.tree.sync(guild=self.dev_guild)
        
        logger.info("Bot setup complete - commands registered globally and in development guild")
        
        # Print the bot's invite link with proper scopes
        app_info = await self.application_info()
        invite_url = discord.utils.oauth_url(
            app_info.id,
            permissions=discord.Permissions(
                send_messages=True,
                embed_links=True,
                attach_files=True,
                add_reactions=True,
                use_external_emojis=True,
                manage_messages=True,
                read_message_history=True
            ),
            scopes=["bot", "applications.commands"]
        )
        
        logger.info(f"Bot invite link (includes 'applications.commands' scope): {invite_url}")

    def add_standard_footer(self, embed):
        """Add the standard Frostline footer to any embed"""
        embed.set_footer(text=self.footer_text, icon_url=self.footer_icon)
        return embed

# Initialize bot
bot = ThetaBot()

# Event listener for when the bot is ready
@bot.event
async def on_ready():
    logger.info(f'{bot.user} has connected to Discord!')
    
    # Set bot activity status powered by Frostline workforce development
    activity = discord.Activity(
        type=discord.ActivityType.watching,
        name="Frostline Workforce Development"
    )
    await bot.change_presence(activity=activity, status=discord.Status.online)
    logger.info(f'Bot status set to: Watching Frostline Workforce Development')
    
    # Create database tables if they don't exist
    create_tables()
    
    # Initialize the database with categories if empty
    db = get_db()
    categories = db.query(TrainingCategory).all()
    
    if not categories:
        logger.info("Initializing database with training categories")
        # Add default categories
        categories_data = {
            "cybersecurity": "Training on cybersecurity concepts, threats, and protection techniques",
            "ethics": "Training on ethical considerations in technology and security",
            "os_types": "Training on various operating systems, their features and security aspects",
            "virus_types": "Training on different types of malware and how to identify and mitigate them",
            "networking": "Training on networking concepts, protocols, and security measures"
        }
        
        for name, description in categories_data.items():
            category = TrainingCategory(name=name, description=description)
            db.add(category)
            
        db.commit()
    
    logger.info("Bot is fully ready")

# Help command
@bot.tree.command(name="help", description="Get help with Theta training bot commands")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Theta Training Bot Help",
        description="I'm Theta, your Frostline training assistant! Here are the commands you can use:",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="/train [category] [topic] [difficulty]", 
        value="Start a training session on a specific category, topic, and difficulty level", 
        inline=False
    )
    
    embed.add_field(
        name="/categories", 
        value="View all available training categories", 
        inline=False
    )
    
    embed.add_field(
        name="/topics [category]", 
        value="View topics available for a specific category", 
        inline=False
    )
    
    embed.add_field(
        name="/quiz [topic]", 
        value="Take a quiz on a specific topic", 
        inline=False
    )
    
    embed.add_field(
        name="/progress", 
        value="View your training progress", 
        inline=False
    )
    
    embed.add_field(
        name="/ask [question]", 
        value="Ask a question about any training topic", 
        inline=False
    )
    
    # Add standard Frostline footer
    bot.add_standard_footer(embed)
    
    await interaction.response.send_message(embed=embed)

# List categories command
@bot.tree.command(name="categories", description="List all available training categories")
async def categories_command(interaction: discord.Interaction):
    categories = bot.speech_handler.get_training_categories()
    
    embed = discord.Embed(
        title="Available Training Categories",
        description="Here are the training categories available:",
        color=discord.Color.green()
    )
    
    for category in categories:
        # Get the first few topics for this category as examples
        topics = bot.speech_handler.get_training_topics(category)[:3]
        topic_examples = ", ".join(topics) + "..."
        
        embed.add_field(
            name=category.capitalize(), 
            value=f"Example topics: {topic_examples}", 
            inline=False
        )
    
    embed.set_footer(text="Use /topics [category] to see all topics in a category | Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
    
    await interaction.response.send_message(embed=embed)

# List topics command
@bot.tree.command(name="topics", description="List topics for a specific training category")
@app_commands.describe(category="The training category to get topics for")
@app_commands.choices(category=[
    app_commands.Choice(name="Cybersecurity", value="cybersecurity"),
    app_commands.Choice(name="Ethics", value="ethics"),
    app_commands.Choice(name="OS Types", value="os_types"),
    app_commands.Choice(name="Virus Types", value="virus_types"),
    app_commands.Choice(name="Networking", value="networking")
])
async def topics_command(interaction: discord.Interaction, category: str):
    topics = bot.speech_handler.get_training_topics(category)
    
    if not topics:
        await interaction.response.send_message(f"No topics found for category: {category}")
        return
    
    embed = discord.Embed(
        title=f"{category.capitalize()} Topics",
        description=f"Here are the available topics for {category}:",
        color=discord.Color.blue()
    )
    
    # Add topics in groups of 5 to avoid too many fields
    for i in range(0, len(topics), 5):
        group_topics = topics[i:i+5]
        topic_list = "\n".join([f"• {topic}" for topic in group_topics])
        
        embed.add_field(
            name=f"Topics {i+1}-{i+len(group_topics)}", 
            value=topic_list, 
            inline=False
        )
    
    embed.set_footer(text="Use /train [category] [topic] [difficulty] to start training on a topic | Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
    
    await interaction.response.send_message(embed=embed)

# Train command
@bot.tree.command(name="train", description="Start a training session on a specific topic")
@app_commands.describe(
    category="The training category",
    topic="The specific topic to train on",
    difficulty="The difficulty level of the training"
)
@app_commands.choices(
    category=[
        app_commands.Choice(name="Cybersecurity", value="cybersecurity"),
        app_commands.Choice(name="Ethics", value="ethics"),
        app_commands.Choice(name="OS Types", value="os_types"),
        app_commands.Choice(name="Virus Types", value="virus_types"),
        app_commands.Choice(name="Networking", value="networking")
    ],
    difficulty=[
        app_commands.Choice(name="Beginner", value="beginner"),
        app_commands.Choice(name="Intermediate", value="intermediate"),
        app_commands.Choice(name="Advanced", value="advanced")
    ]
)
async def train_command(interaction: discord.Interaction, category: str, topic: str = None, difficulty: str = "intermediate"):
    await interaction.response.defer(thinking=True)
    
    # If topic is not provided, let the user know they can specify one or choose from the list
    if not topic:
        topics = bot.speech_handler.get_training_topics(category)
        topics_text = "\n".join([f"• {t}" for t in topics[:10]])
        
        embed = discord.Embed(
            title="Topic Selection",
            description=f"Please specify a topic for your {category} training. Here are some available topics:",
            color=discord.Color.gold()
        )
        
        embed.add_field(name="Available Topics", value=topics_text, inline=False)
        embed.add_field(name="Usage", value=f"Run: `/train {category} 'Topic Name' {difficulty}`", inline=False)
        
        # Add standard Frostline footer
        embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
        
        await interaction.followup.send(embed=embed)
        return
    
    # Check if topic exists in the category
    category_topics = bot.speech_handler.get_training_topics(category)
    
    # If topic doesn't match exactly but is close to one of our topics, use the matching one
    exact_match = False
    for cat_topic in category_topics:
        if topic.lower() == cat_topic.lower():
            topic = cat_topic
            exact_match = True
            break
    
    if not category_topics or not exact_match:
        # Allow custom topics but warn the user
        await interaction.followup.send(
            f"The topic '{topic}' is not in our standard curriculum for {category}, but I'll generate training content for it anyway."
        )
    
    # Generate training content using AI
    logger.info(f"Generating training content for {category} - {topic} at {difficulty} level")
    training_content = await bot.ai_connection.get_training_content(topic, difficulty)
    
    # Create embed for training content
    embed = discord.Embed(
        title=f"{topic} ({difficulty.capitalize()})",
        description="Here's your training content:",
        color=discord.Color.blue()
    )
    
    # Split content if it's too long for a single embed field (max 1024 chars)
    if len(training_content) <= 4000:
        embed.description = training_content[:2000]  # Discord embed description max length is 4096
        
        if len(training_content) > 2000:
            embed.add_field(name="Continued", value=training_content[2000:4000], inline=False)
        
        # Add standard Frostline footer
        embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
            
        await interaction.followup.send(embed=embed)
    else:
        # For very long content, split it into multiple messages
        embed.description = training_content[:2000]
        # Add standard Frostline footer
        embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
        await interaction.followup.send(embed=embed)
        
        # Send remaining content in chunks
        remaining = training_content[2000:]
        
        while remaining:
            chunk = remaining[:2000]
            remaining = remaining[2000:]
            
            chunk_embed = discord.Embed(
                title=f"{topic} (Continued)",
                description=chunk,
                color=discord.Color.blue()
            )
            
            # Add standard Frostline footer
            chunk_embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
            
            await interaction.followup.send(embed=chunk_embed)
    
    # Track this training in the database
    db = get_db()
    
    # Get or create the category
    db_category = db.query(TrainingCategory).filter_by(name=category).first()
    if not db_category:
        db_category = TrainingCategory(name=category, description=f"Training on {category}")
        db.add(db_category)
        db.commit()
    
    # Get or create the module
    module = db.query(TrainingModule).filter_by(category_id=db_category.id, title=topic, difficulty=difficulty).first()
    if not module:
        module = TrainingModule(
            category_id=db_category.id,
            title=topic,
            content=training_content,
            difficulty=difficulty
        )
        db.add(module)
        db.commit()
    
    # Record user progress
    user_progress = db.query(UserProgress).filter_by(user_id=str(interaction.user.id), module_id=module.id).first()
    if not user_progress:
        user_progress = UserProgress(
            user_id=str(interaction.user.id),
            module_id=module.id,
            completed=True,
            completion_date=datetime.now()
        )
        db.add(user_progress)
    else:
        user_progress.completed = True
        user_progress.completion_date = datetime.now()
    
    db.commit()

# Quiz command
@bot.tree.command(name="quiz", description="Take a quiz on a specific topic")
@app_commands.describe(
    topic="The topic to quiz on",
    num_questions="Number of questions (1-5)"
)
async def quiz_command(interaction: discord.Interaction, topic: str, num_questions: int = 3):
    await interaction.response.defer(thinking=True)
    
    # Limit number of questions
    num_questions = max(1, min(5, num_questions))
    
    # Generate quiz questions using AI
    try:
        # Log quiz attempt
        print(f"Generating quiz for topic: {topic} with {num_questions} questions")
        
        questions = await bot.ai_connection.generate_quiz_questions(topic, num_questions)
        
        if not questions:
            error_embed = discord.Embed(
                title="Quiz Generation Failed",
                description=f"Sorry, I couldn't generate quiz questions for '{topic}'.",
                color=discord.Color.red()
            )
            error_embed.add_field(
                name="Suggestions", 
                value="• Try a more specific cybersecurity topic\n• Check for typos in the topic name\n• Try one of our suggested topics: network security, encryption, phishing, malware", 
                inline=False
            )
            
            # Add standard Frostline footer
            error_embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
            
            await interaction.followup.send(embed=error_embed)
            return
    except Exception as e:
        error_embed = discord.Embed(
            title="Quiz Generation Error",
            description=f"An error occurred while creating your quiz: {str(e)}",
            color=discord.Color.red()
        )
        
        # Add standard Frostline footer
        error_embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
        
        await interaction.followup.send(embed=error_embed)
        return
    
    # Store quiz in the active sessions
    session_id = f"quiz_{interaction.user.id}_{int(datetime.now().timestamp())}"
    bot.active_sessions[session_id] = {
        "type": "quiz",
        "user_id": interaction.user.id,
        "topic": topic,
        "questions": questions,
        "current_question": 0,
        "score": 0,
        "total_questions": len(questions)
    }
    
    # Send the first question
    await send_quiz_question(interaction, session_id)

# Function to send a quiz question
async def send_quiz_question(interaction, session_id):
    session = bot.active_sessions.get(session_id)
    if not session:
        await interaction.followup.send("Quiz session not found or has expired.")
        return
    
    # Get current question
    q_index = session["current_question"]
    if q_index >= len(session["questions"]):
        # Quiz is complete, show results
        score = session["score"]
        total = session["total_questions"]
        topic = session["topic"]
        
        embed = discord.Embed(
            title="Quiz Complete!",
            description=f"You scored {score}/{total} on {topic}",
            color=discord.Color.green() if score >= total/2 else discord.Color.red()
        )
        
        # Add standard Frostline footer
        embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
        
        await interaction.followup.send(embed=embed)
        
        # Clean up the session
        del bot.active_sessions[session_id]
        return
    
    question_data = session["questions"][q_index]
    
    # Create the question embed
    embed = discord.Embed(
        title=f"Question {q_index + 1}/{session['total_questions']}",
        description=question_data["question"],
        color=discord.Color.blue()
    )
    
    # Add options
    options_text = "\n".join(question_data["options"])
    embed.add_field(name="Options", value=options_text, inline=False)
    
    # Add standard Frostline footer
    embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
    
    # Create option buttons
    view = discord.ui.View()
    for option in ["A", "B", "C", "D"]:
        button = discord.ui.Button(label=option, style=discord.ButtonStyle.primary, custom_id=f"quiz_{session_id}_{option}")
        view.add_item(button)
    
    await interaction.followup.send(embed=embed, view=view)

# Handle button interactions
@bot.event
async def on_interaction(interaction):
    if not interaction.type == discord.InteractionType.component:
        return
    
    # Check if it's a quiz button
    custom_id = interaction.data["custom_id"]
    if custom_id.startswith("quiz_"):
        parts = custom_id.split("_")
        if len(parts) >= 3:
            session_id = parts[1]
            selected_option = parts[2]
            
            await handle_quiz_answer(interaction, session_id, selected_option)

# Handle quiz answers
async def handle_quiz_answer(interaction, session_id, selected_option):
    session = bot.active_sessions.get(session_id)
    if not session:
        await interaction.response.send_message("This quiz has expired.", ephemeral=True)
        return
    
    # Verify the user
    if interaction.user.id != session["user_id"]:
        await interaction.response.send_message("This isn't your quiz!", ephemeral=True)
        return
    
    # Get current question
    q_index = session["current_question"]
    question_data = session["questions"][q_index]
    
    # Check the answer (simple string matching)
    correct_option = None
    for opt in question_data["options"]:
        if opt.startswith(selected_option):
            if "correct" in question_data["answer"].lower() and selected_option.lower() in question_data["answer"].lower():
                correct_option = selected_option
                break
    
    # Update score
    is_correct = correct_option is not None
    if is_correct:
        session["score"] += 1
    
    # Show result
    if is_correct:
        await interaction.response.send_message("✅ Correct!", ephemeral=True)
    else:
        await interaction.response.send_message(f"❌ Incorrect. The correct answer was: {question_data['answer']}", ephemeral=True)
    
    # Move to next question
    session["current_question"] += 1
    
    # Send the next question after a brief delay
    await asyncio.sleep(2)
    await send_quiz_question(interaction, session_id)

# Progress command
@bot.tree.command(name="progress", description="View your training progress")
async def progress_command(interaction: discord.Interaction):
    db = get_db()
    user_id = str(interaction.user.id)
    
    # Get user's progress
    progress_records = db.query(UserProgress).filter_by(user_id=user_id).all()
    
    if not progress_records:
        await interaction.response.send_message("You haven't completed any training modules yet. Start training with /train command!")
        return
    
    # Get completed modules
    completed_modules = []
    for progress in progress_records:
        module = db.query(TrainingModule).filter_by(id=progress.module_id).first()
        if module:
            category = db.query(TrainingCategory).filter_by(id=module.category_id).first()
            category_name = category.name if category else "Unknown"
            
            completed_modules.append({
                "category": category_name,
                "title": module.title,
                "difficulty": module.difficulty,
                "completion_date": progress.completion_date
            })
    
    # Group by category
    categories = {}
    for module in completed_modules:
        cat = module["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(module)
    
    # Create the embed
    embed = discord.Embed(
        title="Your Training Progress",
        description=f"You have completed {len(completed_modules)} training modules.",
        color=discord.Color.blue()
    )
    
    # Add fields for each category
    for category, modules in categories.items():
        modules_text = "\n".join([f"• {m['title']} ({m['difficulty']})" for m in modules[:5]])
        
        if len(modules) > 5:
            modules_text += f"\n+ {len(modules) - 5} more..."
            
        embed.add_field(
            name=f"{category.capitalize()} ({len(modules)} modules)", 
            value=modules_text, 
            inline=False
        )
    
    # Add standard Frostline footer
    embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
    
    await interaction.response.send_message(embed=embed)

# Ask command (general questions)
@bot.tree.command(name="ask", description="Ask a question about any training topic")
@app_commands.describe(question="Your question about any training topic")
async def ask_command(interaction: discord.Interaction, question: str):
    await interaction.response.defer(thinking=True)
    
    # Add the question to the user's conversation history
    user_id = str(interaction.user.id)
    bot.speech_handler.add_conversation_history(
        user_id,
        {"role": "user", "content": question}
    )
    
    # Determine the category based on the question
    category = bot.ai_connection._determine_category(question)
    
    # Get conversation history for context
    conversation_history = bot.speech_handler.get_conversation_history(user_id)
    
    # Get AI response
    response = await bot.ai_connection.get_ai_response(
        question,
        category=category,
        conversation_history=conversation_history
    )
    
    # Add the response to the conversation history
    bot.speech_handler.add_conversation_history(
        user_id,
        {"role": "assistant", "content": response}
    )
    
    # Create and send the response as an embed
    embed = discord.Embed(
        title=f"Answer: {question[:50]}{'...' if len(question) > 50 else ''}",
        description=response[:2000],
        color=discord.Color.blue()
    )
    
    # Add standard Frostline footer
    embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
    
    await interaction.followup.send(embed=embed)
    
    # If the response is too long, send additional embeds
    remaining = response[2000:]
    chunk_num = 2
    
    while remaining:
        chunk = remaining[:2000]
        remaining = remaining[2000:]
        
        chunk_embed = discord.Embed(
            title=f"Answer (Continued {chunk_num})",
            description=chunk,
            color=discord.Color.blue()
        )
        
        # Add standard Frostline footer to continuation embeds as well
        chunk_embed.set_footer(text="Powered by Frostline Workforce Development / Frostlinesolutions.com", icon_url=bot.footer_icon)
        
        await interaction.followup.send(embed=chunk_embed)
        chunk_num += 1

# Run the bot
bot.run(TOKEN)
