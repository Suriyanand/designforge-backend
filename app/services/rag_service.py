"""
RAG Service for Code Pattern Retrieval
Stores and retrieves high-quality code examples
UPDATED for ChromaDB new API
"""
import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os

class RAGService:
    """Retrieval-Augmented Generation for code patterns"""
    
    def __init__(self):
        # NEW ChromaDB API - Use PersistentClient instead
        self.client = chromadb.PersistentClient(path="./chroma_db")
        
        # Initialize embedding model
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection("code_patterns")
            print("✅ Loaded existing code patterns collection")
        except:
            self.collection = self.client.create_collection("code_patterns")
            print("✅ Created new code patterns collection")
            self._initialize_patterns()
    
    def _initialize_patterns(self):
        """Load initial high-quality code patterns"""
        patterns = [
            # Frontend Patterns
            {
                "id": "react_hero_section",
                "category": "frontend",
                "description": "Modern hero section with gradient background and CTA",
                "tags": ["react", "hero", "landing-page", "tailwind"],
                "code": """export default function Hero() {
  return (
    <section className="relative min-h-screen flex items-center justify-center bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-500">
      <div className="absolute inset-0 bg-black opacity-10"></div>
      <div className="relative z-10 text-center px-4 max-w-5xl mx-auto">
        <h1 className="text-6xl md:text-8xl font-bold text-white mb-6 leading-tight">
          Build Something Amazing
        </h1>
        <p className="text-xl md:text-2xl text-white/90 mb-8 max-w-3xl mx-auto">
          Transform your ideas into reality with our powerful platform
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <button className="px-8 py-4 bg-white text-indigo-600 rounded-lg font-semibold hover:bg-gray-100 transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-1">
            Get Started Free
          </button>
          <button className="px-8 py-4 bg-transparent border-2 border-white text-white rounded-lg font-semibold hover:bg-white hover:text-indigo-600 transition-all">
            Watch Demo
          </button>
        </div>
      </div>
    </section>
  );
}"""
            },
            {
                "id": "react_navbar_responsive",
                "category": "frontend",
                "description": "Responsive navbar with mobile menu",
                "tags": ["react", "navbar", "responsive", "mobile-menu"],
                "code": """'use client';
import { useState } from 'react';
import { Menu, X } from 'lucide-react';

export default function Navbar() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <nav className="bg-white shadow-md sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center">
            <span className="text-2xl font-bold text-indigo-600">Brand</span>
          </div>
          <div className="hidden md:flex items-center space-x-8">
            <a href="#home" className="text-gray-700 hover:text-indigo-600 transition-colors">Home</a>
            <a href="#features" className="text-gray-700 hover:text-indigo-600 transition-colors">Features</a>
            <button className="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700">
              Sign In
            </button>
          </div>
          <button onClick={() => setIsOpen(!isOpen)} className="md:hidden">
            {isOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
        {isOpen && (
          <div className="md:hidden py-4 space-y-4">
            <a href="#home" className="block">Home</a>
            <a href="#features" className="block">Features</a>
          </div>
        )}
      </div>
    </nav>
  );
}"""
            },
            {
                "id": "react_contact_form",
                "category": "frontend",
                "description": "Contact form with validation",
                "tags": ["react", "form", "validation", "contact"],
                "code": """'use client';
import { useState } from 'react';

export default function ContactForm() {
  const [formData, setFormData] = useState({ name: '', email: '', message: '' });
  const [errors, setErrors] = useState({});

  const validate = () => {
    const newErrors = {};
    if (!formData.name.trim()) newErrors.name = 'Name is required';
    if (!formData.email.trim() || !/\\S+@\\S+\\.\\S+/.test(formData.email)) {
      newErrors.email = 'Valid email is required';
    }
    if (!formData.message.trim()) newErrors.message = 'Message is required';
    return newErrors;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const newErrors = validate();
    if (Object.keys(newErrors).length === 0) {
      // Submit form
      console.log('Submitted:', formData);
    } else {
      setErrors(newErrors);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-md mx-auto space-y-4">
      <div>
        <label className="block text-sm font-medium mb-2">Name</label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500"
        />
        {errors.name && <p className="text-red-500 text-sm mt-1">{errors.name}</p>}
      </div>
      <button type="submit" className="w-full bg-indigo-600 text-white py-3 rounded-lg">
        Send Message
      </button>
    </form>
  );
}"""
            },
            # Backend Patterns
            {
                "id": "fastapi_crud_endpoints",
                "category": "backend",
                "description": "RESTful CRUD endpoints with validation",
                "tags": ["fastapi", "crud", "rest-api", "pydantic"],
                "code": """from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from uuid import UUID, uuid4

app = FastAPI()

class ItemBase(BaseModel):
    name: str
    description: str = None
    price: float

class Item(ItemBase):
    id: UUID

items_db = {}

@app.post("/items", response_model=Item, status_code=201)
async def create_item(item: ItemBase):
    item_id = uuid4()
    new_item = Item(id=item_id, **item.dict())
    items_db[item_id] = new_item
    return new_item

@app.get("/items", response_model=List[Item])
async def list_items(skip: int = 0, limit: int = 100):
    items = list(items_db.values())
    return items[skip : skip + limit]

@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: UUID):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]"""
            },
            {
                "id": "fastapi_authentication",
                "category": "backend",
                "description": "JWT authentication with login",
                "tags": ["fastapi", "auth", "jwt", "security"],
                "code": """from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt

app = FastAPI()
SECRET_KEY = "your-secret-key"
pwd_context = CryptContext(schemes=["bcrypt"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class User(BaseModel):
    username: str
    email: str

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm="HS256")

@app.post("/token")
async def login(username: str, password: str):
    # Verify credentials (simplified)
    access_token = create_access_token(data={"sub": username})
    return {"access_token": access_token, "token_type": "bearer"}"""
            },
            # Database Patterns
            {
                "id": "postgres_users_schema",
                "category": "database",
                "description": "User authentication table schema",
                "tags": ["postgresql", "users", "auth", "schema"],
                "code": """CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);

INSERT INTO users (username, email, password_hash, full_name) VALUES
    ('admin', 'admin@example.com', '$2b$12$...', 'Admin User');"""
            },
            {
                "id": "postgres_contacts_schema",
                "category": "database",
                "description": "Contact form submissions schema",
                "tags": ["postgresql", "contacts", "forms"],
                "code": """CREATE TABLE contacts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending'
);

CREATE INDEX idx_contacts_email ON contacts(email);
CREATE INDEX idx_contacts_created_at ON contacts(created_at DESC);"""
            },
        ]
        
        # Add patterns to collection
        for pattern in patterns:
            self.add_pattern(
                pattern_id=pattern["id"],
                code=pattern["code"],
                description=pattern["description"],
                category=pattern["category"],
                tags=pattern["tags"]
            )
        
        print(f"✅ Initialized {len(patterns)} code patterns")
    
    def add_pattern(self, pattern_id: str, code: str, description: str, 
                    category: str, tags: List[str]):
        """Add a code pattern to the database"""
        # Create embedding from description + tags
        text_to_embed = f"{description}. Tags: {', '.join(tags)}"
        embedding = self.embedder.encode(text_to_embed).tolist()
        
        # Store in ChromaDB
        self.collection.add(
            ids=[pattern_id],
            embeddings=[embedding],
            documents=[code],
            metadatas=[{
                "description": description,
                "category": category,
                "tags": ",".join(tags)
            }]
        )
    
    def search_patterns(self, query: str, category: str = None, 
                        n_results: int = 3) -> List[Dict]:
        """
        Search for relevant code patterns
        
        Args:
            query: Natural language description
            category: Filter by category
            n_results: Number of results
            
        Returns:
            List of relevant code patterns
        """
        # Create query embedding
        query_embedding = self.embedder.encode(query).tolist()
        
        # Search with optional category filter
        where_filter = {"category": category} if category else None
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )
        
        # Format results
        patterns = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                patterns.append({
                    "id": results['ids'][0][i],
                    "code": results['documents'][0][i],
                    "description": results['metadatas'][0][i]['description'],
                    "category": results['metadatas'][0][i]['category'],
                    "tags": results['metadatas'][0][i]['tags'].split(','),
                    "relevance": 1 - results['distances'][0][i]
                })
        
        return patterns
    
    def get_stats(self) -> Dict:
        """Get statistics about the pattern database"""
        count = self.collection.count()
        return {
            "total_patterns": count,
            "status": "healthy" if count > 0 else "empty"
        }

# Global instance
_rag_service = None

def get_rag_service() -> RAGService:
    """Get or create RAG service instance"""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service