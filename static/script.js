const chatContainer = document.getElementById('chatContainer');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Add message to chat
function addMessage(content, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    
    // Parse content for better formatting
    if (typeof content === 'string') {
        messageContent.innerHTML = formatMessage(content);
    } else {
        messageContent.appendChild(content);
    }
    
    messageDiv.appendChild(messageContent);
    chatContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Format message text
function formatMessage(text) {
    // Escape HTML first to prevent XSS
    const escaped = escapeHtml(text);
    
    // Split by numbers followed by closing parenthesis (e.g., "1)", "2)")
    const parts = escaped.split(/(\d+\))/);
    let formatted = '';
    
    for (let i = 0; i < parts.length; i++) {
        if (parts[i].match(/\d+\)/)) {
            formatted += '<br><strong>' + parts[i] + '</strong> ';
        } else if (parts[i].trim()) {
            formatted += parts[i];
        }
    }
    
    // Wrap in paragraph
    return '<p>' + formatted + '</p>';
}

// Send message to server
async function sendMessage() {
    const message = userInput.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessage(message, true);
    
    // Clear input
    userInput.value = '';
    
    // Show loading indicator
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message bot-message';
    loadingDiv.id = 'loading';
    const loadingContent = document.createElement('div');
    loadingContent.className = 'message-content';
    loadingContent.innerHTML = '<p>Thinking...</p>';
    loadingDiv.appendChild(loadingContent);
    chatContainer.appendChild(loadingDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
    
    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
        // Remove loading indicator
        const loading = document.getElementById('loading');
        if (loading) loading.remove();
        
        // Add bot response
        addMessage(data.response, false);
        
    } catch (error) {
        console.error('Error:', error);
        
        // Remove loading indicator
        const loading = document.getElementById('loading');
        if (loading) loading.remove();
        
        // Show error message
        addMessage('Sorry, there was an error processing your request. Please try again.', false);
    }
}

// Event listeners
sendButton.addEventListener('click', sendMessage);

userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

// Focus input on load
userInput.focus();
