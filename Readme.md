# AI Story & Image Generator

A Django-based web application that generates complete stories with matching visual content. Users input a story prompt, and the system creates detailed characters, narratives, and corresponding images with advanced background removal and scene composition.

## Features

- **AI-Powered Story Generation**: Creates detailed narratives with character development
- **Character Profile Creation**: Generates comprehensive character information including appearance, personality, and background
- **Visual Content Generation**: 
  - Character portraits with clean backgrounds
  - Environmental scene backgrounds
  - Advanced character-background composition with smart background removal
- **Story Analysis**: Intelligently extracts environmental details from narratives for accurate scene generation
- **File Management**: Saves complete stories with character data in structured text files
- **Responsive Web Interface**: Clean, modern UI with tabbed content display

## Technology Stack

- **Backend**: Django (Python web framework)
- **AI Content**: NVIDIA NeMo API for text generation
- **Image Generation**: Pollinations.ai API
- **Image Processing**: PIL (Python Imaging Library) with advanced background removal
- **Frontend**: HTML5, CSS3, JavaScript with modern responsive design
- **Image Analysis**: NumPy for advanced color analysis and masking

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Internet connection for API access

### Setup Instructions

1. **Clone or download the project files**
   ```bash
   # If using git
   git clone <repository-url>
   cd ai-story-generator
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Django settings**
   ```bash
   # Create Django project if needed
   django-admin startproject ai_story_generator .
   cd ai_story_generator
   python manage.py startapp story_app
   ```

5. **Set up directories**
   ```bash
   mkdir media/generated_images
   mkdir generated_stories
   ```

6. **Configure Django settings.py**
   Add to your Django settings:
   ```python
   INSTALLED_APPS = [
       # ... other apps
       'story_app',
   ]
   
   import os
   MEDIA_URL = '/media/'
   MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
   
   # Add static files configuration
   STATIC_URL = '/static/'
   ```

7. **Update URLs configuration**
   In your main `urls.py`:
   ```python
   from django.conf import settings
   from django.conf.urls.static import static
   from story_app import views
   
   urlpatterns = [
       path('admin/', admin.site.urls),
       path('', views.home, name='home'),
   ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
   ```

8. **Run migrations and start server**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## File Structure

```
ai-story-generator/
├── ai_story_generator/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── story_app/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── content_generator.py
│   ├── image_generator.py
│   ├── models.py
│   ├── views.py
│   └── templates/
│       └── home.html
├── media/
│   └── generated_images/
├── generated_stories/
├── requirements.txt
├── README.md
└── manage.py
```

## Usage

1. **Start the application**
   ```bash
   python manage.py runserver
   ```

2. **Access the web interface**
   Open your browser and navigate to `http://localhost:8000`

3. **Generate content**
   - Enter a story prompt (e.g., "A young wizard discovers a magical portal")
   - Click "Create Story & Visuals"
   - Wait for the AI to generate:
     - Character profile and details
     - Complete narrative story
     - Character portrait image
     - Environmental background scene
     - Merged composition image

4. **View and download**
   - Browse character details in the "Character Profile" tab
   - Read the full story in the "Generated Story" tab
   - Download the complete text file with all content

## API Configuration

### NVIDIA NeMo API
The application uses NVIDIA's NeMo API for text generation. The API key is pre-configured, but you may need to replace it with your own:

1. Visit [NVIDIA NGC](https://catalog.ngc.nvidia.com/)
2. Create an account and generate an API key
3. Replace the API key in `content_generator.py`:
   ```python
   api_key="YOUR_NVIDIA_API_KEY_HERE"
   ```

### Pollinations.ai
Uses the free Pollinations.ai API for image generation. No API key required.

## Advanced Features

### Background Removal Technology
- **Color Analysis**: Detects background colors from image corners
- **Edge Detection**: Uses PIL filters for precise edge identification
- **Smart Masking**: Creates gradual transparency masks
- **Lighting Adjustment**: Matches character lighting to background scenes

### Story Analysis Engine
- **Scene Extraction**: Identifies environmental descriptions in narratives
- **Character Filtering**: Removes character references from scene descriptions
- **Keyword Detection**: Recognizes location and atmosphere keywords
- **Sentence Scoring**: Ranks content based on visual descriptiveness

### Content Generation Pipeline
1. **Text Generation**: Character creation followed by story writing
2. **Image Analysis**: Story parsing for visual elements
3. **Character Rendering**: Portrait generation with clean backgrounds
4. **Scene Creation**: Environment rendering without characters
5. **Composition**: Advanced merging with background removal

## Troubleshooting

### Common Issues

**Images not displaying:**
- Check that the `media/generated_images/` directory exists
- Verify internet connection for image generation APIs
- Ensure proper file permissions

**API errors:**
- Verify NVIDIA API key is valid and has sufficient credits
- Check internet connection
- Review API rate limits

**Story formatting issues:**
- Ensure `|linebreaksbr` filter is used in templates
- Check that story content contains proper line breaks

**Background removal not working:**
- Verify NumPy is installed (`pip install numpy`)
- Check that character images have sufficient contrast
- Review image quality and resolution

### Performance Optimization

- **Image Size**: Default 512x512 provides good balance of quality and speed
- **Story Length**: Optimal range is 600-900 words for best scene extraction
- **Cache Management**: Clear `media/generated_images/` periodically
- **File Cleanup**: Remove old files from `generated_stories/` as needed

## Contributing

This is a complete, functional application. For modifications:

1. **Content Generation**: Modify prompts in `content_generator.py`
2. **Image Processing**: Adjust algorithms in `image_generator.py`
3. **UI/UX**: Update templates and CSS in `home.html`
4. **API Integration**: Add new services in respective generator files

## License

This project is provided as-is for educational and development purposes. Please ensure compliance with API terms of service:
- NVIDIA NeMo API: Check NVIDIA's terms
- Pollinations.ai: Review their usage policies

## Support

For technical issues:
1. Check the troubleshooting section above
2. Verify all dependencies are installed correctly
3. Ensure proper API configuration
4. Review Django logs for detailed error information

The application is designed to be self-contained and should work out of the box with minimal configuration.