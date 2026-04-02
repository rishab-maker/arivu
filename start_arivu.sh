# Navigate to the arivu directory
cd /home/rishab-eb/forantigravity/arivu
# Play startup sound (headless vlc)
cvlc --play-and-exit assets/wakeup.mp3 2>/dev/null &
# Run arivu using the virtual environment python
./venv/bin/python3 main.py
