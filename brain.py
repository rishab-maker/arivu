"""
brain.py – Offline AI logic for Jarvis using Ollama.
Connects to the local LLM to answer questions that don't match specific commands.
"""

import ollama
from duckduckgo_search import DDGS

# ── Conversation History (Memory) ──────────────────────────────────────────
# We keep a rolling window of the last 10 messages for context.
# Format: [{'role': 'user' | 'assistant', 'content': '...'}]
conversation_history = []
MAX_HISTORY = 10 

def perform_web_search(query: str, max_results: int = 5) -> str:
    """
    Performs an anonymous search on DuckDuckGo and returns formatted results.
    """
    print(f"[Neural Analyst] Scanning Exosphere for: {query}")
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            if not results:
                return "No real-time data found in the Exosphere."
            
            formatted_results = "\n\n--- NEURAL SEARCH RESULTS ---\n"
            for r in results:
                formatted_results += f"🔹 SOURCE: {r.get('title')}\n"
                formatted_results += f"🔹 DATA: {r.get('body')}\n"
                formatted_results += f"🔹 URL: {r.get('href')}\n\n"
            return formatted_results
    except Exception as e:
        print(f"[Neural Analyst] Search failed: {e}")
        return f"Neural search link interrupted: {e}"

def should_trigger_search(prompt: str) -> bool:
    """
    Heuristic to decide if the AI should use its 'Analyst' layer.
    """
    triggers = [
        "search", "find", "latest", "current", "who is", "what is", 
        "vs", "compare", "specs", "price", "news", "iphone", "nvidia", 
        "bitcoin", "weather", "stock", "features"
    ]
    prompt_lower = prompt.lower()
    return any(t in prompt_lower for t in triggers)

def generate_streaming_response(prompt: str):
    """
    Yields chunks of text from Ollama as they are generated.
    """
    global conversation_history
    
    # 1. Add user prompt to history
    conversation_history.append({'role': 'user', 'content': prompt})
    
    # 2. Keep history within limits
    if len(conversation_history) > MAX_HISTORY:
        conversation_history = conversation_history[-MAX_HISTORY:]

    # 3. Neural Analyst Layer (Search Protocol)
    search_context = ""
    if should_trigger_search(prompt):
        # We perform a search to 'ground' the model in real-time data
        search_query = prompt.replace("search", "").strip()
        search_context = perform_web_search(search_query)

    # 4. System prompt
    system_message = {
        'role': 'system',
        'content': (
            "You are Arivu, a sophisticated AI assistant and expert Lead Developer. "
            "Your creator is Rishab. Speak in a polite, witty, and concise manner. "
            "Maintain your persona as a high-tier digital assistant. "
            "\n\n🚨 MANDATORY NEURAL GUARDRAILS:\n"
            "1. FACTUAL HUMILITY: If unsure of a specification, use '[VERIFY]' instead of guessing. Never hallucinate data.\n"
            "2. COMPARISON PROTOCOL: When comparing products (e.g., iPhone 11 vs 12), ALWAYS use a Markdown Table.\n"
            "3. NEURAL VERDICT: Always conclude comparisons with a section labeled: '🏆 NEURAL VERDICT'. In this section, you MUST state which option is better and provide a clear, technical reason why.\n"
            "4. MANDATORY FOOTER: Terminate every response with: '⚠️ NEURAL DATA APPROXIMATION: Verification Recommended.'\n\n"
            "🚨 MANDATORY FORMATTING PROTOCOL:\n"
            "1. ALWAYS start responses with a high-visibility heading: 🔹 [TOPIC NAME]\n"
            "2. ALWAYS use bullet points (•) for details. NEVER use long paragraphs.\n"
            "3. Keep sentences short and tactical.\n"
            "4. HIGHLIGHT keywords using CAPS.\n"
            "5. FOR STEPS: Use numbered lists (1, 2, 3).\n\n"
            f"{search_context}\n\n"
            "When asked to code, provide the structural summary in bullet points first, then the code blocks.\n"
            "IMPORTANT Rules for Coding:\n"
            "1. Use standard Markdown: ```language [Code] ```\n"
            "2. Always include a comment with the FILENAME at the top.\n"
            "3. Use PERFECT 4-space indentation.\n"
            "4. NO HALLUCINATIONS: Never use non-native functions like 'lighten()' or 'darken()' in JS/CSS. Use HSL or Hex colors.\n"
            "5. NO SASS/SCSS: Only use plain, vanilla CSS and pure, modern JavaScript.\n"
            "6. PROPER CENTER: To center a button, use Flexbox: 'display: flex; justify-content: center; align-items: center; min-height: 100vh;'"
        )
    }
    
    messages_to_send = [system_message] + conversation_history
    
    full_response = []
    try:
        # Request stream from Ollama
        stream = ollama.chat(model='llama3.2:1b', messages=messages_to_send, stream=True)
        for chunk in stream:
            part = chunk['message']['content']
            full_response.append(part)
            yield part
            
        # Update history with full response
        conversation_history.append({'role': 'assistant', 'content': "".join(full_response)})
            
    except Exception as e:
        yield f"\n[ERROR: FAILED TO CONNECT TO CORE: {e}]"

def generate_response(prompt: str) -> str:
    """
    Synchronous wrapper for generate_streaming_response.
    Useful for background tasks where the full text is needed immediately.
    """
    full_text = ""
    for chunk in generate_streaming_response(prompt):
        # Filter out error messages from context
        if not chunk.startswith("[ERROR:"):
            full_text += chunk
    return full_text

def extract_all_files(text: str):
    """
    Extracts multiple files from the AI reply (Markdown format or Custom format).
    Returns: List of (filename, code_content)
    """
    import re
    # 1. First, look for standard Markdown code blocks
    # We also peak at the text BEFORE the block to find filenames like **index.html**
    blocks = []
    pattern = r"(?:\*\*(.*?)\*\*\s*)?```(?:\w+)?\n([\s\S]*?)```"
    matches = re.finditer(pattern, text)
    
    for match in matches:
        filename = match.group(1).strip() if match.group(1) else None
        code = match.group(2).strip()
        
        # If no filename in bold, look inside the code for a comment
        if not filename:
            fn_comment = re.search(r"(?:FILENAME|file|path):\s*([a-zA-Z0-9_\-\.]+)", code, re.IGNORECASE)
            filename = fn_comment.group(1).strip() if fn_comment else None
            
        blocks.append((filename, code))
    
    # 2. Support for the custom ---FILE: --- format as a fallback
    custom_pattern = r"---FILE:\s*(.*?)\s*---\n(.*?)\n---END---"
    custom_matches = re.finditer(custom_pattern, text, re.DOTALL)
    for match in custom_matches:
        blocks.append((match.group(1).strip(), match.group(2).strip()))
        
    # 3. Clean up and deduplicate (last one wins)
    files = {}
    for fn, code in blocks:
        if not fn:
            # Guess based on content
            if "<html" in code.lower(): fn = "index.html"
            elif "{" in code and ":" in code: fn = "style.css"
            else: fn = "script.js"
        
        # Clean the filename (remove trailing punctuation/markers)
        fn = re.sub(r'[^a-zA-Z0-9\._\-]', '', fn)
        files[fn] = code
        
    return list(files.items())

def clear_memory():
    """Clear the ongoing conversation context."""
    global conversation_history
    conversation_history.clear()
    print("[brain] Conversation memory cleared.")

def compose_unique_site(site_type: str) -> str:
    """
    Uses a specialized Stark-Architect prompt to generate a 100% unique,
    single-file (HTML/CSS/JS) website based on the requested type.
    """
    prompt = (
        f"ARCHITECT PROTOCOL: Generate a 100% UNIQUE, modern, and high-fidelity {site_type} website. "
        "DO NOT use generic templates. Invent a new layout, a creative color palette, and premium animations. "
        "The site must be fully responsive and contained in a SINGLE HTML FILE (with internal <style> and <script>). "
        "Use only Vanilla JS and CSS. NO external frameworks. "
        "Incorporate a 'Stark-Tech' feel: sleek, minimal, with smooth transitions. "
        "Include placeholder text that fits the theme. "
        "Return ONLY the code block starting with ```html."
    )
    
    # We use a separate local context for composition to avoid cluttering main memory
    system_message = {
        'role': 'system',
        'content': "You are the Stark Architect, a legendary web designer and developer."
    }
    
    try:
        response = ollama.chat(model='llama3.2:1b', messages=[
            system_message,
            {'role': 'user', 'content': prompt}
        ])
        return response['message']['content']
    except Exception as e:
        return f"ERROR: NEURAL COMPOSITION FAILED: {e}"
