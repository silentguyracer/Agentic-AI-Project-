import os
import requests
import json
import re

# Try to import package clients
try:
    import google.generativeai as genai
    HAS_GEMINI_LIB = True
except ImportError:
    HAS_GEMINI_LIB = False

try:
    from openai import OpenAI
    HAS_OPENAI_LIB = True
except ImportError:
    HAS_OPENAI_LIB = False

def get_active_provider():
    """Determines which LLM provider to use based on env variables and local availability."""
    if os.environ.get("GOOGLE_API_KEY") and HAS_GEMINI_LIB:
        return "gemini"
    elif os.environ.get("OPENAI_API_KEY") and HAS_OPENAI_LIB:
        return "openai"
    
    # Only check Ollama if explicitly enabled to prevent slow timeouts in sandboxed environments
    if os.environ.get("OLLAMA_ENABLED", "").lower() == "true":
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=1)
            if response.status_code == 200:
                models = [m["name"] for m in response.json().get("models", [])]
                if any("tinyllama" in m for m in models):
                    return "ollama"
        except Exception:
            pass
        
    return "mock"

def query_llm(system_prompt: str, user_prompt: str) -> str:
    """Queries the active LLM provider with the given prompts."""
    provider = get_active_provider()
    
    if provider == "gemini":
        try:
            genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
            # Use gemini-1.5-flash as default
            model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                generation_config={"temperature": 0.1}
            )
            # Combine system prompt and user prompt
            full_prompt = f"{system_prompt}\n\nUser Query: {user_prompt}"
            response = model.generate_content(full_prompt)
            return response.text.strip()
        except Exception as e:
            print(f"[LLM] Gemini call failed: {e}. Falling back to mock.")
            provider = "mock"

    if provider == "openai":
        try:
            client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[LLM] OpenAI call failed: {e}. Falling back to mock.")
            provider = "mock"

    if provider == "ollama":
        try:
            response = requests.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": "tinyllama",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "options": {"temperature": 0.1},
                    "stream": False
                },
                timeout=5
            )
            if response.status_code == 200:
                return response.json()["message"]["content"].strip()
        except Exception as e:
            print(f"[LLM] Ollama call failed: {e}. Falling back to mock.")
            provider = "mock"

    # Fallback heuristic-based mock LLM
    if provider == "mock":
        return generate_mock_response(system_prompt, user_prompt)

def generate_mock_response(system_prompt: str, user_prompt: str) -> str:
    """A rule-based mock model that parses inputs and context to produce accurate, simulated responses."""
    # Check if the prompt is for intent classification
    if "classify" in system_prompt.lower() or "intent" in system_prompt.lower():
        # Match keywords in the user prompt
        text = user_prompt.lower()
        if any(w in text for w in ["pricing", "price", "plan", "subscription cost", "how much", "cost"]):
            return "Sales"
        elif any(w in text for w in ["password", "forgot", "profile", "update name", "activate", "deactivate"]):
            return "Account"
        elif any(w in text for w in ["crash", "error", "freeze", "upload", "installation", "setup"]):
            return "Technical"
        elif any(w in text for w in ["refund", "billing", "payment", "invoice", "charge"]):
            return "Billing"
        elif any(w in text for w in ["previous", "history", "last issue", "before", "past interaction"]):
            return "Memory"
        return "Sales" # Default fallback
    
    # Check if the prompt is for supervisor review
    if "supervisor" in system_prompt.lower() or "validate" in system_prompt.lower():
        # Retrieve the draft response
        draft_match = re.search(r"Draft Response:\s*(.*?)(?:\n\n|\Z)", user_prompt, re.DOTALL | re.IGNORECASE)
        draft = draft_match.group(1).strip() if draft_match else user_prompt
        
        # Check if the draft is valid
        is_polite = any(w in draft.lower() for w in ["hello", "thank you", "apologize", "sorry", "here is", "please"])
        if is_polite:
            return f"VALIDATED: {draft}"
        else:
            return f"VALIDATED: Hello, thank you for reaching out to ABC Technologies support. {draft}"

    # Agent Response Generation
    text = user_prompt.lower()
    
    # Extract RAG context if present in user prompt
    context_match = re.search(r"Retrieved Context:\s*(.*?)(?:\n\nUser Query|\Z)", user_prompt, re.DOTALL | re.IGNORECASE)
    context = context_match.group(1).strip() if context_match else ""
    
    if "pricing" in text or "sales" in system_prompt.lower():
        return (
            "Thank you for your interest in ABC Technologies! We offer the following pricing plans:\n"
            "- **Basic Plan**: $29/month ($23/month billed annually) for up to 5 users. Includes core business tools and standard support.\n"
            "- **Professional Plan**: $79/month ($63/month billed annually) for up to 20 users. Includes CRM, billing integration, and priority support.\n"
            "- **Enterprise Plan**: $199/month ($159/month billed annually) for unlimited users. Includes a dedicated manager, SSO security, and 24/7 support.\n"
            "- **Custom Plan**: Contact Sales for custom SLAs.\n"
            "All annual plans include a 20% discount. Please let us know if you would like to sign up!"
        )
        
    elif "password" in text or "forgot" in text or "account" in system_prompt.lower():
        return (
            "I can help you reset your password. Please follow these steps:\n"
            "1. Open the login page of your ABC Technologies application.\n"
            "2. Click the 'Forgot Password?' link below the login form.\n"
            "3. Enter your registered email address and click 'Send Reset Link'.\n"
            "4. Check your inbox (and spam) for a password reset email.\n"
            "5. Click the link, enter your new password, and click 'Reset Password'.\n"
            "If you do not receive the email, please check your spam folder or let us know."
        )
        
    elif "crash" in text or "upload" in text or "technical" in system_prompt.lower():
        return (
            "I apologize for the application crash during file uploads. This issue is typically caused by a missing temp directory or write permission problems. Please follow these troubleshooting steps:\n"
            "1. Check the file size limit. The default limit is 50MB (configured in `config.yaml`).\n"
            "2. Verify that the application process has write access to the temporary files path configured under `paths.temp_dir`.\n"
            "3. Check if the temp directory exists on the disk. If it is missing, create it manually.\n"
            "4. For Linux systems, you can update permissions by running `chmod 755 <temp_dir>`.\n"
            "Let us know if the issue persists after verifying these settings!"
        )
        
    elif "refund" in text or "billing" in system_prompt.lower():
        if "refund" in text or "cancel" in text:
            return (
                "I understand you are requesting a refund for your subscription. According to company policy, refunds can be processed if requested within 14 days of purchase.\n"
                "I have drafted a refund request for your annual subscription. This is a high-risk transaction that must be reviewed and approved by a human supervisor. Once approved, the refund will be processed back to your original payment method within 5-7 business days."
            )
        return (
            "For billing inquiries, we accept all major credit cards (Visa, MasterCard, Amex), PayPal, and wire transfers. "
            "You can manage your invoices and payment methods directly in the Billing section of your account dashboard."
        )
        
    return "Thank you for contacting ABC Technologies customer support. How can I assist you today?"
