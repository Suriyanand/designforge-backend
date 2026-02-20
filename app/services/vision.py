"""
Vision service using Google Gemini 2.5
Analyzes design images and returns structured data
"""
import google.generativeai as genai
from PIL import Image
import io
import json
from app.config import get_settings
from app.models import DesignAnalysisResponse, ComponentInfo

settings = get_settings()

# Configure Gemini
genai.configure(api_key=settings.gemini_api_key)

class VisionService:
    """Service for analyzing design images"""
    
    def __init__(self):
        # Use Gemini 2.5 Flash - Best balance of speed and quality
        # Supports up to 1 million tokens!
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        print("✅ Vision service initialized with gemini-2.5-flash")
        
    async def analyze_design(self, image_bytes: bytes, requirements: str = None) -> DesignAnalysisResponse:
        """
        Analyze design image and return structured data
        
        Args:
            image_bytes: Raw image data
            requirements: Optional text requirements
            
        Returns:
            DesignAnalysisResponse with structured analysis
        """
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))
            print(f"📸 Loaded image: {image.size} ({image.format})")
            
            # Resize if too large (optimize for API)
            max_size = 2048
            if max(image.size) > max_size:
                ratio = max_size / max(image.size)
                new_size = tuple(int(dim * ratio) for dim in image.size)
                image = image.resize(new_size, Image.Resampling.LANCZOS)
                print(f"🔄 Resized to: {new_size}")
            
            # Create prompt
            prompt = self._create_analysis_prompt(requirements)
            
            # Call Gemini 2.5 with image
            print("🤖 Analyzing with Gemini 2.5 Flash...")
            response = self.model.generate_content(
                [prompt, image],
                generation_config=genai.GenerationConfig(
                    temperature=0.3,  # Lower = more consistent JSON
                    top_p=0.8,
                    top_k=40,
                    max_output_tokens=4096,  # 2.5 Flash supports more tokens
                )
            )
            
            # Get response text
            analysis_text = response.text
            print(f"✅ Received analysis: {len(analysis_text)} characters")
            
            # Extract JSON from response
            parsed_data = self._parse_analysis(analysis_text)
            print(f"✅ Parsed {len(parsed_data.get('components', []))} components")
            
            # Create response model
            return DesignAnalysisResponse(
                page_type=parsed_data.get('page_type', 'general'),
                layout=parsed_data.get('layout', 'flex'),
                components=[
                    ComponentInfo(**comp) 
                    for comp in parsed_data.get('components', [])
                ],
                color_scheme=parsed_data.get('color_scheme', []),
                responsive=parsed_data.get('responsive', True),
                analysis_text=analysis_text
            )
            
        except Exception as e:
            print(f"❌ Vision analysis error: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def _create_analysis_prompt(self, requirements: str = None) -> str:
        """Create detailed prompt for vision analysis"""
        base_prompt = """You are an expert UI/UX analyzer. Analyze this design image with EXTREME ATTENTION TO DETAIL.

Extract EVERY visual element you can see:

1. **EXACT LAYOUT STRUCTURE**:
   - Header position and style
   - Navigation menu items and their exact text
   - Content sections (hero, features, footer, etc.)
   - Sidebar presence and position
   - Grid or flex layout patterns

2. **EXACT COLOR SCHEME** (CRITICAL):
   - Background colors (primary, secondary, sections)
   - Text colors (headings, body, links)
   - Button colors (background, text, hover states)
   - Border colors
   - Accent colors
   - Provide EXACT hex codes by analyzing the image

3. **TYPOGRAPHY DETAILS**:
   - Heading sizes and weights (h1, h2, h3)
   - Body text size
   - Font styles (sans-serif, serif, monospace)
   - Letter spacing
   - Line heights

4. **ALL COMPONENTS** (with exact text content):
   - Navbar: {"type": "navbar", "items": ["Home", "About", "Contact"], "logo": "BrandName"}
   - Hero section: {"type": "hero", "heading": "exact heading text", "subheading": "exact subtext"}
   - Buttons: {"type": "button", "text": "exact button text", "style": "primary/secondary"}
   - Images: {"type": "image", "description": "what the image shows", "position": "left/right/center"}
   - Text blocks: {"type": "text", "content": "actual visible text"}
   - Forms: {"type": "form", "fields": ["Name", "Email", etc.]}
   - Cards: {"type": "card", "title": "card title", "description": "card text"}

5. **DESIGN STYLE**:
   - Is it minimal/modern/corporate/playful/dark/light?
   - Spacing: tight/normal/generous
   - Border radius: sharp/slightly rounded/very rounded
   - Shadows: none/subtle/prominent
   - Background: solid/gradient/image/pattern

6. **IMAGES & MEDIA**:
   - Where are images positioned?
   - What do the images show? (office, people, products, abstract, etc.)
   - Are images full-width/contained/background?

7. **SPECIFIC VISUAL EFFECTS**:
   - Gradients (direction, colors)
   - Shadows (box-shadow values)
   - Animations or hover effects visible
   - Overlays or filters on images

CRITICAL RULES:
- If you see text, include the EXACT text in your analysis
- If you see an image, describe what it shows (e.g., "office workspace with laptop and plant")
- If you see colors, provide the closest hex code match
- If navigation items are visible, list them exactly as shown
- DO NOT invent generic content - extract what you actually see

Return JSON in this EXACT format:
{
  "page_type": "landing_page|corporate|portfolio|blog|ecommerce|dashboard",
  "layout": "hero_with_navbar|sidebar_layout|grid_layout|single_column",
  "design_style": "minimal|modern|corporate|creative|dark|light",
  "color_scheme": ["#FFFFFF", "#000000", "#3B82F6", etc.],
  "typography": {
    "heading_style": "large bold sans-serif",
    "body_style": "medium regular sans-serif"
  },
  "components": [
    {
      "type": "navbar",
      "content": {"logo": "TNCIA", "items": ["History", "Contact", "Gallery", "Announcements", "Login"]},
      "styling": "white background, blue links",
      "position": "top"
    },
    {
      "type": "hero",
      "content": {"heading": "Welcome To TNCIA", "subheading": "16/20A, Nandhi Kovil Street..."},
      "styling": "large text, dark background, purple accent on TNCIA word",
      "position": "center"
    },
    {
      "type": "image",
      "content": {"description": "Modern office workspace with glass windows, laptop on desk, indoor plant"},
      "styling": "left side, takes 50% width",
      "position": "left"
    },
    {
      "type": "button",
      "content": {"text": "Route"},
      "styling": "purple background, white text, rounded corners",
      "position": "below address"
    }
  ],
  "specific_elements": {
    "background": "white | dark | gradient | image",
    "navbar_style": "transparent | solid | sticky",
    "hero_layout": "centered | split | full-width",
    "image_treatment": "none | overlay | blur | shadow"
  },
  "exact_text_content": [
    "Welcome To TNCIA",
    "16/20A, Nandhi Kovil Street Tiruchirapalli 620 002.",
    "Route"
  ]
}

ANALYZE THE IMAGE NOW and return ONLY the JSON object."""
        
        if requirements:
            base_prompt += f"\n\nUser's additional context:\n{requirements}\n\nStill return ONLY the JSON object."
            
        return base_prompt
    
    def _parse_analysis(self, analysis_text: str) -> dict:
        """
        Extract JSON from AI response
        Handles cases where AI adds markdown or extra text
        """
        # Clean the response
        cleaned = analysis_text.strip()
        
        try:
            # Try direct JSON parse
            return json.loads(cleaned)
            
        except json.JSONDecodeError:
            print("⚠️ JSON parse failed, trying to extract from markdown...")
            
            # Remove markdown code blocks
            if "```json" in cleaned:
                json_str = cleaned.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned:
                json_str = cleaned.split("```")[1].split("```")[0].strip()
            else:
                # Find JSON object boundaries
                start = cleaned.find('{')
                end = cleaned.rfind('}') + 1
                if start != -1 and end > start:
                    json_str = cleaned[start:end]
                else:
                    print("❌ Could not find JSON object in response")
                    print(f"First 200 chars: {cleaned[:200]}")
                    # Return safe default
                    return self._get_default_analysis()
            
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"❌ Still couldn't parse JSON: {e}")
                print(f"Attempted to parse: {json_str[:200]}...")
                return self._get_default_analysis()
    
    def _get_default_analysis(self) -> dict:
        """Return a safe default analysis structure"""
        return {
            "page_type": "general",
            "layout": "flex",
            "components": [
                {
                    "type": "container",
                    "label": "Main content area",
                    "position": "main",
                    "styling": "primary"
                }
            ],
            "color_scheme": ["#FFFFFF", "#000000", "#888888"],
            "responsive": True
        }