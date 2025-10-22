class FirstAidChatbot {
    constructor() {
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        const userInput = document.getElementById('userInput');
        const sendButton = document.getElementById('sendButton');
        const loadingSpinner = document.getElementById('loadingSpinner');

        // Send message on button click
        sendButton.addEventListener('click', () => this.handleSendMessage());

        // Send message on Enter key
        userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSendMessage();
            }
        });

        // Enable/disable send button based on input
        userInput.addEventListener('input', () => {
            sendButton.disabled = userInput.value.trim() === '';
        });
    }

    async handleSendMessage() {
        const userInput = document.getElementById('userInput');
        const message = userInput.value.trim();
        
        if (!message) return;

        // Add user message to chat
        this.addMessage(message, 'user');
        userInput.value = '';
        this.setLoadingState(true);

        try {
            // First, classify the query
            const classifyResponse = await fetch('/api/classify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query: message }),
            });

            if (!classifyResponse.ok) {
                throw new Error('Classification failed');
            }

            const classification = await classifyResponse.json();
            
            let botResponse;
            
            // Use the isFirstAid boolean from the classifier
            if (classification.isFirstAid) {
                // It's a first aid question - get LLM response
                const chatResponse = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ query: message }),
                });

                if (!chatResponse.ok) {
                    throw new Error('LLM request failed');
                }

                const chatData = await chatResponse.json();
                botResponse = chatData.response || "عذراً، لم أتمكن من توليد رد.";
            } else {
                // Not a first aid question
                botResponse = "عذراً، أنا مساعد مخصص للإسعافات الأولية والاستفسارات الطبية الطارئة فقط. يرجى تقديم استفسار طبي طارئ أو استشارة طبيب مختص للحالات الأخرى.";
            }

            this.addMessage(botResponse, 'bot');
        } catch (error) {
            console.error('Error:', error);
            this.addMessage("عذراً، حدث خطأ في المعالجة. يرجى المحاولة مرة أخرى.", 'bot');
        } finally {
            this.setLoadingState(false);
        }
    }

    addMessage(content, sender) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.textContent = content;
        
        messageDiv.appendChild(messageContent);
        chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    setLoadingState(isLoading) {
        const sendButton = document.getElementById('sendButton');
        const loadingSpinner = document.getElementById('loadingSpinner');
        const buttonText = sendButton.querySelector('span');
        
        if (isLoading) {
            sendButton.disabled = true;
            buttonText.style.display = 'none';
            loadingSpinner.style.display = 'block';
        } else {
            sendButton.disabled = false;
            buttonText.style.display = 'block';
            loadingSpinner.style.display = 'none';
        }
    }
}

// Initialize the chatbot when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new FirstAidChatbot();
});
