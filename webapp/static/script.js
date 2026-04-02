const messagesContainer = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const newChatBtn = document.getElementById('newChatBtn');

// Auto-resize textarea
userInput.addEventListener('input', () => {
    userInput.style.height = 'auto';
    userInput.style.height = userInput.scrollHeight + 'px';
});

// Appends a message to the UI
function appendMessage(role, text) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${role}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    if (role === 'ai') {
        avatar.innerHTML = `<img src="/static/assets/logo.jpg" alt="Arivu" class="logo-icon">`;
    } else {
        avatar.innerHTML = `<i class="fas fa-user-circle"></i>`;
    }
    
    const content = document.createElement('div');
    content.className = 'content';
    
    msgDiv.appendChild(avatar);
    msgDiv.appendChild(content);
    messagesContainer.appendChild(msgDiv);
    
    if (role === 'ai') {
        renderAIResponse(content, text);
    } else {
        content.textContent = text;
    }
    
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Advanced AI Response Rendering with Markdown detection
async function renderAIResponse(container, text) {
    // 1. Unified Regex for Markdown or Custom markers
    const codeRegex = /```(\w+)?\n?([\s\S]*?)```|---FILE:\s*(.*?)\s*---\n([\s\S]*?)---END---/g;
    let lastIndex = 0;
    let match;

    container.innerHTML = ''; 

    while ((match = codeRegex.exec(text)) !== null) {
        // ── Text before the block ────────────────────────────────────────
        const prevText = text.substring(lastIndex, match.index).trim();
        if (prevText) {
            const p = document.createElement('div');
            p.style.marginBottom = '20px';
            p.style.lineHeight = '1.6';
            container.appendChild(p);
            // Handling bold text like **file.html**
            const formattedText = prevText.replace(/\*\*(.*?)\*\*/g, '<strong style="color:var(--accent-gold)">$1</strong>');
            p.innerHTML = formattedText; 
        }

        // ── The Code Block ────────────────────────────────────────────────
        const lang = match[1] || 'html';
        const codeContent = match[2] || match[4];
        const fileName = match[3] || (lang.toUpperCase());

        const codeContainer = document.createElement('div');
        codeContainer.className = 'code-container';
        
        // Premium HUD Template
        codeContainer.innerHTML = `
            <div class="code-header">
                <div class="file-info">
                    <div class="lang-icon"></div>
                    <span>${fileName}</span>
                </div>
                <div class="hud-actions">
                    <button class="hud-btn copy-btn" title="Copy Code">
                        <svg width="16" height="16" fill="currentColor" viewBox="0 0 24 24"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>
                    </button>
                    <button class="hud-btn" title="Edit"><svg width="16" height="16" fill="currentColor" viewBox="0 0 24 24"><path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/></svg></button>
                    <button class="hud-btn" title="Toggle Fullscreen"><svg width="16" height="16" fill="currentColor" viewBox="0 0 24 24"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg></button>
                </div>
            </div>
            <pre class="language-${lang}"><code class="language-${lang}">${escapeHtml(codeContent)}</code></pre>
        `;
        
        container.appendChild(codeContainer);
        
        // Dynamic event listener for Copy
        codeContainer.querySelector('.copy-btn').addEventListener('click', function() {
            const code = codeContainer.querySelector('code').textContent;
            copyToClipboard(this, code);
        });

        // Trigger Prism highlighting
        if (window.Prism) {
            Prism.highlightElement(codeContainer.querySelector('code'));
        }
        
        lastIndex = codeRegex.lastIndex;
    }

    // ── Remaining text ──────────────────────────────────────────────────
    const remainingText = text.substring(lastIndex).trim();
    if (remainingText) {
        const p = document.createElement('div');
        p.style.marginTop = '20px';
        const formattedText = remainingText.replace(/\*\*(.*?)\*\*/g, '<strong style="color:var(--accent-gold)">$1</strong>');
        p.innerHTML = formattedText;
        container.appendChild(p);
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Typing effect removed for complex code blocks to ensure highlighting works instantly
async function typeEffect(element, text) {
    element.textContent = text; // Fast load for now
}

function copyToClipboard(btn, text) {
    navigator.clipboard.writeText(text).then(() => {
        const originalHtml = btn.innerHTML;
        btn.innerHTML = '<svg width="16" height="16" fill="#00ff88" viewBox="0 0 24 24"><path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg>';
        btn.classList.add('copied');
        setTimeout(() => {
            btn.innerHTML = originalHtml;
            btn.classList.remove('copied');
        }, 2000);
    });
}

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    appendMessage('user', text);
    userInput.value = '';
    userInput.style.height = 'auto';

    // ── TRIGGER LOADING STATE ── (Modular HUD - Optional)
    const statusIndicator = document.querySelector('.status-indicator');
    if (statusIndicator) {
        statusIndicator.style.background = '#f85149'; // Red for processing
    }
    
    // Show Thinking Bubble
    const typingMsg = document.createElement('div');
    typingMsg.className = 'message ai typing-indicator-msg';
    typingMsg.style.marginBottom = '20px';
    typingMsg.innerHTML = `
        <div class="avatar"><img src="/static/assets/logo.jpg" alt="Arivu" class="logo-icon"></div>
        <div class="typing-indicator">
            <span>THINKING</span>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        </div>
    `;
    messagesContainer.appendChild(typingMsg);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    // Create a new AI message container for streaming
    const aiMsgDiv = document.createElement('div');
    aiMsgDiv.className = 'message ai';
    aiMsgDiv.innerHTML = '<div class="avatar"><img src="/static/assets/logo.jpg" alt="Arivu" class="logo-icon"></div><div class="content"></div>';
    const contentBox = aiMsgDiv.querySelector('.content');

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });
        
        // Remove thinking bubble and restore status as soon as stream starts
        if (typingMsg) typingMsg.remove();
        if (statusIndicator) {
            statusIndicator.style.background = '#238636'; // Back to green
        }
        
        messagesContainer.appendChild(aiMsgDiv);

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let fullText = "";

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            const chunk = decoder.decode(value, { stream: true });
            const lines = chunk.split('\n');
            
            for (const line of lines) {
                if (!line.trim()) continue;
                try {
                    const data = JSON.parse(line);
                    fullText += data.content;
                    // For streaming, we render the raw text unless we have enough to parse code
                    // Or we just re-render everything as it grows (heavy but works for now)
                    renderAIResponse(contentBox, fullText);
                    messagesContainer.scrollTop = messagesContainer.scrollHeight;
                } catch (e) { console.error("Stream parse error", e); }
            }
        }
    } catch (e) {
        if (typingMsg) typingMsg.remove();
        if (statusIndicator) {
            statusIndicator.style.background = '#238636';
        }
        appendMessage('ai', "SYSTEM ERROR: FAILED TO CONNECT TO CORE.");
    }
}

sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

const settingsModal = document.getElementById('settingsModal');
const modalTitle = document.getElementById('modalTitle');
const closeModal = document.querySelector('.close-modal');
const systemSection = document.getElementById('systemSection');
const githubSection = document.getElementById('githubSection');
const telegramSection = document.getElementById('telegramSection');
const rebootCoreBtn = document.getElementById('rebootCoreBtn');
const modalTabs = document.querySelectorAll('.modal-tab');

function switchTab(tabId) {
    currentActiveSection = tabId;
    modalTabs.forEach(tab => {
        tab.classList.toggle('active', tab.dataset.tab === tabId);
    });
    
    systemSection.style.display = tabId === 'system' ? 'block' : 'none';
    githubSection.style.display = tabId === 'github' ? 'block' : 'none';
    telegramSection.style.display = tabId === 'telegram' ? 'block' : 'none';
    
    if (tabId === 'github') loadGitHubConfig();
    if (tabId === 'telegram') loadTelegramConfig();
}

modalTabs.forEach(tab => {
    tab.addEventListener('click', () => switchTab(tab.dataset.tab));
});

async function loadGitHubConfig() {
    configStatus.textContent = "Loading GitHub parameters...";
    try {
        const res = await fetch('/get_github');
        const data = await res.json();
        ghTokenInput.value = data.token || "";
        ghUserInput.value = data.username || "";
        configStatus.textContent = "";
    } catch (e) { configStatus.textContent = "Error loading GitHub link."; }
}

async function loadTelegramConfig() {
    configStatus.textContent = "Loading Exosphere parameters...";
    try {
        const res = await fetch('/get_telegram');
        const data = await res.json();
        tgTokenInput.value = data.token || "";
        tgUserInput.value = data.user_id || "";
        configStatus.textContent = "";
    } catch (e) { configStatus.textContent = "Error loading Satellite link."; }
}

githubConfigBtn.addEventListener('click', () => {
    modalTitle.textContent = "SYSTEM CONFIGURATION";
    settingsModal.style.display = 'flex';
    switchTab('github');
});

telegramConfigBtn.addEventListener('click', () => {
    modalTitle.textContent = "SYSTEM CONFIGURATION";
    settingsModal.style.display = 'flex';
    switchTab('telegram');
});

openSettingsBtn.addEventListener('click', () => {
    modalTitle.textContent = "SYSTEM CONFIGURATION";
    settingsModal.style.display = 'flex';
    switchTab('system');
});

rebootCoreBtn.addEventListener('click', () => {
    settingsModal.style.display = 'none';
    newChatBtn.click();
});

const ghTokenInput = document.getElementById('ghToken');
const ghUserInput = document.getElementById('ghUser');
const tgTokenInput = document.getElementById('tgToken');
const tgUserInput = document.getElementById('tgUser');

const saveConfigBtn = document.getElementById('saveConfigBtn');
const configStatus = document.getElementById('configStatus');
const toggleTokenBtn = document.getElementById('toggleToken');
const toggleTgTokenBtn = document.getElementById('toggleTgToken');

let currentActiveSection = 'github';

// Legacy config loaders removed in favor of tabbed protocol

toggleTokenBtn.addEventListener('click', () => {
    const type = ghTokenInput.getAttribute('type') === 'password' ? 'text' : 'password';
    ghTokenInput.setAttribute('type', type);
    const icon = toggleTokenBtn.querySelector('i');
    icon.classList.toggle('fa-eye');
    icon.classList.toggle('fa-eye-slash');
});

toggleTgTokenBtn.addEventListener('click', () => {
    const type = tgTokenInput.getAttribute('type') === 'password' ? 'text' : 'password';
    tgTokenInput.setAttribute('type', type);
    const icon = toggleTgTokenBtn.querySelector('i');
    icon.classList.toggle('fa-eye');
    icon.classList.toggle('fa-eye-slash');
});

saveConfigBtn.addEventListener('click', async () => {
    saveConfigBtn.disabled = true;
    configStatus.textContent = "Synchronizing Neural Link...";
    
    try {
        if (currentActiveSection === 'github') {
            await fetch('/update_github', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ token: ghTokenInput.value, username: ghUserInput.value })
            });
        } else {
            await fetch('/update_telegram', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ token: tgTokenInput.value, user_id: tgUserInput.value })
            });
        }

        configStatus.style.color = "#00d4ff";
        configStatus.textContent = "SYSTEM SYNC COMPLETE. NEURAL LINK STABLE.";
        setTimeout(() => { settingsModal.style.display = 'none'; }, 1500);
    } catch (e) {
        configStatus.style.color = "#ff4444";
        configStatus.textContent = "SYNC FAILURE: Verify connection.";
    } finally {
        saveConfigBtn.disabled = false;
    }
});

// Tabbed protocol handles this now

closeModal.addEventListener('click', () => {
    settingsModal.style.display = 'none';
});

window.addEventListener('click', (e) => {
    if (e.target === settingsModal) settingsModal.style.display = 'none';
});

// Restore System Reboot logic
newChatBtn.addEventListener('click', async () => {
    messagesContainer.innerHTML = '';
    try {
        const response = await fetch('/clear', { method: 'POST' });
        const data = await response.json();
        appendMessage('ai', data.response);
    } catch (e) {
        appendMessage('ai', 'SYSTEM REBOOT COMPLETE. AGENT JARVIS READY.');
    }
});
