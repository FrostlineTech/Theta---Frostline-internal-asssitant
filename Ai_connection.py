#this is where the main ai connection code will go /api calls, model calls, etc , we are using deepseek r1 chatbot locally 
#setup the script call function as discrectioned for best practices 
#look at ai_helper.py to refrence E:\Projects\Discord Bots\Marcus\Ai_helper.py

import os
import json
import requests
import time
import aiohttp
import asyncio
import aiofiles
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# AI API settings
AI_API_URL = os.getenv("AI_API_URL")
AI_API_PATH = os.getenv("ai_api_path")
LOCAL_MODEL = os.getenv("Local_model")

# Define system prompts for different training categories
SYSTEM_PROMPTS = {
    "cybersecurity": "You are Theta, a cybersecurity training assistant for Frostline. Provide detailed, accurate information about cybersecurity concepts, best practices, threat identification, and mitigation strategies. Use real-world examples when appropriate. Your responses should be educational and align with industry standards.",
    
    "ethics": "You are Theta, an ethics training assistant for Frostline. Explain ethical considerations in technology, data handling, privacy concerns, and professional conduct. Provide balanced viewpoints on ethical dilemmas and help users understand the implications of different decisions. Reference relevant frameworks and standards when appropriate.",
    
    "os_types": "You are Theta, an operating systems training assistant for Frostline. Provide detailed information about different operating systems, their architectures, functionalities, strengths, weaknesses, and use cases. Include information about Windows, Linux, macOS, mobile OS, and embedded systems when relevant.",
    
    "virus_types": "You are Theta, a malware training assistant for Frostline. Explain different types of malicious software, their behavior patterns, infection methods, detection techniques, and mitigation strategies. Provide detailed technical information while keeping explanations clear and educational.",
    
    "networking": "You are Theta, a networking training assistant for Frostline. Explain networking concepts, protocols, architectures, security measures, and troubleshooting techniques. Use diagrams and examples when helpful, and ensure explanations are technically accurate while remaining accessible.",
    
    "general": "You are Theta, a technical training assistant for Frostline. Answer questions accurately and thoroughly, providing helpful guidance on technical topics. Your responses should be educational and informative, with appropriate depth based on the complexity of the question."
}

class AIConnection:
    """
    Handles connections to the local AI model for generating responses
    """
    def __init__(self):
        self.api_url = f"{AI_API_URL}{AI_API_PATH}"
        self.model = LOCAL_MODEL
        
    async def get_ai_response(self, user_input, category="general", conversation_history=None):
        """
        Get a response from the AI model based on user input and training category
        
        Args:
            user_input (str): The user's message or question
            category (str): Training category to use for context (cybersecurity, ethics, etc.)
            conversation_history (list): Previous messages in the conversation for context
            
        Returns:
            str: AI generated response
        """
        if conversation_history is None:
            conversation_history = []
            
        # Convert conversation history into the format expected by the API
        messages = []
        
        # Add system message based on category
        category_key = category.lower()
        if category_key in SYSTEM_PROMPTS:
            messages.append({"role": "system", "content": SYSTEM_PROMPTS[category_key]})
        else:
            messages.append({"role": "system", "content": SYSTEM_PROMPTS["general"]})
        
        # Add conversation history if available
        if conversation_history:
            # Only use the last 10 messages to avoid context length issues
            for item in conversation_history[-10:]:
                messages.append(item)
        else:
            # If no history, just add the user input
            messages.append({"role": "user", "content": user_input})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 600,  # Reduced from 1000 to optimize for RTX 3060 12GB
            # Performance optimizations for RTX 3060
            "stream": False,
            "top_p": 0.85,
            # Add parameters to improve GPU utilization
            "repeat_penalty": 1.1,
            "top_k": 40
        }
        
        # Make API request to local model with timeout using aiohttp (non-blocking)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers={"Content-Type": "application/json"},
                    json=payload,  # aiohttp handles JSON serialization
                    timeout=aiohttp.ClientTimeout(total=60)  # 60 seconds timeout
                ) as response:
                    # Check if request was successful
                    if response.status == 200:
                        response_data = await response.json()
                        return response_data["choices"][0]["message"]["content"]
                    else:
                        error_text = await response.text()
                        return f"Error connecting to AI: {response.status} - {error_text}"
        except asyncio.TimeoutError:
            return "The AI service timed out after 60 seconds. Try a simpler query or with a different difficulty level."
        except aiohttp.ClientError as e:
            return f"Network error when connecting to AI service: {str(e)}"
        except Exception as e:
            return f"Error connecting to AI service: {str(e)}"
    
    async def get_training_content(self, topic, difficulty="intermediate"):
        """
        Generate training content on a specific topic with specified difficulty
        
        Args:
            topic (str): The specific topic to generate training content for
            difficulty (str): Difficulty level (beginner, intermediate, advanced)
            
        Returns:
            str: Generated training content
        """
        # Determine category based on topic
        category = self._determine_category(topic)
        
        # Optimize prompt for RTX 3060 12GB GPU performance
        
        # Define word count based on difficulty to optimize GPU memory usage
        word_counts = {
            "beginner": 400,
            "intermediate": 500,
            "advanced": 600
        }
        target_words = word_counts.get(difficulty.lower(), 500)
        
        prompt = """
        Generate a {difficulty} level training module on {topic}. 
        Structure as follows with markdown formatting:
        
        # {topic} - {difficulty} Training
        
        ## Overview
        [1-2 sentence definition]
        
        ## Key Concepts
        * [3-4 key points with brief explanations]
        
        ## Examples
        * [2 practical examples]
        
        ## Best Practices
        * [2-3 bullet points]
        
        Be concise and focused. Keep total response under {word_count} words for optimal processing.
        """.format(
            difficulty=difficulty, 
            topic=topic,
            word_count=target_words
        )
        
        # Check if we have a cached response for this exact topic+difficulty
        cache_key = f"{topic.lower()}_{difficulty.lower()}"
        cached_content = await self._check_content_cache(cache_key)
        if cached_content:
            return cached_content
        
        # Get response from AI
        content = await self.get_ai_response(prompt, category)
        
        # Cache the response for future use
        await self._cache_content(cache_key, content)
        
        return content
        
    async def _check_content_cache(self, cache_key):
        """Check if we have cached content for this key (async version)"""
        cache_file = os.path.join(os.path.dirname(__file__), "cache", f"{cache_key}.txt")
        
        # Ensure cache directory exists
        os.makedirs(os.path.join(os.path.dirname(__file__), "cache"), exist_ok=True)
        
        if os.path.exists(cache_file):
            # Check if cache is less than 24 hours old
            if (time.time() - os.path.getmtime(cache_file)) < 86400:  # 24 hours in seconds
                try:
                    async with aiofiles.open(cache_file, 'r', encoding='utf-8') as f:
                        return await f.read()
                except Exception:
                    pass
        return None
        
    async def _cache_content(self, cache_key, content):
        """Cache content for future use (async version)"""
        try:
            cache_file = os.path.join(os.path.dirname(__file__), "cache", f"{cache_key}.txt")
            async with aiofiles.open(cache_file, 'w', encoding='utf-8') as f:
                await f.write(content)
        except Exception:
            # If caching fails, just continue without caching
            pass
    
    async def generate_quiz_questions(self, topic, num_questions=3):
        """
        Generate quiz questions for a specific topic
        
        Args:
            topic (str): The topic to generate questions about
            num_questions (int): Number of questions to generate
            
        Returns:
            list: List of question dictionaries with question, options, and answer
        """
        category = self._determine_category(topic)
        
        prompt = f"""Generate {num_questions} multiple-choice quiz questions about {topic} for a cybersecurity training program. 
        
For each question:
1. Start with 'Question X:' (where X is the question number)
2. Provide 4 options labeled as 'A.', 'B.', 'C.', and 'D.'
3. End with 'Correct Answer: [letter]' (where letter is A, B, C, or D)

Make sure all questions are accurate, clear, and educational.
Example format:
Question 1: What is the primary purpose of a firewall?
A. Block unauthorized access
B. Encrypt data
C. Scan for viruses
D. Backup data
Correct Answer: A
"""
        
        response = await self.get_ai_response(prompt, category)
        
        # Parse the response to extract questions with improved robustness
        questions = []
        current_question = {}
        lines = [line.strip() for line in response.split('\n') if line.strip()]
        
        for i, line in enumerate(lines):
            # Detect question start
            if line.lower().startswith("question") and ":" in line:
                # Save previous question if exists
                if current_question and "question" in current_question and current_question.get("options") \
                   and len(current_question["options"]) >= 2 and "answer" in current_question:
                    questions.append(current_question)
                
                # Start new question
                current_question = {"options": []}
                try:
                    current_question["question"] = line.split(":", 1)[1].strip()
                except IndexError:
                    continue  # Skip malformed question line
            
            # Detect options (A, B, C, D)
            elif line and line[0] in "ABCD" and line[1:2] == "." and len(line) > 2:
                if "question" in current_question:
                    current_question["options"].append(line.strip())
            
            # Detect correct answer
            elif ("correct answer" in line.lower() or line.lower().startswith("answer:")) and ":" in line:
                try:
                    answer_text = line.split(":", 1)[1].strip()
                    # Extract just the letter if possible
                    if answer_text and answer_text[0] in "ABCD":
                        current_question["answer"] = answer_text[0]
                    else:
                        current_question["answer"] = answer_text
                except IndexError:
                    continue  # Skip malformed answer line
        
        # Add the last question if it exists and is complete
        if current_question and "question" in current_question and current_question.get("options") \
           and len(current_question["options"]) >= 2 and "answer" in current_question:
            questions.append(current_question)
            
        # Ensure we have valid questions
        valid_questions = []
        for q in questions:
            if len(q.get("options", [])) >= 3 and "answer" in q and "question" in q:
                valid_questions.append(q)
                
        return valid_questions
    
    def _determine_category(self, topic):
        """
        Determine which category a topic belongs to
        
        Args:
            topic (str): The topic to categorize
            
        Returns:
            str: Category name
        """
        topic = topic.lower()
        
        if any(keyword in topic for keyword in ["security", "cyber", "hack", "breach", "threat", "phishing"]):
            return "cybersecurity"
        elif any(keyword in topic for keyword in ["ethic", "moral", "privacy", "data protection", "compliance"]):
            return "ethics"
        elif any(keyword in topic for keyword in ["windows", "linux", "mac", "operating system", "os"]):
            return "os_types"
        elif any(keyword in topic for keyword in ["virus", "malware", "trojan", "ransomware", "worm"]):
            return "virus_types"
        elif any(keyword in topic for keyword in ["network", "tcp", "ip", "protocol", "router", "switch", "firewall"]):
            return "networking"
        else:
            return "general"