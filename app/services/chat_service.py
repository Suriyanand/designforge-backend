"""
AI Chat Service
Allows users to ask questions about their generated code
"""
import google.generativeai as genai
from app.config import get_settings
from typing import List, Dict

settings = get_settings()
genai.configure(api_key=settings.gemini_api_key)

class ChatService:
    """Service for AI chat about generated code"""
    
    def __init__(self):
        # Use Gemini 2.5 Flash for fast responses
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        print("✅ Chat service initialized with gemini-2.5-flash")
    
    async def chat_about_code(
        self,
        question: str,
        generated_code: Dict,
        chat_history: List[Dict] = None
    ) -> str:
        """
        Answer questions about generated code
        
        Args:
            question: User's question
            generated_code: The generated code for context
            chat_history: Previous conversation history
            
        Returns:
            AI response as string
        """
        try:
            # Build context from generated code
            code_context = self._build_code_context(generated_code)
            
            # Build conversation history
            conversation = []
            if chat_history:
                for msg in chat_history[-5:]:  # Last 5 messages for context
                    conversation.append({
                        'role': 'user' if msg['role'] == 'user' else 'model',
                        'parts': [msg['content']]
                    })
            
            # System prompt
            system_prompt = f"""You are a helpful AI coding assistant for DesignForge AI. 

You are helping a user understand and work with code that was auto-generated from a design.

GENERATED CODE CONTEXT:
{code_context}

Your role:
- Answer questions about the generated code
- Explain how components work
- Suggest improvements or modifications
- Help debug issues
- Provide code examples when helpful
- Be concise but thorough

Important:
- Reference specific files when answering (e.g., "In page.tsx...")
- Provide code snippets when showing how to modify something
- If asked about features not in the code, explain how to add them
- Be encouraging and supportive

User's question: {question}
"""
            
            # Generate response
            if conversation:
                # Continue existing chat
                chat = self.model.start_chat(history=conversation)
                response = chat.send_message(system_prompt)
            else:
                # New chat
                response = self.model.generate_content(
                    system_prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=0.7,  # Slightly creative for helpful responses
                        max_output_tokens=2000,
                    )
                )
            
            return response.text
            
        except Exception as e:
            print(f"❌ Chat error: {e}")
            return f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question."
    
    def _build_code_context(self, generated_code: Dict) -> str:
        """Build a concise context string from generated code"""
        context = "FRONTEND FILES:\n"
        for filename, code in generated_code.get('frontend', {}).get('files', {}).items():
            # Truncate very long files
            code_preview = code[:500] + "..." if len(code) > 500 else code
            context += f"\n--- {filename} ---\n{code_preview}\n"
        
        context += "\nBACKEND FILES:\n"
        for filename, code in generated_code.get('backend', {}).get('files', {}).items():
            code_preview = code[:500] + "..." if len(code) > 500 else code
            context += f"\n--- {filename} ---\n{code_preview}\n"
        
        context += "\nDATABASE FILES:\n"
        for filename, code in generated_code.get('database', {}).get('files', {}).items():
            code_preview = code[:300] + "..." if len(code) > 300 else code
            context += f"\n--- {filename} ---\n{code_preview}\n"
        
        return context

# Global instance
_chat_service = None

def get_chat_service() -> ChatService:
    """Get or create chat service instance"""
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService()
    return _chat_service