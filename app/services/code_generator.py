"""
Code Generation Service using Google Gemini
Converts design analysis into production-ready code
NOW WITH RAG ENHANCEMENT!
"""
import google.generativeai as genai
from app.config import get_settings
from app.models import GeneratedCode, CodeGenerationResponse
import json
from app.services.rag_service import get_rag_service

settings = get_settings()
genai.configure(api_key=settings.gemini_api_key)

class CodeGeneratorService:
    """Service for generating full-stack code from design analysis"""
    
    def __init__(self):
        # Use Gemini 2.5 Flash - FREE tier (1500/day)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        print("✅ Code generator initialized with gemini-2.5-flash")
    
    async def generate_full_stack(
        self, 
        design_analysis: dict, 
        requirements: str = None
    ) -> CodeGenerationResponse:
        """
        Generate complete full-stack application code
        NOW WITH RAG ENHANCEMENT for better quality!
        
        Args:
            design_analysis: Structured analysis from vision service
            requirements: Additional user requirements
            
        Returns:
            CodeGenerationResponse with frontend, backend, database code
        """
        try:
            print("🎨 Starting code generation with RAG enhancement...")
            
            # STEP 1: Retrieve relevant patterns from RAG
            rag = get_rag_service()
            
            # Search for relevant patterns based on page type and components
            page_type = design_analysis.get('page_type', 'general')
            components = [c.get('type', '') for c in design_analysis.get('components', [])]
            
            search_query = f"{page_type} page with {', '.join(components[:5])}"
            
            print(f"🔍 Searching RAG for: {search_query}")
            
            frontend_patterns = rag.search_patterns(
                query=search_query,
                category="frontend",
                n_results=2
            )
            
            backend_patterns = rag.search_patterns(
                query=f"API for {page_type}",
                category="backend",
                n_results=1
            )
            
            database_patterns = rag.search_patterns(
                query=f"database schema for {page_type}",
                category="database",
                n_results=1
            )
            
            print(f"✅ Retrieved {len(frontend_patterns)} frontend patterns")
            print(f"✅ Retrieved {len(backend_patterns)} backend patterns")
            print(f"✅ Retrieved {len(database_patterns)} database patterns")
            
            # STEP 2: Build enhanced prompt with RAG examples
            example_code = ""
            
            if frontend_patterns:
                example_code += "\n\n=== HIGH-QUALITY FRONTEND EXAMPLES ===\n"
                for i, pattern in enumerate(frontend_patterns, 1):
                    example_code += f"\nExample {i}: {pattern['description']}\n"
                    example_code += f"```typescript\n{pattern['code'][:800]}\n```\n"
            
            if backend_patterns:
                example_code += "\n\n=== BACKEND PATTERNS ===\n"
                for i, pattern in enumerate(backend_patterns, 1):
                    example_code += f"\nExample {i}: {pattern['description']}\n"
                    example_code += f"```python\n{pattern['code'][:800]}\n```\n"
            
            if database_patterns:
                example_code += "\n\n=== DATABASE SCHEMA EXAMPLES ===\n"
                for i, pattern in enumerate(database_patterns, 1):
                    example_code += f"\nExample {i}: {pattern['description']}\n"
                    example_code += f"```sql\n{pattern['code'][:500]}\n```\n"
            
            # STEP 3: Generate code with enhanced prompt
            # Enhanced prompt with RAG examples
            prompt = f"""You are a PIXEL-PERFECT front-end developer. Your job is to REPLICATE the design EXACTLY.

DESIGN ANALYSIS (THIS IS WHAT YOU MUST REPLICATE):
{json.dumps(design_analysis, indent=2)}

{f"Additional Requirements: {requirements}" if requirements else ""}

{example_code}

CRITICAL REPLICATION RULES:

1. **USE EXACT COLORS** from color_scheme array:
   - Background: {design_analysis.get('color_scheme', [])[0] if design_analysis.get('color_scheme') else '#FFFFFF'}
   - DO NOT use generic Tailwind colors like "indigo-600" unless they match
   - Use inline styles or custom CSS for exact color matches

2. **INCLUDE EXACT TEXT** from components:
   - Headings: Use the exact heading text from the analysis
   - Buttons: Use the exact button text
   - Navigation: Use the exact nav items
   - DO NOT write "Your Brand" or "Click Here" - use what you see!

3. **MATCH LAYOUT STRUCTURE**:
   - If image is on left, content on right → Create 2-column layout
   - If image is background → Use background-image
   - If image is above text → Stack vertically
   - Follow the exact layout described

4. **REPLICATE VISUAL STYLE**:
   - If dark theme → Use dark backgrounds
   - If light theme → Use white/light backgrounds
   - If minimal → Lots of whitespace
   - If corporate → Professional styling
   - Match the design_style: {design_analysis.get('design_style', 'modern')}

5. **RECREATE ALL COMPONENTS**:
   For each component in the analysis, create the corresponding HTML/JSX:
   - navbar → <nav> with exact menu items
   - hero → <section> with exact headings
   - image → <img> or background with matching description
   - button → <button> with exact text
   - form → <form> with exact fields

6. **HANDLE IMAGES**:
   - If analysis mentions "office workspace", use placeholder like: https://images.unsplash.com/photo-1497366216548-37526070297c?w=800
   - If "laptop", use: https://images.unsplash.com/photo-1484788984921-03950022c9ef?w=800
   - If "abstract/pattern", create with CSS gradients or use appropriate unsplash
   - Match the position (left/right/background) exactly

EXAMPLE TRANSFORMATION:

Input Analysis:
{{
  "components": [
    {{"type": "hero", "content": {{"heading": "Welcome To TNCIA"}}, "styling": "dark background, purple accent"}}
  ],
  "color_scheme": ["#0A1929", "#8B5CF6", "#FFFFFF"]
}}

Your Output Should Be:
```tsx
<section className="min-h-screen" style={{{{ backgroundColor: '#0A1929' }}}}>
  <h1 className="text-6xl font-bold text-white">
    Welcome To <span style={{{{ color: '#8B5CF6' }}}}>TNCIA</span>
  </h1>
</section>
```

NOW GENERATE THE CODE:

Return JSON with this structure:
{{
  "frontend": {{
    "app/page.tsx": "// EXACT REPLICATION of the design",
    "app/layout.tsx": "// Standard layout",
    "app/globals.css": "// Custom colors and styles",
    "next.config.mjs": "// Image config",
    "tailwind.config.ts": "// Tailwind with custom colors",
    "postcss.config.mjs": "// PostCSS",
    "tsconfig.json": "// TypeScript config",
    "package.json": "// Dependencies"
  }},
  "backend": {{
    "main.py": "# FastAPI",
    "models.py": "# Pydantic models",
    "requirements.txt": "# Dependencies"
  }},
  "database": {{
    "schema.sql": "-- PostgreSQL schema"
  }}
}}

QUALITY CHECKLIST:
✅ All exact text from analysis is in the code
✅ Colors match the color_scheme array
✅ Layout structure matches the description
✅ Images are positioned correctly
✅ Style (dark/light/minimal) matches
✅ All navigation items are present
✅ Buttons have exact text
✅ Visual hierarchy matches (large headings, etc.)

Return ONLY the JSON, no markdown.
"""
            
            # STEP 4: Generate code with Gemini
            print("🤖 Generating code with AI...")
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.4,  # Balanced between consistency and creativity
                    max_output_tokens=8000,  # Maximum for Flash
                    top_p=0.95,
                    top_k=40,
                )
            )
            
            code_text = response.text
            print(f"✅ Generated {len(code_text)} characters with RAG enhancement")
            
            # STEP 5: Parse the combined response
            all_code = self._parse_code_response(code_text)
            
            # Extract each layer
            frontend_files = all_code.get('frontend', {})
            backend_files = all_code.get('backend', {})
            database_files = all_code.get('database', {})
            
            # Validate we got something
            if not frontend_files:
                print("⚠️ No frontend code generated, using fallback")
                frontend_files = self._get_fallback_frontend()
            
            if not backend_files:
                print("⚠️ No backend code generated, using fallback")
                backend_files = self._get_fallback_backend()
            
            if not database_files:
                print("⚠️ No database code generated, using fallback")
                database_files = self._get_fallback_database()
            
            # Generate deployment configs (static, no API call)
            deployment = self._get_deployment_configs()
            
            print("✅ Code generation complete with RAG enhancement!")
            
            return CodeGenerationResponse(
                frontend=GeneratedCode(
                    language="typescript",
                    framework="nextjs",
                    files=frontend_files
                ),
                backend=GeneratedCode(
                    language="python",
                    framework="fastapi",
                    files=backend_files
                ),
                database=GeneratedCode(
                    language="sql",
                    framework="postgresql",
                    files=database_files
                ),
                deployment=deployment
            )
            
        except Exception as e:
            print(f"❌ Code generation error: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def _parse_code_response(self, response_text: str) -> dict:
        """
        Parse JSON response from AI
        Handles markdown code blocks and malformed JSON
        """
        cleaned = response_text.strip()
        
        try:
            # Try direct JSON parse first
            return json.loads(cleaned)
            
        except json.JSONDecodeError:
            print("⚠️ Direct JSON parse failed, trying to extract...")
            
            # Try extracting from markdown code blocks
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
                    print("❌ Could not find JSON in response")
                    print(f"First 500 chars: {cleaned[:500]}")
                    return {}
            
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing failed: {e}")
                print(f"Attempted to parse: {json_str[:200]}...")
                return {}
    

    def _get_unsplash_image(description: str) -> str:
      """Get appropriate Unsplash image based on description"""
      image_map = {
          'office': 'https://images.unsplash.com/photo-1497366216548-37526070297c?w=1200',
          'workspace': 'https://images.unsplash.com/photo-1497366216548-37526070297c?w=1200',
          'laptop': 'https://images.unsplash.com/photo-1484788984921-03950022c9ef?w=1200',
          'desk': 'https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=1200',
          'plant': 'https://images.unsplash.com/photo-1463320726281-696a485928c7?w=1200',
          'window': 'https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=1200',
          'building': 'https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200',
          'city': 'https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=1200',
          'abstract': 'https://images.unsplash.com/photo-1557682224-5b8590cd9ec5?w=1200',
          'pattern': 'https://images.unsplash.com/photo-1557682260-96773eb01377?w=1200',
          'typewriter': 'https://images.unsplash.com/photo-1486312338219-ce68d2c6f44d?w=1200',
      }
      
      description_lower = description.lower()
      for keyword, url in image_map.items():
          if keyword in description_lower:
              return url
      
      # Default
      return 'https://images.unsplash.com/photo-1497366216548-37526070297c?w=1200'

    def _get_deployment_configs(self) -> dict:
        """Generate deployment configuration files (static, no API call)"""
        return {
            "docker-compose.yml": """version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
    depends_on:
      - backend
  
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/designforge
    depends_on:
      - db
  
  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=designforge
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
""",
            "Dockerfile.frontend": """FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]
""",
            "Dockerfile.backend": """FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
""",
            "vercel.json": """{
  "buildCommand": "npm run build",
  "outputDirectory": ".next",
  "framework": "nextjs",
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://your-backend.railway.app/api/:path*"
    }
  ]
}
""",
            "railway.toml": """[build]
builder = "NIXPACKS"

[deploy]
startCommand = "uvicorn main:app --host 0.0.0.0 --port $PORT"
restartPolicyType = "ON_FAILURE"
""",
            "README.md": """# DesignForge AI Generated Application

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)
- PostgreSQL 15+ (for database)
- Docker (optional, for containerized deployment)

### Setup

#### Frontend
```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:3000
```

#### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
# Runs on http://localhost:8000
```

#### Database
```bash
# Run the schema.sql file in your PostgreSQL database
psql -U user -d designforge -f database/schema.sql
```

### Docker Deployment
```bash
docker-compose up --build
```

### Production Deployment

#### Frontend (Vercel)
```bash
vercel deploy
```

#### Backend (Railway)
```bash
# Connect your GitHub repo to Railway
# It will auto-deploy using railway.toml config
```

## 📁 Project Structure
```
.
├── frontend/          # Next.js 14 application
│   ├── page.tsx      # Main page component
│   ├── layout.tsx    # Root layout
│   └── globals.css   # Tailwind styles
├── backend/          # FastAPI application
│   ├── main.py       # API entry point
│   └── models.py     # Data models
├── database/         # PostgreSQL schema
│   └── schema.sql    # Database tables
└── docker-compose.yml # Container orchestration
```

## 🛠️ Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python, Pydantic
- **Database**: PostgreSQL
- **Deployment**: Docker, Vercel, Railway

---

Generated by **DesignForge AI** 🎨✨
"""
        }
    
    def _get_fallback_frontend(self) -> dict:
        """Fallback frontend code if generation fails"""
        return {
            "page.tsx": """export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100">
      <div className="container mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold text-center mb-8">
          Welcome to Your App
        </h1>
        <p className="text-center text-gray-600">
          Generated by DesignForge AI
        </p>
      </div>
    </main>
  );
}
""",
            "layout.tsx": """export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
""",
            "globals.css": """@tailwind base;
@tailwind components;
@tailwind utilities;
"""
        }
    
    def _get_fallback_backend(self) -> dict:
        """Fallback backend code if generation fails"""
        return {
            "main.py": """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Generated API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "healthy"}
""",
            "models.py": """from pydantic import BaseModel

class HealthResponse(BaseModel):
    status: str
"""
        }
    
    def _get_fallback_database(self) -> dict:
        """Fallback database schema if generation fails"""
        return {
            "schema.sql": """-- Basic database schema
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
"""
        }