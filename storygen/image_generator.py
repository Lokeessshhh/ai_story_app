import requests
import io
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import random
import re
import os
import json
import numpy as np
from collections import Counter


class ImageGenerator:
    def __init__(self):
        self.base_url = "https://image.pollinations.ai/prompt/"
        
    def generate_image(self, prompt, width=512, height=512, model="flux"):
        """Generate image using Pollinations.ai"""
        try:
            print(f"🎨 Generating image for: {prompt[:50]}...")
            
            # Clean prompt for URL
            clean_prompt = prompt.replace(" ", "%20").replace(",", "%2C").replace(":", "%3A")
            seed = random.randint(1, 1000000)
            
            # Pollinations API URL
            url = f"{self.base_url}{clean_prompt}?width={width}&height={height}&model={model}&nologo=true&seed={seed}"
            print(f"📡 API URL: {url[:100]}...")
            
            response = requests.get(url, timeout=60)
            print(f"📊 Response status: {response.status_code}")
            
            if response.status_code == 200:
                image = Image.open(io.BytesIO(response.content))
                print(f"✅ Image generated successfully: {image.size}")
                return image
            else:
                print(f"❌ Image generation error: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Image generation failed: {e}")
            return None

    def save_image(self, image, prompt_type, prompt_text):
        """Save generated image to media folder"""
        if not image:
            print("❌ No image to save")
            return None
        
        try:
            # Create media directory
            media_dir = "media/generated_images"
            os.makedirs(media_dir, exist_ok=True)
            print(f"📁 Created media directory: {media_dir}")
            
            # Create safe filename
            safe_name = re.sub(r'[^\w\s-]', '', str(prompt_text))[:30].replace(" ", "_")
            filename = f"{media_dir}/{prompt_type}_{safe_name}_{random.randint(1000, 9999)}.png"
            
            image.save(filename)
            print(f"💾 Image saved: {filename}")
            
            # Return path relative to media root for template usage
            return filename.replace("media/", "")
        except Exception as e:
            print(f"❌ Save image error: {e}")
            return None

    def advanced_background_removal(self, image):
        """Advanced background removal using edge detection and color analysis"""
        try:
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert to numpy array for processing
            img_array = np.array(image)
            height, width = img_array.shape[:2]
            
            # Create initial mask based on edge detection
            gray = image.convert('L')
            
            # Detect dominant background color (usually corners)
            corner_colors = []
            corner_size = 20
            
            # Sample corners
            corners = [
                img_array[0:corner_size, 0:corner_size],  # top-left
                img_array[0:corner_size, -corner_size:], # top-right
                img_array[-corner_size:, 0:corner_size], # bottom-left
                img_array[-corner_size:, -corner_size:]  # bottom-right
            ]
            
            for corner in corners:
                avg_color = np.mean(corner.reshape(-1, 3), axis=0)
                corner_colors.append(avg_color)
            
            # Find most common background color
            bg_color = np.mean(corner_colors, axis=0)
            
            # Create mask based on color similarity
            mask = Image.new('L', (width, height), 0)
            threshold = 30  # Color similarity threshold
            
            for y in range(height):
                for x in range(width):
                    pixel = img_array[y, x]
                    # Calculate color distance
                    color_dist = np.sqrt(np.sum((pixel - bg_color) ** 2))
                    
                    if color_dist > threshold:
                        # Likely foreground (character)
                        distance_from_center = np.sqrt((x - width/2)**2 + (y - height/2)**2)
                        max_distance = min(width, height) / 2
                        
                        # Higher opacity for center region
                        if distance_from_center < max_distance * 0.5:
                            opacity = 255
                        elif distance_from_center < max_distance * 0.8:
                            fade_factor = 1 - (distance_from_center - max_distance * 0.5) / (max_distance * 0.3)
                            opacity = int(255 * fade_factor)
                        else:
                            opacity = 0
                        
                        mask.putpixel((x, y), max(0, min(255, opacity)))
            
            # Apply morphological operations to clean up mask
            mask = mask.filter(ImageFilter.MedianFilter(size=3))
            mask = mask.filter(ImageFilter.GaussianBlur(radius=1))
            
            return mask
            
        except Exception as e:
            print(f"❌ Advanced background removal failed: {e}")
            return self.create_fallback_mask(image)

    def create_fallback_mask(self, image):
        """Create a simple elliptical mask as fallback"""
        width, height = image.size
        mask = Image.new('L', (width, height), 0)
        
        # Draw ellipse mask
        draw = ImageDraw.Draw(mask)
        margin = min(width, height) // 6
        draw.ellipse([margin, margin, width-margin, height-margin], fill=255)
        
        # Soften edges
        mask = mask.filter(ImageFilter.GaussianBlur(radius=5))
        
        return mask

    def merge_character_background(self, character_image_path, background_image_path):
        """Merge character image with background using advanced background removal"""
        try:
            print("🔄 Starting advanced image merging process...")
            
            # Load images
            char_img = Image.open(f"media/{character_image_path}").convert("RGBA")
            bg_img = Image.open(f"media/{background_image_path}").convert("RGBA")
            
            print(f"📏 Character image size: {char_img.size}")
            print(f"📏 Background image size: {bg_img.size}")
            
            # Resize character to be appropriate size
            bg_width, bg_height = bg_img.size
            char_scale = 0.45  # Slightly larger for better visibility
            new_char_width = int(bg_width * char_scale)
            new_char_height = int((char_img.height * new_char_width) / char_img.width)
            
            char_img_resized = char_img.resize((new_char_width, new_char_height), Image.Resampling.LANCZOS)
            print(f"📏 Resized character: {char_img_resized.size}")
            
            # Advanced background removal
            char_mask = self.advanced_background_removal(char_img_resized)
            print("✅ Advanced background removal completed")
            
            # Position character (slightly off-center for more natural look)
            char_x = (bg_width - new_char_width) // 2 + random.randint(-50, 50)
            char_y = bg_height - new_char_height - random.randint(10, 40)
            
            # Ensure character stays within bounds
            char_x = max(0, min(char_x, bg_width - new_char_width))
            char_y = max(0, min(char_y, bg_height - new_char_height))
            
            # Create final composition
            final_img = bg_img.copy()
            
            # Convert character to RGB for better blending
            char_rgb = Image.new('RGB', char_img_resized.size, (255, 255, 255))
            if char_img_resized.mode == 'RGBA':
                char_rgb.paste(char_img_resized, mask=char_img_resized.split()[-1])
            else:
                char_rgb = char_img_resized.convert('RGB')
            
            # Apply some lighting adjustments to match background
            char_rgb = self.adjust_character_lighting(char_rgb, bg_img)
            
            # Paste character onto background using the mask
            final_img.paste(char_rgb, (char_x, char_y), char_mask)
            
            # Convert to RGB for saving
            final_rgb = Image.new('RGB', final_img.size, (255, 255, 255))
            final_rgb.paste(final_img, mask=final_img.split()[-1] if final_img.mode == 'RGBA' else None)
            
            # Save merged image
            merged_filename = self.save_image(final_rgb, "merged", "character_in_scene")
            print(f"✅ Images merged successfully: {merged_filename}")
            
            return merged_filename
            
        except Exception as e:
            print(f"❌ Image merging failed: {e}")
            return None

    def adjust_character_lighting(self, char_image, bg_image):
        """Adjust character lighting to better match background"""
        try:
            # Sample background lighting
            bg_sample = bg_image.resize((100, 100))  # Small sample for analysis
            bg_array = np.array(bg_sample)
            bg_brightness = np.mean(bg_array)
            
            # Adjust character brightness accordingly
            enhancer = ImageEnhance.Brightness(char_image)
            if bg_brightness < 100:  # Dark background
                adjusted = enhancer.enhance(0.8)  # Slightly darker character
            elif bg_brightness > 180:  # Bright background
                adjusted = enhancer.enhance(1.1)  # Slightly brighter character
            else:
                adjusted = char_image  # No adjustment needed
            
            return adjusted
            
        except Exception as e:
            print(f"❌ Lighting adjustment failed: {e}")
            return char_image

    def analyze_story_for_scene(self, story_text):
        """Analyze the complete story to extract the best scene for background"""
        try:
            print("📖 Analyzing story for scene extraction...")
            
            # Split story into sentences
            sentences = re.split(r'[.!?]+', story_text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
            
            # Keywords that indicate good scene descriptions
            scene_keywords = [
                'forest', 'mountain', 'castle', 'city', 'beach', 'desert', 'valley', 'hill',
                'room', 'house', 'building', 'street', 'park', 'garden', 'field', 'meadow',
                'night', 'day', 'sunset', 'sunrise', 'moonlight', 'darkness', 'light',
                'river', 'lake', 'ocean', 'cave', 'cliff', 'bridge', 'tower', 'village',
                'trees', 'flowers', 'grass', 'snow', 'rain', 'clouds', 'sky', 'stars',
                'ancient', 'medieval', 'modern', 'futuristic', 'magical', 'mysterious'
            ]
            
            # Score sentences based on scene content
            scene_scores = []
            for sentence in sentences:
                score = 0
                sentence_lower = sentence.lower()
                
                # Count scene keywords
                for keyword in scene_keywords:
                    if keyword in sentence_lower:
                        score += 1
                
                # Prefer longer descriptions
                if len(sentence) > 50:
                    score += 1
                
                # Avoid sentences with too many character references
                character_words = ['he', 'she', 'they', 'him', 'her', 'them', 'his', 'hers']
                char_count = sum(1 for word in character_words if word in sentence_lower)
                if char_count > 3:
                    score -= 1
                
                scene_scores.append((score, sentence))
            
            # Get top scoring sentences
            scene_scores.sort(reverse=True)
            best_sentences = [sent for score, sent in scene_scores[:3] if score > 0]
            
            if best_sentences:
                # Combine top sentences for richer scene description
                scene_description = '. '.join(best_sentences)
                print(f"📋 Extracted scene: {scene_description[:100]}...")
                return scene_description
            else:
                # Fallback to first substantial paragraph
                paragraphs = story_text.split('\n\n')
                for para in paragraphs:
                    if len(para.strip()) > 100:
                        return para.strip()
                
                return story_text[:300]  # Last resort
                
        except Exception as e:
            print(f"❌ Story analysis failed: {e}")
            return story_text[:300]

    def extract_character_info(self, character_data):
        """Create image prompt from character data"""
        if not character_data:
            print("❌ No character data provided")
            return None
        
        print(f"📋 Character data keys: {list(character_data.keys())}")
        
        # Build character image prompt - focus on full body with plain background
        name = character_data.get('name', 'person')
        appearance = character_data.get('physical_appearance', 'young person')
        age = character_data.get('age', 'young')
        occupation = character_data.get('occupation', '')
        
        # Create detailed character prompt optimized for background removal
        character_prompt = f"full body portrait of {name}, {appearance}, {age} years old, {occupation}, standing confidently, plain white background, studio lighting, high quality digital art, detailed character design, centered composition"
        
        print(f"🎭 Character prompt: {character_prompt}")
        return character_prompt

    def extract_story_scene(self, story_text, user_prompt):
        """Extract key scene from story for background image generation - NO CHARACTERS"""
        if not story_text:
            print("❌ No story text provided")
            return None
        
        print(f"📖 Analyzing story for background scene...")
        
        # Use advanced story analysis
        scene_description = self.analyze_story_for_scene(story_text)
        
        # Clean scene description to remove character references
        cleaned_scene = self.remove_character_references(scene_description)
        
        # Create environment-focused prompt
        scene_prompt = f"cinematic landscape environment: {cleaned_scene}, no people, no characters, no humans, empty scene, atmospheric lighting, detailed background art, high quality digital painting, wide shot"
        
        print(f"🎬 Background scene prompt: {scene_prompt[:100]}...")
        return scene_prompt

    def remove_character_references(self, text):
        """Remove character references from scene description"""
        # Replace common character references
        character_replacements = {
            r'\b(he|she|they|him|her|them|his|hers|their)\b': '',
            r'\b(the (boy|girl|man|woman|person|character))\b': '',
            r'\b(Alex|protagonist|hero|heroine)\b': '',
            r'\b(walked|running|standing|sitting|looking|watching)\b': '',
        }
        
        cleaned_text = text
        for pattern, replacement in character_replacements.items():
            cleaned_text = re.sub(pattern, replacement, cleaned_text, flags=re.IGNORECASE)
        
        # Clean up extra spaces and punctuation
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        cleaned_text = re.sub(r'\s*,\s*,', ',', cleaned_text)
        
        return cleaned_text.strip()

    def parse_story_file(self, file_path):
        """Parse story file and extract character data and story text"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                story_data = f.read()
            
            print(f"📊 File content length: {len(story_data)} characters")
            
            character_data = None
            story_text = None
            
            # Split the content to find CHARACTER and STORY sections
            if "CHARACTER:\n" in story_data and "STORY:\n" in story_data:
                print("🔍 Found CHARACTER and STORY sections")
                
                # Extract character JSON
                char_start = story_data.find("CHARACTER:\n") + len("CHARACTER:\n")
                char_end = story_data.find("\n\nSTORY:\n")
                
                if char_end > char_start:
                    char_json = story_data[char_start:char_end].strip()
                    print(f"📝 Character JSON preview: {char_json[:100]}...")
                    
                    try:
                        character_data = json.loads(char_json)
                        print(f"✅ Character data parsed: {character_data.get('name', 'Unknown')}")
                    except json.JSONDecodeError as e:
                        print(f"❌ JSON decode error: {e}")
                        print(f"📄 Problematic JSON: {char_json}")
                
                # Extract story text
                story_start = story_data.find("\n\nSTORY:\n") + len("\n\nSTORY:\n")
                story_text = story_data[story_start:].strip()
                print(f"📖 Story text length: {len(story_text)}")
            else:
                print("❌ Could not find CHARACTER or STORY sections in file")
                print(f"📄 File content preview: {story_data[:300]}")
            
            return character_data, story_text
            
        except Exception as e:
            print(f"❌ Error parsing story file: {e}")
            return None, None

    def generate_images_for_story(self, file_path, user_prompt):
        """Generate character, background, and merged images from a story file"""
        character_image = None
        background_image = None
        merged_image = None
        character_info = None
        story_scene = None
        character_data = None
        
        # Parse the story file
        parsed_character_data, story_text = self.parse_story_file(file_path)
        character_data = parsed_character_data
        
        # Generate character image
        if character_data:
            print("🎨 Starting character image generation...")
            character_prompt = self.extract_character_info(character_data)
            if character_prompt:
                char_img = self.generate_image(character_prompt)
                if char_img:
                    character_image = self.save_image(char_img, "character", character_data.get('name', 'character'))
                    character_info = character_prompt
                    print(f"✅ Character image complete: {character_image}")
        
        # Generate background scene image
        if story_text:
            print("🎬 Starting background scene generation...")
            scene_prompt = self.extract_story_scene(story_text, user_prompt)
            if scene_prompt:
                bg_img = self.generate_image(scene_prompt)
                if bg_img:
                    background_image = self.save_image(bg_img, "background", user_prompt)
                    story_scene = scene_prompt
                    print(f"✅ Background image complete: {background_image}")
        
        # Merge character and background if both exist
        if character_image and background_image:
            print("🔄 Starting advanced image merging...")
            merged_image = self.merge_character_background(character_image, background_image)
            if merged_image:
                print(f"✅ Merged image complete: {merged_image}")
        
        return {
            'character_image': character_image,
            'story_image': background_image,
            'merged_image': merged_image,
            'character_info': character_info,
            'story_scene': story_scene,
            'character_data': character_data
        }