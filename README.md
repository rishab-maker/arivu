# ![Arivu Logo](webapp/static/assets/logo.jpg) Arivu: Neural HUD AI Assistant 🎙️🦾💎✨

Welcome to the **ARIVU Neural Interface**. Arivu is a sophisticated, offline AI assistant powered by **Ollama** and **Vosk**, designed to live directly on your desktop with a stunning "Ethereal" minimalist interface.

![Arivu HUD Interface](webapp/static/assets/demo.png)

## 🌟 Key Features
*   **Ethereal HUD:** A premium, minimalist workspace with glassmorphism effects and real-time animations.
*   **Developer Mode:** Arivu can generate, save, and automatically launch multi-file web projects (HTML/CSS/JS).
*   **Neural Hosting (GitHub):** One-click deployment of your AI-crafted sites to **GitHub Pages**. Manage your credentials directly through the HUD.
*   **Exosphere (Telegram Satellite):** Control Arivu from anywhere in the world. 
    *   **Sentinel Eye:** Remote webcam capture and photo relay.
    *   **Command Null:** Secure, remote Linux terminal access via `/cmd`.
*   **Real-time Streaming:** Watch Arivu's "thoughts" flow onto the HUD in real-time using a custom streaming protocol.
*   **Privacy First:** 100% offline. No data ever leaves your machine.

---

## 🛠️ Quick Start

### 1. Prerequisites
You will need two main components to power Arivu's brain:

*   **Ollama (for AI):** [Download Ollama here](https://ollama.com/) (Supports Windows, Mac, and Linux).
    - After installing, run `ollama run llama3.2:1b` (or your preferred model).

### 2. Installation (Linux / macOS)
```bash
# Clone the repository
git clone https://github.com/yourusername/arivu.git
cd arivu

# Setup Virtual Environment
python3 -m venv venv
source venv/bin/activate

# Install Dependencies
pip install -r requirements.txt
sudo apt install vlc portaudio19-dev  # For Linux audio
```

### 2.1 Installation (Windows)
```cmd
# Clone and navigate
git clone https://github.com/yourusername/arivu.git
cd arivu

# Setup Environment
python -m venv venv
venv\Scripts\activate

# Install Dependencies (Windows does not need apt packages)
pip install -r requirements.txt
```

### 2.2 Exosphere Link (Telegram Setup)
To safely control Arivu from your phone anywhere in the world:
1. Open Telegram and search for `@BotFather`.
2. Type `/newbot`, name it **Arivu**, and copy the **HTTP API Token**.
3. Search Telegram for `@userinfobot` and type `/start` to get your secure **User ID**.
4. Create a `.env` file in the root folder containing:
   ```env
   TELEGRAM_BOT_TOKEN=your_token_here
   TELEGRAM_USER_ID=your_id_here
   ```
   *(Alternatively, run Arivu and enter these credentials directly in the Web HUD Settings menu).*
5. Send `/start` to your new Telegram bot. You are connected securely.

### 3. Launch
Enter the command to bring Arivu online:
```bash
arivu
```
*(If you are setting it up fresh, use `./start_arivu.sh` or `python main.py` first).*
Open your browser to: `http://localhost:5000`

---

## 🦾 Tactical Commands

### 🗣️ Voice (Wake word: "Arivu")
*   **"Arivu, create a [site type] page."** (Neural Composition Protocol)
*   **"Arivu, clear memory."** (Reset neural context)
*   **"Arivu, open [Website/App]."** (Direct system bridge)
*   **"Arivu, send a message to [Contact] on WhatsApp."** (Social Link)
*   **"Arivu, deploy this project to GitHub."** (Self-Deployment Protocol)

### 📡 Remote (Telegram Exosphere)
*   **"/start"** - Initialize satellite link and status report.
*   **"/cmd [linux_command]"** - Remote terminal access (Command Null).
*   **"take a picture"** - Activates Sentinel Eye for a visual relay.
*   **[Any Text]** - Engage Arivu's neural core for off-board analysis.

## 📜 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
**"Systems are optimal, sir. The future belongs to those who build it."** 🚀💎🦾🔥🎬🎙️🌐🤖✨
