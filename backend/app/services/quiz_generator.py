import os
from openai import OpenAI
from typing import List, Dict
import logging
import json

logger = logging.getLogger(__name__)

class DeepSeekQuizGenerator:
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        if not self.api_key:
            logger.warning("DEEPSEEK_API_KEY not set, quiz generation will use fallback questions")
        
        # Only initialize client if API key is present
        self.client = None
        if self.api_key:
            try:
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.deepseek.com"
                )
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
                self.client = None
    
    async def generate_quiz(
        self, 
        video_title: str, 
        video_category: str,
        video_topic: str,
        video_description: str = "",
        num_questions: int = 8,
        difficulty: str = "intermediate"
    ) -> List[Dict]:
        """
        Generate quiz questions using DeepSeek API
        
        Args:
            video_title: Title of the video
            video_category: Category (Python, ML, React, etc.)
            video_topic: Specific topic
            video_description: Optional description
            num_questions: Number of questions to generate (default: 5)
            difficulty: beginner, intermediate, or advanced
            
        Returns:
            List of question dictionaries with text, options, correctAnswer, explanation
        """
        # If no client, use fallback questions
        if not self.client:
            logger.warning(f"No OpenAI client available, using fallback questions for {video_category}")
            return self._get_fallback_questions(video_category, num_questions)
            
        try:
            prompt = self._create_prompt(
                video_title, video_category, video_topic, 
                video_description, num_questions, difficulty
            )
            
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert educator creating quiz questions. Generate clear, educational multiple-choice questions in JSON format."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            content = response.choices[0].message.content
            
            # Parse JSON response
            questions = self._parse_response(content)
            
            logger.info(f"Generated {len(questions)} quiz questions for {video_title}")
            return questions
            
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            # Return fallback questions if API fails
            return self._get_fallback_questions(video_category, num_questions)
    
    def _create_prompt(
        self, 
        title: str, 
        category: str, 
        topic: str, 
        description: str,
        num_questions: int,
        difficulty: str
    ) -> str:
        """Create the prompt for DeepSeek API"""
        
        prompt = f"""You are creating a quiz specifically about: "{title}" in the {category} category.

IMPORTANT: Questions MUST be directly related to: {topic}
Video Description: {description or "N/A"}
Difficulty: {difficulty}

Generate {num_questions} multiple-choice questions that:
1. Are SPECIFIC to "{topic}" - NOT generic {category} questions
2. Test understanding of concepts from "{title}"
3. Have 4 distinct options (avoid obvious wrong answers)
4. Include correct answer index (0-3)
5. Provide clear explanations
6. Match {difficulty} difficulty level

Example of GOOD (specific) vs BAD (generic):
✓ GOOD: "In {title}, what is the primary purpose of X?"
✗ BAD: "What is {category}?" (too generic)

Return ONLY valid JSON array:
[
  {{
    "text": "Specific question about {topic}?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correctAnswer": 0,
    "explanation": "Why this answer is correct for {topic}",
    "concept": "Specific concept from {topic}"
  }}
]

Generate {num_questions} topic-specific questions now:"""
        
        return prompt
    
    def _parse_response(self, content: str) -> List[Dict]:
        """Parse the API response and extract questions"""
        try:
            # Try to find JSON in the response
            start_idx = content.find('[')
            end_idx = content.rfind(']') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON array found in response")
            
            json_str = content[start_idx:end_idx]
            questions = json.loads(json_str)
            
            # Validate structure
            for q in questions:
                if not all(key in q for key in ['text', 'options', 'correctAnswer', 'explanation']):
                    raise ValueError("Invalid question structure")
                
                if len(q['options']) != 4:
                    raise ValueError("Each question must have 4 options")
            
            return questions
            
        except Exception as e:
            logger.error(f"Error parsing quiz response: {e}")
            logger.error(f"Content: {content}")
            raise
    
    def _get_fallback_questions(self, category: str, num_questions: int) -> List[Dict]:
        """Return fallback questions if API fails"""
        
        fallback_questions = {
            "Python": [
                {
                    "text": "What is the purpose of the 'def' keyword in Python?",
                    "options": [
                        "Define a function",
                        "Define a variable",
                        "Define a class",
                        "Define a module"
                    ],
                    "correctAnswer": 0,
                    "explanation": "The 'def' keyword is used to define functions in Python.",
                    "concept": "Python functions"
                },
                {
                    "text": "Which data structure is ordered and mutable in Python?",
                    "options": [
                        "Tuple",
                        "Set",
                        "List",
                        "Dictionary keys"
                    ],
                    "correctAnswer": 2,
                    "explanation": "Lists are ordered and mutable, allowing changes after creation.",
                    "concept": "Python data structures"
                }
            ],
            "Machine Learning": [
                {
                    "text": "What is supervised learning?",
                    "options": [
                        "Learning with labeled data",
                        "Learning without any data",
                        "Learning with unlabeled data",
                        "Learning through trial and error"
                    ],
                    "correctAnswer": 0,
                    "explanation": "Supervised learning uses labeled data to train models.",
                    "concept": "ML fundamentals"
                }
            ],
            "React": [
                {
                    "text": "What is the Virtual DOM in React?",
                    "options": [
                        "A lightweight copy of the real DOM",
                        "A database for React apps",
                        "A styling framework",
                        "A routing library"
                    ],
                    "correctAnswer": 0,
                    "explanation": "The Virtual DOM is a lightweight representation of the actual DOM.",
                    "concept": "React core concepts"
                }
            ]
        }
        
        questions = fallback_questions.get(category, fallback_questions["Python"])
        return questions[:num_questions]

# Global instance
quiz_generator = DeepSeekQuizGenerator()
