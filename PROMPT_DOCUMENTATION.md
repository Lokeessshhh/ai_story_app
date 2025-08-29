# AI Prompt Documentation

This document outlines the prompt engineering strategies used in the AI Story & Image Generator, providing detailed information about how the system creates consistent, high-quality content through carefully crafted prompts.

## Overview

The application uses two primary AI systems:
1. **NVIDIA NeMo API** for text generation (stories and character creation)
2. **Pollinations.ai API** for image generation (characters, scenes, and environments)

## Text Generation Prompts

### Character Generation Prompt Structure

**Objective**: Create detailed, consistent character profiles from user input

```python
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
```

**Key Design Principles**:
- **Structured Output**: Uses consistent field labels for reliable parsing
- **Contextual Relevance**: Links character to user's story prompt
- **Comprehensive Coverage**: Ensures all necessary character aspects are defined
- **Flexible Format**: Allows natural language responses while maintaining structure

**Parsing Strategy**:
- Uses regex pattern matching: `(Name|Age|Appearance|...):\s*(.*)`
- Handles multi-line responses with continuation logic
- Provides fallback values for missing fields
- Normalizes field names to database-friendly formats

### Story Generation Prompt Structure

**Objective**: Create engaging narratives that incorporate character details

**With Character Data**:
```python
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
```

**Without Character Data** (fallback):
```python
story_prompt = f"""
Write a compelling short story (600-900 words) based on: "{user_prompt}"

Include characters, dialogue, vivid scenes, and a complete story with beginning, middle, and end.
"""
```

**Key Design Elements**:
- **Word Count Specification**: Ensures appropriate length for scene analysis
- **Character Integration**: Uses generated character data for consistency
- **Structural Requirements**: Demands complete narrative arc
- **Descriptive Elements**: Requests vivid scenes for better image generation

## Image Generation Prompts

### Character Image Prompts

**Objective**: Generate character portraits suitable for background removal

```python
character_prompt = f"full body portrait of {name}, {appearance}, {age} years old, {occupation}, standing confidently, plain white background, studio lighting, high quality digital art, detailed character design, centered composition"
```

**Optimization Strategies**:
- **Background Specification**: "plain white background" enables easier removal
- **Pose Specification**: "standing confidently" provides consistent character positioning
- **Quality Keywords**: "high quality digital art" improves output resolution
- **Composition Control**: "centered composition" aids in background removal algorithms

### Environmental Scene Prompts

**Objective**: Create character-free backgrounds from story analysis

```python
scene_prompt = f"cinematic landscape environment: {cleaned_scene}, no people, no characters, no humans, empty scene, atmospheric lighting, detailed background art, high quality digital painting, wide shot"
```

**Character Exclusion Strategy**:
- **Explicit Negatives**: "no people, no characters, no humans"
- **Environment Focus**: "landscape environment", "background art"
- **Cinematic Quality**: "atmospheric lighting", "wide shot"
- **Scene Isolation**: "empty scene" ensures no character conflicts

## Advanced Story Analysis for Scene Generation

### Scene Extraction Algorithm

The system analyzes complete stories to identify the best environmental descriptions:

**Step 1: Sentence Segmentation**
```python
sentences = re.split(r'[.!?]+', story_text)
sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
```

**Step 2: Environmental Keyword Detection**
```python
scene_keywords = [
    'forest', 'mountain', 'castle', 'city', 'beach', 'desert', 'valley', 'hill',
    'room', 'house', 'building', 'street', 'park', 'garden', 'field', 'meadow',
    'night', 'day', 'sunset', 'sunrise', 'moonlight', 'darkness', 'light',
    'river', 'lake', 'ocean', 'cave', 'cliff', 'bridge', 'tower', 'village',
    'trees', 'flowers', 'grass', 'snow', 'rain', 'clouds', 'sky', 'stars',
    'ancient', 'medieval', 'modern', 'futuristic', 'magical', 'mysterious'
]
```

**Step 3: Sentence Scoring System**
- **+1 point** for each environmental keyword
- **+1 point** for sentences longer than 50 characters
- **-1 point** for excessive character references (he, she, they, etc.)

**Step 4: Character Reference Removal**
```python
character_replacements = {
    r'\b(he|she|they|him|her|them|his|hers|their)\b': '',
    r'\b(the (boy|girl|man|woman|person|character))\b': '',
    r'\b(Alex|protagonist|hero|heroine)\b': '',
    r'\b(walked|running|standing|sitting|looking|watching)\b': '',
}
```

## Prompt Engineering Best Practices

### Temperature and Sampling Settings

**Character Generation**:
- **Temperature**: 0.7 (balanced creativity and consistency)
- **Top-p**: 1.0 (full vocabulary access)
- **Max Tokens**: 1500 (sufficient for detailed profiles)

**Story Generation**:
- **Temperature**: 0.8 (higher creativity for narratives)
- **Top-p**: 1.0 (full creative expression)
- **Max Tokens**: 3000 (accommodates longer stories)

### Error Handling and Fallbacks

**Character Generation Fallbacks**:
```python
def _create_fallback_character(self, user_prompt):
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
```

## Image Prompt Optimization

### Background Removal Considerations

**Optimal Character Prompts**:
- Use consistent lighting terms: "studio lighting", "even lighting"
- Specify plain backgrounds: "white background", "neutral background"
- Request centered composition: "centered", "portrait orientation"
- Avoid complex backgrounds: avoid "detailed background", "scenic background"

**Environmental Scene Optimization**:
- Emphasize emptiness: "empty", "uninhabited", "no people"
- Request wide shots: "wide angle", "landscape view", "environmental shot"
- Focus on atmosphere: "atmospheric", "moody lighting", "cinematic"

### Prompt Length and Complexity

**Recommended Limits**:
- **Character prompts**: 20-30 words (specific but not overwhelming)
- **Scene prompts**: 25-35 words (descriptive but focused)
- **Avoid**: Contradictory instructions, overly complex descriptions

## Quality Assurance

### Content Validation

**Character Data Validation**:
```python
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
```

**Story Quality Checks**:
- Minimum length: 300 characters
- Maximum length: 5000 characters
- Contains narrative elements: dialogue, description, action

### API Response Handling

**Success Criteria**:
- Non-empty response from AI service
- Parseable character data in expected format
- Story content with reasonable length and structure

**Failure Recovery**:
- Retry with simplified prompts
- Use fallback character templates
- Log errors for prompt refinement

## Continuous Improvement

### Prompt Iteration Strategy

1. **Monitor Output Quality**: Track character consistency and story coherence
2. **A/B Test Variations**: Compare different prompt formulations
3. **User Feedback Integration**: Adjust based on generated content quality
4. **API Response Analysis**: Refine prompts based on common parsing failures

### Performance Metrics

- **Character Generation Success Rate**: Percentage of properly formatted character data
- **Story Coherence Score**: Narrative quality and structure assessment
- **Image Generation Alignment**: How well images match text descriptions
- **Background Removal Effectiveness**: Quality of character-background separation

This prompt engineering approach ensures consistent, high-quality content generation while maintaining flexibility for diverse user inputs and creative scenarios.