from django.shortcuts import render
from .content_generator import ContentGenerator
from .image_generator import ImageGenerator
import os
import json

generator = ContentGenerator()
image_gen = ImageGenerator()

def home(request):
    story_data = None
    story_content = None
    file_path = None
    character_image = None
    story_image = None
    merged_image = None
    character_info = None
    story_scene = None
    character_data = None
    prompt = ""

    if request.method == "POST":
        prompt = request.POST.get("prompt")
        print(f"🚀 Processing prompt: {prompt}")

        # Generate story and character
        result = generator.generate_complete_content(prompt)

        # Get the latest file from generated_stories/
        files = sorted(
            [f for f in os.listdir("generated_stories") if f.endswith(".txt")],
            key=lambda x: os.path.getctime(os.path.join("generated_stories", x)),
            reverse=True
        )

        if files:
            file_path = os.path.join("generated_stories", files[0])
            with open(file_path, "r", encoding="utf-8") as f:
                story_data = f.read()
            
            # Extract story content for display
            story_content = extract_story_content(story_data)

            # Generate images for the story
            image_results = image_gen.generate_images_for_story(file_path, prompt)
            character_image = image_results['character_image']
            story_image = image_results['story_image']
            merged_image = image_results['merged_image']
            character_info = image_results['character_info']
            story_scene = image_results['story_scene']
            character_data = image_results['character_data']

            print(f"🏁 Images generated - Character: {character_image}, Background: {story_image}, Merged: {merged_image}")

    return render(request, "home.html", {
        "story_data": story_data,
        "story_content": story_content,
        "file_path": file_path.replace("\\", "/") if file_path else None,
        "character_image": character_image,
        "story_image": story_image,
        "merged_image": merged_image,
        "character_info": character_info,
        "story_scene": story_scene,
        "character_data": character_data,
        "prompt": prompt
    })

def extract_story_content(story_data):
    """Extract just the story text from the full file content"""
    try:
        if "\n\nSTORY:\n" in story_data:
            story_start = story_data.find("\n\nSTORY:\n") + len("\n\nSTORY:\n")
            story_text = story_data[story_start:].strip()
            return story_text
        else:
            # If no STORY section found, return a portion of the content
            return story_data
    except Exception as e:
        print(f"❌ Error extracting story content: {e}")
        return story_data