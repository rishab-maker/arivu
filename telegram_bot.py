"""
telegram_bot.py – The 'Exosphere Link' for Jarvis.
Allows remote control via Telegram from anywhere in the world.
Includes a security filter to only respond to the authorized User ID.
"""

import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.request import HTTPXRequest
from dotenv import load_dotenv

import commands

# Load credentials
load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
AUTHORIZED_USER_ID = os.getenv("TELEGRAM_USER_ID")

class TelegramJarvis:
    def __init__(self):
        # Configure higher timeouts to prevent httpx.ReadError during media downloads
        request = HTTPXRequest(connect_timeout=30, read_timeout=30)
        self.application = Application.builder().token(BOT_TOKEN).request(request).build()
        self._setup_handlers()
        print(f"[Telegram] Exosphere Link initialized. Watching for ID: {AUTHORIZED_USER_ID}")

    def _setup_handlers(self):
        # Handle all text messages
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        # Handle /cmd [command]
        self.application.add_handler(CommandHandler("cmd", self.shell_command))
        # Handle /start command
        self.application.add_handler(CommandHandler("start", self.start_command))
        # Handle Photos and Videos (Neural Archival)
        self.application.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO, self.handle_media))

    async def handle_media(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle incoming media for archival."""
        user_id = str(update.message.from_user.id)
        if user_id != AUTHORIZED_USER_ID:
            return

        # Check for trigger: "save this" in caption
        caption = update.message.caption.lower() if update.message.caption else ""
        if "save this" not in caption:
            return

        await self._archive_media(update, context)

    async def _archive_media(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Internal logic to download and save media."""
        status_msg = await update.message.reply_text("🛰️ **ARCHIVAL PROTOCOL:** Synchronizing media with local vault...")
        
        try:
            # 1. Get the best available file
            if update.message.photo:
                file_obj = await update.message.photo[-1].get_file()
                ext = "jpg"
            elif update.message.video:
                file_obj = await update.message.video.get_file()
                ext = "mp4"
            else:
                await status_msg.edit_text("📛 **ARCHIVAL FAILURE:** Unsupported media format.")
                return

            # 2. Generate unique filename
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"media_{timestamp}.{ext}"
            save_path = os.path.join(os.getcwd(), "vault", filename)

            # 3. Download to local disk
            await file_obj.download_to_drive(save_path)
            
            await status_msg.edit_text(f"✅ **ARCHIVAL COMPLETE:** Media beamed to `/vault/{filename}`.")
            print(f"[Telegram] Media Archived: {save_path}")

        except Exception as e:
            await status_msg.edit_text(f"📛 **VAULT ERROR:** {str(e)}")

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle the /start command."""
        user_id = str(update.message.from_user.id)
        if user_id != AUTHORIZED_USER_ID:
            print(f"[Telegram] Security Alert: Unauthorized access attempt from {user_id}")
            await update.message.reply_text("⛔ ACCESS DENIED. STARK SECURITY PROTOCOLS ACTIVE.")
            return

        await update.message.reply_text(
            "💎 **ARIVU EXOSPHERE LINK ACTIVE** 💎\n\n"
            "Welcome back, sir. I am currently monitoring the 'ARIVU' systems from this remote channel. "
            "You can issue any command here, and I will execute it on the primary machine.\n\n"
            "**REMOTE SHELL:** Use `/cmd [command]` for terminal access."
        )

    async def shell_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Execute a raw shell command and return the output."""
        user_id = str(update.message.from_user.id)
        if user_id != AUTHORIZED_USER_ID:
            return

        command = " ".join(context.args)
        if not command:
            await update.message.reply_text("⚠️ **PROTOCOL ERROR:** No command provided. Usage: `/cmd ls -la`")
            return

        print(f"[Telegram] Executing Shell Command: '{command}'")
        status_msg = await update.message.reply_text("⚡ **COMMAND NULL:** Accessing local machine...")

        try:
            import subprocess
            # Execute with a 10s timeout to prevent hanging the bot
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            
            output = result.stdout if result.stdout else ""
            error = result.stderr if result.stderr else ""
            
            final_report = ""
            if output:
                # Limit output to avoid Telegram limits
                if len(output) > 3500: output = output[:3500] + "\n...[TRUNCATED]"
                final_report += f"✅ **STDOUT:**\n```bash\n{output}\n```"
            
            if error:
                if len(error) > 500: error = error[:500] + "\n...[TRUNCATED]"
                final_report += f"\n\n❌ **STDERR:**\n```bash\n{error}\n```"
                
            if not final_report:
                final_report = "✅ **COMMAND EXECUTED:** (No output returned)"

            await status_msg.edit_text(final_report, parse_mode='Markdown')
        except subprocess.TimeoutExpired:
            await status_msg.edit_text("⏳ **ACCESS TIMEOUT:** Command execution exceeded 10s threshold.")
        except Exception as e:
            await status_msg.edit_text(f"📛 **SHELL FAILURE:** {str(e)}")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = str(update.message.from_user.id)
        if user_id != AUTHORIZED_USER_ID:
            print(f"[Telegram] Security Alert: Unauthorized access attempt from {user_id}")
            await update.message.reply_text("⛔ ACCESS DENIED. ARIVU SECURITY PROTOCOLS ACTIVE.")
            return

        await update.message.reply_text(
            "💎 **ARIVU EXOSPHERE LINK ACTIVE** 💎\n\n"
            "Welcome back, sir. I am currently monitoring the 'Mark XXXIV' systems from this remote channel. "
            "You can issue any command here, and I will execute it on the primary machine."
        )

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = str(update.message.from_user.id)
        
        # 1. Security Check
        if user_id != AUTHORIZED_USER_ID:
            print(f"[Telegram] Security Alert: Blocked message from {user_id}")
            await update.message.reply_text("⛔ ACCESS DENIED.")
            return

        text = update.message.text
        print(f"[Telegram] Remote Command Received: '{text}'")
        
        # 1. Check for "save this" as a reply to media
        if "save this" in text.lower() and update.message.reply_to_message:
            reply = update.message.reply_to_message
            if reply.photo or reply.video:
                await self._archive_media(reply, context)
                return

        # 2. Inform the user we are processing text commands
        status_msg = await update.message.reply_text("⚙️ *Analyzing coordinates...*")

        # 3. Execute Command (via global commands router)
        matched, response = commands.execute(text)

        if not matched:
            response = "Sir, I couldn't find a matching protocol for that command, but I've passed it to my AI brain for analysis."

        # 4. Handle FILE protocol (Mark XI Sentinel Eye)
        if response.startswith("FILE:"):
            file_path = response.replace("FILE:", "").strip()
            if os.path.exists(file_path):
                await status_msg.edit_text("📸 **SENTINEL:** Optical data captured. Relaying to satellite...")
                with open(file_path, 'rb') as photo:
                    await update.message.reply_photo(photo=photo, caption="🦾 **SENTINEL EYE:** Visual relay complete.")
            else:
                await status_msg.edit_text("❌ **ERROR:** Optical data lost during relay.")
        else:
            # Update with final text response
            await status_msg.edit_text(f"🦾 **REPORT:**\n\n{response}")

    def run(self):
        """Starts the bot using the standard run_polling method."""
        print("[Telegram] Exosphere Link going live...")
        self.application.run_polling()

def start_bot():
    """Wrapper to run the bot in a standalone manner or thread."""
    bot = TelegramJarvis()
    bot.run()

if __name__ == "__main__":
    start_bot()
