from openai import OpenAI
import json
import re
import os
from datetime import datetime


class ContentGenerator:
    def __init__(self):
        # Load .env file
        load_dotenv()

        # Get API key
        api_key = os.getenv("NVIDIA_API_KEY")
        if not api_key:
            raise ValueError("❌ NVIDIA_API_KEY not found in .env file")

        # Initialize OpenAI client (pointing to NVIDIA endpoint)
        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key
        )

        print("Testing API connection...")
        self._test_connection()

    def _test_connection(self):
        """Test API connection with a simple request"""
        try:
            test_completion = self.client.chat.completions.create(
                model="nvidia/nvidia-nemotron-nano-9b-v2",
                messages=[{"role": "user", "content": "Say 'API working'"}],
                max_tokens=10,
                temperature=0.1
            )
            response = test_completion.choices[0].message.content
            if response:
                print(f"✅ API Connection: OK - Response: {response.strip()}")
            else:
                print("❌ API Connection: Failed - Empty response")
        except Exception as e:
            print(f"❌ API Connection: Failed - Error: {e}")


    def generate_character_description(self, user_prompt):
        """Generate detailed character description based on user prompt"""
        
        # SIMPLIFIED PROMPT - Less strict formatting requirements
        character_prompt = f"""
        Create a character for this story: "{user_prompt}"
        
        Provide the character details in this format:
        Name: [character name]
        Age: [age]
        Appearance: [physical description]
        Personality: [personality traits]
        Background: [character history]
        Skills: [abilities]
        Motivation: [current goal]
        Occupation: [job or role]
        """

        try:
            completion = self.client.chat.completions.create(
                model="nvidia/nvidia-nemotron-nano-9b-v2",
                messages=[{"role": "user", "content": character_prompt}],
                temperature=0.7,
                top_p=1,
                max_tokens=1500,  # Reduced token limit
                stream=False
            )

            response = completion.choices[0].message.content or ""
            response = response.strip()
            print(f"Character response length: {len(response)} chars")
            print(f"Character response preview: {response[:200]}...")

            if not response:
                print("❌ Empty character response - using fallback")
                return self._create_fallback_character(user_prompt)

            # Parse the response into structured data
            character_data = self._parse_character_response(response, user_prompt)
            print("✓ Character description generated successfully")
            return character_data

        except Exception as e:
            print(f"❌ Error generating character: {e}")
            return self._create_fallback_character(user_prompt)

    def _parse_character_response(self, response, user_prompt):
        """Parse character response into structured format"""
        character_data = {}
        
        # Split response into lines for better parsing
        lines = response.split('\n')
        current_field = None
        current_value = []
        
        # Extract fields line by line
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this line starts a new field
            field_match = re.match(r'(Name|Age|Appearance|Personality|Background|Skills|Motivation|Occupation):\s*(.*)', line, re.IGNORECASE)
            
            if field_match:
                # Save previous field if we have one
                if current_field and current_value:
                    field_key = self._normalize_field_name(current_field)
                    character_data[field_key] = ' '.join(current_value).strip()
                
                # Start new field
                current_field = field_match.group(1).lower()
                current_value = [field_match.group(2)] if field_match.group(2) else []
            else:
                # Continue current field
                if current_field and line:
                    current_value.append(line)
        
        # Save the last field
        if current_field and current_value:
            field_key = self._normalize_field_name(current_field)
            character_data[field_key] = ' '.join(current_value).strip()
        
        # Ensure all required fields exist
        required_fields = {
            'name': 'Unnamed Character',
            'age': 16,
            'physical_appearance': 'A mysterious figure',
            'personality': 'Determined and brave',
            'background': f'Connected to: {user_prompt}',
            'skills': 'Quick thinking and problem solving',
            'motivation': 'To help others and do what is right',
            'occupation': 'Student'
        }
        
        for field, default_value in required_fields.items():
            if field not in character_data or not character_data[field]:
                character_data[field] = default_value
        
        # Ensure age is an integer
        try:
            character_data['age'] = int(re.search(r'\d+', str(character_data.get('age', '16'))).group())
        except (ValueError, TypeError, AttributeError):
            character_data['age'] = 16
            
        return character_data
    
    def _normalize_field_name(self, field_name):
        """Convert field names to consistent format"""
        field_mapping = {
            'name': 'name',
            'age': 'age',
            'appearance': 'physical_appearance',
            'personality': 'personality',
            'background': 'background',
            'skills': 'skills',
            'motivation': 'motivation',
            'occupation': 'occupation'
        }
        return field_mapping.get(field_name.lower(), field_name.lower())

    def _create_fallback_character(self, user_prompt):
        """Create fallback character when API fails"""
        return {
            "name": "Alex Thompson",
            "physical_appearance": "A determined young person with bright eyes and an athletic build",
            "personality": "Brave, curious, and compassionate with a strong sense of justice",
            "background": f"A regular teenager whose life changed dramatically due to: {user_prompt}",
            "skills": "Quick thinking, problem-solving, and natural leadership abilities",
            "motivation": "To use newfound abilities to help others and protect those in need",
            "age": 16,
            "occupation": "High school student"
        }

    def generate_story(self, user_prompt, character_data=None):
        """Generate a story with or without character details"""
        if character_data:
            story_prompt = f"""
            Write a short story (600-900 words) for this prompt: "{user_prompt}"

            Main character:
            - Name: {character_data.get('name', 'Alex')}
            - Age: {character_data.get('age', 16)}
            - Appearance: {character_data.get('physical_appearance', 'young person')}
            - Personality: {character_data.get('personality', 'determined')}
            - Background: {character_data.get('background', 'ordinary student')}

            Include dialogue, vivid descriptions, and a complete story arc.
            """
        else:
            story_prompt = f"""
            Write a compelling short story (600-900 words) based on: "{user_prompt}"
            
            Include characters, dialogue, vivid scenes, and a complete story with beginning, middle, and end.
            """

        try:
            completion = self.client.chat.completions.create(
                model="nvidia/nvidia-nemotron-nano-9b-v2",
                messages=[{"role": "user", "content": story_prompt}],
                temperature=0.8,
                top_p=1,
                max_tokens=3000,
                stream=False
            )

            story = completion.choices[0].message.content or ""
            story = story.strip()

            if not story:
                print("❌ Empty story response")
                return None

            print(f"✓ Story generated successfully ({len(story)} chars)")
            return story

        except Exception as e:
            print(f"❌ Error generating story: {e}")
            return None

    def generate_complete_content(self, user_prompt):
        """Generate both character and story"""
        print(f"🚀 Processing prompt: '{user_prompt}'")
        
        # Try character generation first
        character_data = self.generate_character_description(user_prompt)
        
        # Generate story with character data
        story = self.generate_story(user_prompt, character_data)

        content = {
            "character": character_data,
            "story": story,
            "prompt": user_prompt
        }

        # Save to file automatically
        self.save_to_file(content)
        return content

    def save_to_file(self, content):
        """Save character + story into a text file and return filename"""
        os.makedirs("generated_stories", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_prompt = re.sub(r'[^\w\s-]', '', content['prompt'][:20]).replace(" ", "_")
        filename = f"generated_stories/{safe_prompt}_{timestamp}.txt"

        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"Prompt: {content['prompt']}\n")
            f.write("=" * 50 + "\n\n")

            if content['character']:
                f.write("CHARACTER:\n")
                # Save as clean JSON format like your original
                f.write(json.dumps(content['character'], indent=2))
                f.write("\n\n")

            if content['story']:
                f.write("STORY:\n")
                f.write(content['story'])

        print(f"✅ Saved to {filename}")
        return filename