"""
commands.py – Intent router and command executor for ARIVU.

Parses free-form transcribed text and dispatches to the appropriate action.
Order matters: more specific patterns are checked before general ones.
"""

import re
import webbrowser
import subprocess
import sys
import os
import shlex
import requests
import cv2
import time
from rapidfuzz import fuzz, process

import voice_typer
import whatsapp
import speaker


# ─────────────────────────────────────────────────────────────────────────────
# Vosk small-model misrecognition corrections
# The small EN model lacks proper nouns, so we fix known mishearings here.
# ─────────────────────────────────────────────────────────────────────────────

CORRECTIONS: dict[str, str] = {
    # YouTube variants
    "you do":      "youtube",
    "you tube":    "youtube",
    "u tube":      "youtube",
    "utube":       "youtube",
    "you chew":    "youtube",
    "you drew":    "youtube",
    "youtube":     "youtube",
    # GitHub
    "git hub":     "github",
    "get hub":     "github",
    # Instagram
    "instagram":   "instagram",
    "instagramme": "instagram",
    # Facebook
    "face book":    "facebook",
    "facebook":     "facebook",
    # Netflix
    "net flicks":  "netflix",
    # WhatsApp
    "sent watch the do": "send whatsapp",
    "sent watch subdue": "send whatsapp",
    "watch subdue": "whatsapp",
    "subdue":        "whatsapp",
    "sent one":      "send",
    "sunday watch subdued": "send whatsapp",
    "watch some do": "whatsapp",
    "watch":         "whatsapp",
    "sunday":        "send a",
    "what's up":   "whatsapp",
    "whats up":    "whatsapp",
    "watts app":   "whatsapp",
    "what sap":    "whatsapp",
    "whats app":   "whatsapp",
    "whats":       "whatsapp",
    "really shine": "nishal",
    "dooney shall": "nishal",
    "the initial":  "nishal",
    "michel":      "nishal",
    "mishell":     "nishal",
    "natural":     "nishal",
    "sent one subdue": "send whatsapp",
    "sent watch subdue": "send whatsapp",
    # Name fixes
    "bad":         "dad",
    "that":        "dad",
    "michelle":    "nishal",
    "michel":      "nishal",
    "mishell":     "nishal",
    "natural":     "nishal",
    "initial":     "nishal",
    "no clear":    "nishal",
    "really shine": "nishal",
    "dooney shall": "nishal",
    "monday":      "monkey",
    "maam":        "mom",
    "mum":         "mom",
    "month":       "mom",
    "man":         "mom",
    # Divider fixes
    "say":         "saying",
    "say in":      "saying",
    "said":        "saying",
    # Google
    "goggle":      "google",
    # Common command word fixes
    "pen":         "open",
    "pens":        "open",
    "cause":       "close",
    "caws":        "close",
    "clause":      "close",
    "plus":        "close",
    "babs":        "tabs",
    "baba":        "tabs",
    "dabs":        "tabs",
    # Favorite song fixes
    "favourite":   "favorite",
    "fav":         "favorite",
    "pav":         "favorite",
    "sung":        "song",
    "dads":        "tabs",
}


def _apply_corrections(text: str) -> str:
    """Replace known Vosk mishearings with their intended words."""
    for wrong, right in CORRECTIONS.items():
        text = re.sub(r"\b" + re.escape(wrong) + r"\b", right, text, flags=re.IGNORECASE)
    return text


def _norm(text: str) -> str:
    """Lowercase, fix misrecognitions, strip punctuation."""
    text = text.lower()
    text = _apply_corrections(text)
    return re.sub(r"[^\w\s]", "", text).strip()


def _extract(pattern: str, text: str):
    """Return the first regex capture group or None."""
    m = re.search(pattern, text, re.IGNORECASE)
    return m.group(1).strip() if m else None


# ─────────────────────────────────────────────────────────────────────────────
# Command table
# ─────────────────────────────────────────────────────────────────────────────

WEBSITE_MAP = {
    "youtube":   "https://www.youtube.com",
    "google":    "https://www.google.com",
    "github":    "https://www.github.com",
    "gmail":     "https://mail.google.com",
    "netflix":   "https://www.netflix.com",
    "instagram": "https://www.instagram.com",
    "twitter":   "https://www.twitter.com",
    "reddit":    "https://www.reddit.com",
    "whatsapp":  "https://web.whatsapp.com",
    "facebook":  "https://www.facebook.com",
    "chatgpt":   "https://chat.openai.com",
    "linkedin":  "https://www.linkedin.com",
}

BROWSER_PROCESSES = ["chromium", "chromium-browser", "google-chrome", "chrome", "firefox", "brave-browser"]

# ── Shared Speakers ──────────────────────────────────────────────────
def respond(answer: str) -> str:
    """Helper to speak (if enabled) and print to console/return string."""
    from config import SPEAK_ENABLED
    if SPEAK_ENABLED:
        speaker.speak(answer)
    print(f"[Arivu] {answer}")
    return answer


# ─────────────────────────────────────────────────────────────────────────────
# Main executor
# ─────────────────────────────────────────────────────────────────────────────

def execute(text: str) -> tuple[bool, str]:
    """
    Parse `text` and execute the matching command.

    Returns:
        (matched, response_text)
    """
    if not text:
        return False, ""
        
    t = text.lower()

    # ── GitHub Deployment ──────────────────────────────────────────────────
    if any(w in t for w in ("deploy", "publish", "github")):
        # Extract project slug
        words = t.split()
        slug = ""
        for i, word in enumerate(words):
            if word in ("project", "webpage", "website", "app") and i + 1 < len(words):
                slug = words[i+1]
                break
        
        if any(w in t for w in ("arivu", "this project", "my core")):
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            target_dir = os.path.join(base_dir, "arivu")
            slug = "arivu"
        elif not slug:
            # Fallback: try to find the last created project
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            apps_dir = os.path.join(base_dir, "arivu_apps")
            if os.path.exists(apps_dir):
                folders = [f for f in os.listdir(apps_dir) if os.path.isdir(os.path.join(apps_dir, f))]
                if folders: slug = folders[-1] # Newest one

        from dotenv import load_dotenv
        load_dotenv()
        token = os.getenv("GITHUB_TOKEN")
        username = os.getenv("GITHUB_USERNAME")

        if not token or not username:
            return True, respond("GitHub Authentication missing. Please set GITHUB_TOKEN and GITHUB_USERNAME in your .env file, sir.")

        # 2. Local Git Operations
        
        # Determine target directory
        target_dir = ""
        # 1. Check if the user specified an absolute path in the text
        # Regex to find paths starting with /
        path_matches = re.findall(r'(/[\w\.\-/ ]+)', text)
        if path_matches:
            target_dir = path_matches[0].strip()
        elif slug:
            # 2. Check in jarvis_apps
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            target_dir = os.path.join(base_dir, "arivu_apps", slug)

        if not target_dir or not os.path.exists(target_dir):
            return True, respond(f"Project directory '{target_dir}' not found in my archives, sir.")

        # Slugify repo name (GitHub doesn't like spaces)
        repo_name = os.path.basename(target_dir).lower().replace(" ", "-")
        repo_name = re.sub(r'[^a-z0-9\-]', '', repo_name)

        # 3. Create Repository via GitHub API
        create_url = "https://api.github.com/user/repos"
        headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
        payload = {"name": repo_name, "private": False, "description": f"Published by Arivu AI"}
        
        api_res = requests.post(create_url, json=payload, headers=headers)
        if api_res.status_code not in (201, 422):
            return True, respond(f"Failed to create repository '{repo_name}' on GitHub: {api_res.text}")

        # 4. Git Push Sequence
        q_dir = shlex.quote(target_dir)
        git_cmds = [
            f"cd {q_dir} && git init",
            f"cd {q_dir} && git add .",
            f"cd {q_dir} && git commit -m 'Initial commit by Arivu AI'",
            f"cd {q_dir} && git branch -M main",
            f"cd {q_dir} && git remote add origin https://{token}@github.com/{username}/{repo_name}.git",
            f"cd {q_dir} && git push -u origin main -f"
        ]
        
        for cmd in git_cmds:
            res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if res.returncode != 0:
                # Ignore non-critical 'already initialized' or 'nothing to commit' messages
                ignore_msgs = ["nothing to commit", "already exists", "branch 'main' already exists"]
                if any(m in res.stderr.lower() or m in res.stdout.lower() for m in ignore_msgs):
                    continue
                
                print(f"[Arivu Git Error] Command: {cmd}\nError: {res.stderr}")
                if "remote add origin" not in cmd:
                    return True, respond(f"Sir, I encountered a Git error: {res.stderr[:100]}")

        # 5. Activate GitHub Pages (Zero-Touch Hosting) 🎙️🦾🌐
        time.sleep(1) # Brief pause for GitHub to index the push
        pages_url = f"https://api.github.com/repos/{username}/{repo_name}/pages"
        pages_payload = {"source": {"branch": "main", "path": "/"}}
        # Note: headers already contains the Authorization token
        pages_res = requests.post(pages_url, json=pages_payload, headers=headers)
        
        final_url = f"https://{username}.github.io/{repo_name}/"
        # 201 Created, 204 No Content, or 409 Conflict (already exists)
        if pages_res.status_code in (201, 204, 409):
            guide = "\n\n**PRO-TIP:** *Your site is building right now. If the link doesn't work instantly, wait 60 seconds and refresh!*"
            return True, respond(f"Mission accomplished, sir. '{os.path.basename(target_dir)}' is now live at: {final_url}{guide}")
        
        github_url = f"https://github.com/{username}/{repo_name}"
        guide = "\n\n**HINT:** *If the site isn't live, go to Settings > Pages, choose 'main' branch, and click Save!*"
        return True, respond(f"Mission accomplished, sir. '{os.path.basename(target_dir)}' is live at: {github_url}{guide}")

    t = _norm(text)
    print(f"[commands] Raw transcript: '{text}'")
    print(f"[commands] Normalized:     '{t}'")

    # 👁️ Sentinel Eye (Vision Systems Mark XI) ──────────────────────────────
    if re.search(r"(?:take|capture)\s+(?:a\s+)?(?:picture|photo|snapshot)", t, re.IGNORECASE):
        print("[Sentinel Eye] Activating Optical Sensor...")
        try:
            cam = cv2.VideoCapture(0)
            if not cam.isOpened():
                return True, "Error: Optical sensor (webcam) not accessible, sir."
            
            # Allow camera to warm up
            time.sleep(1)
            ret, frame = cam.read()
            if not ret:
                cam.release()
                return True, "Error: Failed to capture optical data, sir."
            
            save_path = "/tmp/arivu_capture.jpg"
            cv2.imwrite(save_path, frame)
            cam.release()
            return True, f"FILE:{save_path}"
        except Exception as e:
            return True, f"Sentinel Eye Error: {str(e)}"

    # ── Neural Site Generation (Mark IX) ───────────────────────────────────
    # Pattern: "Arivu, compose a unique portfolio site at ./my-work"
    comp_match = re.search(r"(?:compose|build|create)\s+(?:a\s+)?(?:unique\s+|new\s+)?(.+?)\s+(?:site|project|webpage|app)?(?:\s+at\s+(.+))?$", t, re.IGNORECASE)
    if comp_match:
        site_type = comp_match.group(1).strip()
        path_hint = comp_match.group(2).strip() if comp_match.group(2) else ""
        
        # 1. Determine target directory
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if path_hint:
            # Handle relative paths or absolute
            target_dir = os.path.abspath(os.path.expanduser(path_hint)) if path_hint.startswith(('/', '~', '.')) else os.path.join(os.getcwd(), path_hint)
        else:
            slug = re.sub(r'[^a-z0-9]', '_', site_type.lower())
            target_dir = os.path.join(base_dir, "arivu_apps", slug)
            
        os.makedirs(target_dir, exist_ok=True)
        
        respond(f"Initializing Neural Architect... Architecting a unique {site_type} for you, sir.")
        
        from brain import compose_unique_site, extract_all_files
        ai_response = compose_unique_site(site_type)
        files = extract_all_files(ai_response)
        
        if files:
            for filename, code in files:
                file_path = os.path.join(target_dir, filename)
                with open(file_path, "w") as f:
                    f.write(code)
            
            main_url = f"file://{os.path.join(target_dir, 'index.html')}"
            webbrowser.open(main_url)
            
            guide = "\n\n**" + "WOULD YOU LIKE ME TO DEPLOY THIS TO GITHUB PAGES, SIR?" + "**"
            return True, respond(f"Composition complete. Your unique {site_type} has been manifested at {target_dir}. {guide}")
        else:
            return True, respond("Sir, the neural composition was interrupted. I couldn't extract the code blocks.")

    # ── Developer Mode (Make Webpage) ──────────────────────────────────────
    if any(w in t for w in ("make a webpage", "create a website", "build a webpage", "code a website")):
        topic = text.lower().replace("make a webpage", "").replace("create a website", "").replace("build a website", "").replace("about", "").replace("for", "").strip()
        if not topic: topic = "my_new_app"
        
        # Slugify the folder name (keep it short)
        slug = topic.replace(" ", "_").replace("'", "").strip("_")
        slug = "_".join(slug.split("_")[:3]) # Limit to 3 words
        
        # ABSOLUTE PATH to forantigravity/jarvis_apps
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        target_dir = os.path.join(base_dir, "jarvis_apps", slug)
        os.makedirs(target_dir, exist_ok=True)

        prompt = (
            f"Write a complete, professional web project about {topic}. "
            "Provide separate HTML, CSS, and JS files. "
            "Use standard Markdown: ```html [Code] ``` and put the filename in bold like **index.html** before each block."
        )
        
        from brain import generate_response, extract_all_files
        ai_response = generate_response(prompt)
        files = extract_all_files(ai_response)

        if files:
            main_file = "index.html"
            for filename, code in files:
                # Ensure filename is clean
                if not filename.endswith(('.html', '.css', '.js', '.txt')):
                    if "<html" in code.lower(): filename = "index.html"
                    elif "{" in code: filename = "style.css"
                    else: filename = "script.js"

                file_path = os.path.join(target_dir, filename)
                with open(file_path, "w") as f:
                    f.write(code)
                if filename.endswith(".html"):
                    main_file = filename
            
            full_path = os.path.join(target_dir, main_file)
            import webbrowser
            webbrowser.open(f"file://{full_path}")
            return True, respond(f"I've built the {slug} project for you, sir. I've separated the code into clean files and launched the preview.")
        else:
            return True, ai_response

    # ── Clear Memory ──────────────────────────────────────────────────────

    # ── Clear Memory ──────────────────────────────────────────────────────
    if any(w in t for w in ("clear memory", "forget everything", "reset conversation", "reboot systems")):
        from brain import clear_memory
        clear_memory()
        return True, respond("Memory purged, sir. I'm ready for a fresh start.")

    # ── Stop Speaking ─────────────────────────────────────────────────────
    if any(w in t for w in ("stop speaking", "be quiet", "shut up", "stop talking", "hush", "stop")):
        print("[commands] Interrupting speech...")
        speaker.stop()
        return True, "Stopped."

    # ── Exit ──────────────────────────────────────────────────────────────
    if any(w in t for w in ("goodbye", "bye", "exit", "quit", "shutdown arivu")):
        print("[commands] Exiting Arivu. Goodbye!")
        sys.exit(0)

    # ── Greeting ────────────────────────────────────────────────────────
    if any(w in t for w in ("good morning", "goodmorning", "good morning arivu")):
        return True, respond("Good morning, sir. I hope you're having a productive day.")

    # ── Identity / Creator ──────────────────────────────────────────────
    if any(w in t for w in ("who created you", "who made you", "who is your father", "who is your creator", "who is rishab")):
        return True, respond("I was created by Rishab, a developer from Ernakulam, Kerala. He is a brilliant young programmer, and I am proud to be his assistant.")

    # ── Favorite Song ─────────────────────────────────────────────────────
    if any(w in t for w in ("favorite music", "favorite song", "my song")):
        webbrowser.open("https://youtu.be/xy3AcmW0lrQ?si=PsrXvj13QxtQqpoX")
        return True, respond("Playing your favorite song, sir.")

    # ── WhatsApp messaging ─────────────────────────────────────────────────
    # Extremely lenient matching for WhatsApp:
    # "send (whatsapp) message to <name> saying <msg>"
    # "whatsapp <name> saying <msg>"
    wa_match = re.search(
        r"(?:send|sent|whatsapp|tell|write|text|msg|message|watch)(?:\s+a)?(?:\s+whatsapp)?(?:\s+message)?\s+(?:to\s+)?(.+?)\s+(?:saying|say|said)\s+(.+)",
        t, re.IGNORECASE
    )
    if wa_match:
        contact = wa_match.group(1).strip()
        msg     = wa_match.group(2).strip()
        # Only return True if we actually found a contact and sent it
        if whatsapp.send_whatsapp(contact, msg):
            return True, respond(f"Sending WhatsApp message to {contact}.")

    # ── Super Lenient WhatsApp Fallback ────────────────────────────────────
    # If the main regex failed, check if the transcript contains a contact name
    if any(w in t for w in ("whatsapp", "message", "send", "text", "tell", "monkey", "mom", "dad", "nishal")):
        from config import WHATSAPP_CONTACTS
        for name in WHATSAPP_CONTACTS.keys():
            if name in t:
                # Treat everything after the name as the message
                parts = re.split(rf"\b{name}\b", t, maxsplit=1, flags=re.IGNORECASE)
                if len(parts) > 1:
                    msg = parts[1].strip()
                    # Remove "saying/say/said" if it's at the start of the message
                    msg = re.sub(r"^(?:saying|say|said|to)\s+", "", msg, flags=re.IGNORECASE).strip()
                    if msg:
                        whatsapp.send_whatsapp(name, msg)
                        return True, respond(f"Sending WhatsApp to {name}.")

    # ── Voice typing ──────────────────────────────────────────────────────
    type_match = re.search(r"^(?:type|write|dictate)\s+(.+)", t, re.IGNORECASE)
    if type_match:
        text_to_type = type_match.group(1).strip()
        voice_typer.type_text(text_to_type)
        return True, respond(f"Typing: {text_to_type}")

    # ── YouTube search ────────────────────────────────────────────────────
    yt_match = re.search(r"search(?:\s+on)?\s+youtube\s+for\s+(.+)", t, re.IGNORECASE)
    if yt_match:
        query_text = yt_match.group(1)
        query = urllib_quote(query_text)
        webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        return True, respond(f"Searching YouTube for {query_text}.")

    # ── Google search ─────────────────────────────────────────────────────
    g_match = re.search(r"search(?:\s+(?:on|for))?\s+google(?:\s+for)?\s+(.+)", t, re.IGNORECASE)
    if g_match:
        query_text = g_match.group(1)
        query = urllib_quote(query_text)
        webbrowser.open(f"https://www.google.com/search?q={query}")
        return True, respond(f"Searching Google for {query_text}.")

    # ── Open named website ────────────────────────────────────────────────
    # Check for "open [site]" or "open up [site]" or "open the [site]"
    open_site = re.search(r"open(?:\s+up)?(?:\s+the)?\s+(.+)", t, re.IGNORECASE)
    if open_site:
        name = open_site.group(1).strip()
        if name in WEBSITE_MAP:
            webbrowser.open(WEBSITE_MAP[name])
            return True, respond(f"Opening {name}.")
        # try as an application
        try:
            subprocess.Popen([name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, respond(f"Opening application {name}.")
        except FileNotFoundError:
            pass

        # If not an app and not in WEBSITE_MAP, try opening as a .com URL
        print(f"[commands] Unknown site '{name}', trying {name}.com...")
        webbrowser.open(f"https://www.{name}.com")
        return True

    # ── Close browser/apps ────────────────────────────────────────────────
    # Handles "close youtube", "close all tabs", "close browser", etc.
    close_match = re.search(r"close(?:\s+(?:the|up|all(?:\s+the)?))?\s+(.+)", t, re.IGNORECASE)
    if close_match or any(w in t for w in ("close browser", "close tab", "close tabs", "close chrome", "close firefox")):
        name = close_match.group(1).strip() if (close_match and close_match.group(1)) else "browser"
        
        # If it's a known web entity, treat it as closing the browser
        is_web = any(x in name for x in ("youtube", "yt", "google", "whatsapp", "tab", "browser", "netflix"))
        
        if is_web:
            speaker.speak("Closing the browser.")
        else:
            speaker.speak(f"Closing {name}.")
        
        # Kill browsers
        for proc in BROWSER_PROCESSES:
            try:
                # Use pkill -9 for a more forceful close
                subprocess.run(["pkill", "-9", "-f", proc], check=False)
            except Exception:
                pass
        
        # Also try killing as a generic process if a specific app name was given (e.g. "close vlc")
        if close_match and not is_web:
            try:
                subprocess.run(["pkill", "-9", "-f", name], check=False)
            except Exception:
                pass
        return True, respond(f"Closing {name}.")

    # ── Play YouTube video ────────────────────────────────────────────────
    play_match = re.search(r"play\s+(.+?)(?:\s+on youtube)?$", t, re.IGNORECASE)
    if play_match:
        query_text = play_match.group(1)
        query = urllib_quote(query_text)
        webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        return True, respond(f"Playing {query_text} on YouTube.")

    # ── Fuzzy site fallback ───────────────────────────────────────────────
    # Last resort: if any word in the transcript is a known site name, open it.
    # Placed last so play/search patterns fire first.
    for word in t.split():
        if word in WEBSITE_MAP:
            print(f"[commands] Fuzzy site match: '{word}'")
            webbrowser.open(WEBSITE_MAP[word])
            return True, respond(f"Opening {word}.")

    # ── Final Fuzzy Attempt ──────────────────────────────────────────────
    # Try matching the whole phrase against common patterns
    patterns = {
        "open youtube": "youtube",
        "open google": "google",
        "open facebook": "facebook",
        "close browser": "close",
        "send whatsapp": "whatsapp",
    }
    best_match, score, _ = process.extractOne(t, patterns.keys(), scorer=fuzz.ratio)
    if score > 80:
        print(f"[commands] Final fuzzy match: '{best_match}' (score: {score:.1f})")
        return execute(best_match)

    # ── AI Brain Fallback ────────────────────────────────────────────────
    import brain
    answer = brain.generate_response(text)
    return True, respond(answer)

    return False, "I'm sorry, I don't understand that command yet."


def urllib_quote(s: str) -> str:
    import urllib.parse
    return urllib.parse.quote_plus(s)
