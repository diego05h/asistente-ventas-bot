// Asistente Virtual 3CB - JavaScript Cliente CORREGIDO
class ChatBot {
    constructor() {
        this.initializeElements();
        this.initializeEventListeners();
        this.initializeChat();
        this.setupAutoResize();
    }

    initializeElements() {
        // Elementos principales
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.loadingModal = document.getElementById('loadingModal');
        this.languageSelector = document.getElementById('languageSelector');
        this.clearHistoryBtn = document.getElementById('clearHistoryBtn');
        this.charCount = document.getElementById('charCount');

        // Estado de la conversación
        this.conversationHistory = [];
        this.userInfo = {};
        this.currentLanguage = 'es';
        this.isTyping = false;
        this.maxRetries = 3;
        this.retryCount = 0;
    }

    initializeEventListeners() {
        // Envío de mensajes
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Contador de caracteres
        this.messageInput.addEventListener('input', () => this.updateCharCount());

        // Controles de idioma
        this.languageSelector.addEventListener('change', (e) => {
            this.changeLanguage(e.target.value);
        });

        // Limpiar historial
        this.clearHistoryBtn.addEventListener('click', () => this.clearHistory());

        // Auto-enfoque en el input
        this.messageInput.focus();
    }

    async initializeChat() {
        try {
            this.showLoading(true);
            
            // Cargar historial si existe
            await this.loadConversationHistory();
            
            // Verificar salud del sistema
            await this.checkSystemHealth();
            
            this.showLoading(false);
            
        } catch (error) {
            console.error('Error inicializando chat:', error);
            this.showError('Error inicializando el asistente');
            this.showLoading(false);
        }
    }

    setupAutoResize() {
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 120) + 'px';
        });
    }

    updateCharCount() {
        const count = this.messageInput.value.length;
        this.charCount.textContent = count;
        
        if (count > 450) {
            this.charCount.style.color = 'var(--error-color)';
        } else if (count > 400) {
            this.charCount.style.color = 'var(--warning-color)';
        } else {
            this.charCount.style.color = 'var(--text-muted)';
        }
    }

    async loadConversationHistory() {
        try {
            const response = await fetch('/api/history');
            const data = await response.json();
            
            // CORREGIDO: Manejar el formato correcto del historial
            if (Array.isArray(data)) {
                data.forEach(item => {
                    if (item.sender === 'user') {
                        this.addMessageToChat(item.text, true);
                    } else if (item.sender === 'assistant') {
                        this.addMessageToChat(item.text, false);
                    }
                });
            }
            
        } catch (error) {
            console.error('Error cargando historial:', error);
        }
    }

    async checkSystemHealth() {
        try {
            const response = await fetch('/health');
            const data = await response.json();
            
            if (!data.rag_available) {
                this.showWarning('Sistema RAG no disponible. Las respuestas pueden ser limitadas.');
            }
            
        } catch (error) {
            console.error('Error verificando salud del sistema:', error);
        }
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message || this.isTyping) return;

        // Validar longitud
        if (message.length > 500) {
            this.showError('El mensaje es demasiado largo (máximo 500 caracteres)');
            return;
        }

        // Agregar mensaje del usuario
        this.addMessageToChat(message, true);
        this.messageInput.value = '';
        this.updateCharCount();

        // Mostrar indicador de escritura
        this.showTyping();

        try {
            // Enviar al servidor CORREGIDO: usando /api/chat
            const response = await this.sendToServer(message);
            
            this.hideTyping();
            
            if (response.status === 'success') {
                // Agregar respuesta del bot
                this.addMessageToChat(response.response, false);
                
                // NUEVO: Mostrar confirmación de lead enviado
                if (response.lead_enviado) {
                    this.showInfo('✅ Datos de contacto guardados correctamente');
                }
                
                // Actualizar información de usuario si se detectó
                if (response.user_info && (response.user_info.nombre || response.user_info.email)) {
                    this.userInfo = { ...this.userInfo, ...response.user_info };
                    
                    // NUEVO: Mostrar qué datos se detectaron
                    const detectedInfo = [];
                    if (response.user_info.nombre) {
                        detectedInfo.push(`Nombre: ${response.user_info.nombre}`);
                    }
                    if (response.user_info.email) {
                        detectedInfo.push(`Email: ${response.user_info.email}`);
                    }
                    
                    if (detectedInfo.length > 0) {
                        setTimeout(() => {
                            this.showInfo(`📋 Datos detectados: ${detectedInfo.join(', ')}`);
                        }, 1000);
                    }
                }
                
                // Actualizar contexto
                if (response.contexto) {
                    console.log('Contexto de conversación:', response.contexto);
                }
                
                this.retryCount = 0; // Reset retry count on success
                
            } else {
                throw new Error(response.error || 'Error desconocido');
            }
            
        } catch (error) {
            console.error('Error enviando mensaje:', error);
            this.hideTyping();
            
            if (this.retryCount < this.maxRetries) {
                this.retryCount++;
                this.showError(`Error de conexión. Reintentando... (${this.retryCount}/${this.maxRetries})`);
                
                // Reintentar después de 2 segundos
                setTimeout(() => this.sendMessage(), 2000);
            } else {
                this.showError('No se pudo procesar tu mensaje. Por favor, intenta de nuevo.');
                this.retryCount = 0;
            }
        }
    }

    async sendToServer(message) {
        // CORREGIDO: Usar la ruta correcta /api/chat
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                timestamp: new Date().toISOString()
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        return await response.json();
    }

    addMessageToChat(message, isUser) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
        
        // Procesar mensaje (saltos de línea, etc.)
        const processedMessage = this.processMessage(message);
        messageDiv.innerHTML = processedMessage;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
        
        // Añadir al historial local
        if (isUser) {
            this.conversationHistory.push({ user: message, bot: '', timestamp: new Date().toISOString() });
        } else {
            // Actualizar último mensaje del bot en el historial
            const lastUserMessage = this.conversationHistory[this.conversationHistory.length - 1];
            if (lastUserMessage && !lastUserMessage.bot) {
                lastUserMessage.bot = message;
                lastUserMessage.timestamp = new Date().toISOString();
            }
        }
    }

    processMessage(message) {
        // Convertir saltos de línea en <br>
        return message.replace(/\n/g, '<br>');
    }

    showTyping() {
        this.isTyping = true;
        this.typingIndicator.style.display = 'flex';
        this.chatMessages.appendChild(this.typingIndicator);
        this.scrollToBottom();
    }

    hideTyping() {
        this.isTyping = false;
        this.typingIndicator.style.display = 'none';
    }

    scrollToBottom() {
        setTimeout(() => {
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        }, 100);
    }

    showLoading(show) {
        this.loadingModal.style.display = show ? 'flex' : 'none';
    }

    showError(message) {
        this.addSystemMessage(message, 'error');
    }

    showWarning(message) {
        this.addSystemMessage(message, 'warning');
    }

    showInfo(message) {
        this.addSystemMessage(message, 'info');
    }

    addSystemMessage(message, type = 'info') {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message bot-message system-message ${type}`;
        messageDiv.innerHTML = `<strong>${this.getIconForType(type)} ${message}</strong>`;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.remove();
            }
        }, 5000);
    }

    getIconForType(type) {
        const icons = {
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️'
        };
        return icons[type] || 'ℹ️';
    }

    async changeLanguage(language) {
        this.currentLanguage = language;
        this.showInfo(`Idioma cambiado a ${this.getLanguageName(language)}`);
        
        // Aquí se podría implementar lógica para traducir la interfaz
        // Por ahora solo cambiamos el placeholder
        this.updatePlaceholder();
    }

    getLanguageName(language) {
        const names = {
            'es': 'Español',
            'en': 'English',
            'fr': 'Français',
            'pt': 'Português'
        };
        return names[language] || 'Español';
    }

    updatePlaceholder() {
        const placeholders = {
            'es': 'Escribe tu pregunta...',
            'en': 'Write your question...',
            'fr': 'Écrivez votre question...',
            'pt': 'Escreva sua pergunta...'
        };
        
        this.messageInput.placeholder = placeholders[this.currentLanguage] || placeholders['es'];
    }

    async clearHistory() {
        try {
            const response = await fetch('/api/clear_history', {
                method: 'POST'
            });
            
            if (response.ok) {
                this.conversationHistory = [];
                this.userInfo = {};
                
                // Limpiar UI
                const messagesToRemove = this.chatMessages.querySelectorAll('.message:not(.welcome-message)');
                messagesToRemove.forEach(msg => msg.remove());
                
                this.showInfo('Historial de conversación limpiado');
            } else {
                throw new Error('Error del servidor');
            }
        } catch (error) {
            console.error('Error limpiando historial:', error);
            this.showError('No se pudo limpiar el historial');
        }
    }
}

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    new ChatBot();
});

// Manejo de errores globales
window.addEventListener('error', (event) => {
    console.error('Error global:', event.error);
});

window.addEventListener('unhandledrejection', (event) => {
    console.error('Promise rechazada:', event.reason);
});