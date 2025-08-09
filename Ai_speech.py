#this is the file where we will adjust all speech related code for fine tuning, context, etc 
#look at speech.py to refrence
#E:\Projects\Discord Bots\Marcus\speech.py

# AI speech module for fine-tuning, context management, and training content generation
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Training categories and topics
TRAINING_CATEGORIES = {
    "cybersecurity": [
        "Network Security",
        "Secure Coding Practices",
        "Security Incident Response",
        "Vulnerability Assessment",
        "Penetration Testing",
        "Social Engineering",
        "Security Compliance",
        "Cryptography Fundamentals",
        "Access Control Systems",
        "Security Auditing"
    ],
    "ethics": [
        "Ethical Hacking",
        "Data Privacy",
        "Responsible Disclosure",
        "Intellectual Property",
        "Professional Ethics",
        "Algorithmic Bias",
        "Surveillance Ethics",
        "Digital Rights",
        "AI Ethics",
        "Corporate Responsibility"
    ],
    "os_types": [
        "Windows Architecture",
        "Linux Fundamentals",
        "macOS Security Features",
        "Mobile OS Comparison",
        "Embedded Systems",
        "OS Hardening Techniques",
        "Virtualization Technologies",
        "Container Systems",
        "Real-time Operating Systems",
        "Cloud OS Platforms"
    ],
    "virus_types": [
        "Ransomware Analysis",
        "Trojan Horse Varieties",
        "Worm Propagation",
        "Rootkit Detection",
        "Spyware Prevention",
        "Advanced Persistent Threats",
        "Fileless Malware",
        "Polymorphic Viruses",
        "Macro Viruses",
        "Mobile Malware"
    ],
    "networking": [
        "TCP/IP Fundamentals",
        "Network Topologies",
        "Routing Protocols",
        "Firewall Configuration",
        "DNS Management",
        "VPN Technologies",
        "Wireless Security",
        "Network Monitoring",
        "Intrusion Detection Systems",
        "Load Balancing"
    ]
}

# Difficulty levels and corresponding depth indicators
DIFFICULTY_LEVELS = {
    "beginner": "Basic concepts and introductory information, suitable for those new to the field.",
    "intermediate": "Detailed concepts with some technical depth, suitable for those with foundational knowledge.",
    "advanced": "Complex technical concepts and deep analysis, suitable for experienced professionals."
}

class SpeechHandler:
    """
    Manages speech patterns, training content generation, and context for the AI
    """
    def __init__(self):
        self.current_context = "general"
        self.conversation_history = {}
    
    def get_training_categories(self):
        """
        Returns a list of all available training categories
        """
        return list(TRAINING_CATEGORIES.keys())
    
    def get_training_topics(self, category):
        """
        Returns topics for a specific training category
        
        Args:
            category (str): The category to get topics for
            
        Returns:
            list: List of topics or empty list if category not found
        """
        return TRAINING_CATEGORIES.get(category, [])
    
    def get_difficulty_levels(self):
        """
        Returns available difficulty levels for training content
        """
        return list(DIFFICULTY_LEVELS.keys())
    
    def create_context_prompt(self, category, topic=None, difficulty="intermediate"):
        """
        Creates a context prompt for generating training content
        
        Args:
            category (str): Training category
            topic (str, optional): Specific topic within the category
            difficulty (str): Difficulty level
            
        Returns:
            str: Formatted context prompt
        """
        difficulty_description = DIFFICULTY_LEVELS.get(difficulty, DIFFICULTY_LEVELS["intermediate"])
        
        if topic:
            prompt = f"Generate {difficulty} level training content about {topic} within the {category} domain. {difficulty_description}"
        else:
            prompt = f"Generate {difficulty} level general training content about {category}. {difficulty_description}"
            
        prompt += "\nInclude clear explanations, relevant examples, and best practices where applicable."
        
        return prompt
    
    def add_conversation_history(self, user_id, message):
        """
        Adds a message to a user's conversation history
        
        Args:
            user_id (str): Discord user ID
            message (dict): Message with role and content
        """
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
            
        self.conversation_history[user_id].append(message)
        
        # Keep conversation history to a reasonable length
        if len(self.conversation_history[user_id]) > 20:
            self.conversation_history[user_id] = self.conversation_history[user_id][-20:]
    
    def get_conversation_history(self, user_id):
        """
        Gets the conversation history for a specific user
        
        Args:
            user_id (str): Discord user ID
            
        Returns:
            list: List of message dictionaries
        """
        return self.conversation_history.get(user_id, [])
    
    def clear_conversation_history(self, user_id):
        """
        Clears the conversation history for a specific user
        
        Args:
            user_id (str): Discord user ID
        """
        if user_id in self.conversation_history:
            self.conversation_history[user_id] = []
    
    def generate_training_curriculum(self, category):
        """
        Generates a structured training curriculum for a category
        
        Args:
            category (str): Training category
            
        Returns:
            dict: Curriculum structure with modules at different difficulty levels
        """
        topics = self.get_training_topics(category)
        curriculum = {
            "category": category,
            "modules": []
        }
        
        for topic in topics:
            for difficulty in ["beginner", "intermediate", "advanced"]:
                curriculum["modules"].append({
                    "title": f"{topic} ({difficulty})",
                    "topic": topic,
                    "difficulty": difficulty,
                    "description": f"{DIFFICULTY_LEVELS[difficulty]} Focus on {topic}."
                })
                
        return curriculum