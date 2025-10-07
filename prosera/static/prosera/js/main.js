// Prosera AI Chatbot JavaScript

class ProseraAI {
    constructor() {
        this.sessionId = null;
        this.isLoading = false;
        this.chart = null;
        this.apiBaseUrl = '';
        
        // Initialize session
        this.initializeSession();
    }

    async initializeSession() {
        try {
            const response = await axios.post('/api/chat/session/');
            this.sessionId = response.data.session_id;
            console.log('Session initialized:', this.sessionId);
        } catch (error) {
            console.error('Failed to initialize session:', error);
            this.showError('Failed to initialize chat session');
        }
    }

    async sendMessage(message = null) {
        if (this.isLoading) return;

        const input = document.getElementById('chat-input');
        const messageText = message || input.value.trim();
        
        if (!messageText) return;

        // Clear input if using the input field
        if (!message) input.value = '';

        // Add user message to chat
        this.addMessage('user', messageText);
        
        // Show typing indicator
        this.showTypingIndicator();
        
        this.isLoading = true;

        try {
            const response = await axios.post('/api/chat/message/', {
                message: messageText,
                session_id: this.sessionId
            });

            // Remove typing indicator
            this.hideTypingIndicator();
            
            // Add AI response to chat
            this.addMessage('assistant', response.data.response);
            
            // Update session ID if new one was created
            if (response.data.session_id) {
                this.sessionId = response.data.session_id;
            }

        } catch (error) {
            console.error('Error sending message:', error);
            this.hideTypingIndicator();
            this.addMessage('system', 'Sorry, I encountered an error. Please try again.');
        } finally {
            this.isLoading = false;
        }
    }

    addMessage(type, content) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        
        const now = new Date();
        const timeString = now.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        
        let icon = '';
        let sender = '';
        
        switch(type) {
            case 'user':
                icon = '<i class="fas fa-user me-2"></i>';
                sender = 'You:';
                break;
            case 'assistant':
                icon = '<i class="fas fa-robot me-2"></i>';
                sender = 'AI Assistant:';
                break;
            case 'system':
                icon = '<i class="fas fa-info-circle me-2"></i>';
                sender = 'System:';
                break;
        }

        messageDiv.innerHTML = `
            <div class="message-content">
                ${icon}<strong>${sender}</strong> ${this.formatMessage(content)}
            </div>
            <small class="text-muted">${timeString}</small>
        `;

        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    formatMessage(content) {
        // Basic markdown-like formatting
        content = content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        content = content.replace(/\*(.*?)\*/g, '<em>$1</em>');
        content = content.replace(/\n/g, '<br>');
        
        // Format numbers as currency where appropriate
        content = content.replace(/\$(\d+(?:,\d{3})*(?:\.\d{2})?)/g, '<span class="text-success fw-bold">$$$1</span>');
        
        return content;
    }

    showTypingIndicator() {
        const messagesContainer = document.getElementById('chat-messages');
        const typingDiv = document.createElement('div');
        typingDiv.id = 'typing-indicator';
        typingDiv.className = 'typing-indicator';
        typingDiv.innerHTML = `
            <i class="fas fa-robot me-2"></i>
            <span class="me-2">AI is thinking</span>
            <div class="typing-dots">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        messagesContainer.appendChild(typingDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    clearChat() {
        const messagesContainer = document.getElementById('chat-messages');
        messagesContainer.innerHTML = `
            <div class="message assistant-message">
                <div class="message-content">
                    <i class="fas fa-robot me-2"></i>
                    <strong>AI Assistant:</strong> Hello! I'm your Prosera AI assistant. I can help you analyze order data, generate insights, and answer questions about your business metrics. What would you like to know?
                </div>
                <small class="text-muted">Just now</small>
            </div>
        `;
        
        // Initialize new session
        this.initializeSession();
    }

    async loadSummary() {
        try {
            this.showLoading('quick-stats');
            const response = await axios.get('/api/data/summary/?days=30');
            this.displayQuickStats(response.data);
        } catch (error) {
            console.error('Error loading summary:', error);
            this.showError('Failed to load summary data');
        }
    }

    async loadTrends() {
        try {
            const response = await axios.get('/api/data/trends/?days=90');
            this.updateChart(response.data);
            this.sendMessage('Show me the current trends analysis');
        } catch (error) {
            console.error('Error loading trends:', error);
            this.showError('Failed to load trends data');
        }
    }

    async loadPredictions() {
        try {
            const response = await axios.get('/api/data/predictions/?days_ahead=30');
            this.sendMessage('What are the predictions for next month?');
        } catch (error) {
            console.error('Error loading predictions:', error);
            this.showError('Failed to load predictions');
        }
    }

    async loadRecentOrders() {
        try {
            const response = await axios.get('/api/data/orders/?per_page=5');
            this.displayRecentOrders(response.data.orders);
        } catch (error) {
            console.error('Error loading recent orders:', error);
            this.showError('Failed to load recent orders');
        }
    }

    displayQuickStats(data) {
        const container = document.getElementById('quick-stats');
        
        if (data.error) {
            container.innerHTML = `
                <div class="text-center text-muted">
                    <i class="fas fa-exclamation-triangle"></i>
                    <p class="mt-2">${data.error}</p>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="quick-stat-item">
                <span class="quick-stat-label">Total Orders</span>
                <span class="quick-stat-value">${data.total_orders || 0}</span>
            </div>
            <div class="quick-stat-item">
                <span class="quick-stat-label">Total Revenue</span>
                <span class="quick-stat-value">$${this.formatNumber(data.total_revenue || 0)}</span>
            </div>
            <div class="quick-stat-item">
                <span class="quick-stat-label">Avg Order Value</span>
                <span class="quick-stat-value">$${this.formatNumber(data.average_order_value || 0)}</span>
            </div>
            <div class="quick-stat-item">
                <span class="quick-stat-label">Unique Buyers</span>
                <span class="quick-stat-value">${data.unique_buyers || 0}</span>
            </div>
            <div class="quick-stat-item">
                <span class="quick-stat-label">Payment Rate</span>
                <span class="quick-stat-value">${(data.payment_rate || 0).toFixed(1)}%</span>
            </div>
        `;
    }

    displayRecentOrders(orders) {
        const container = document.getElementById('recent-orders');
        
        if (!orders || orders.length === 0) {
            container.innerHTML = `
                <div class="text-center text-muted">
                    <i class="fas fa-inbox"></i>
                    <p class="mt-2">No recent orders</p>
                </div>
            `;
            return;
        }

        const ordersHtml = orders.map(order => `
            <div class="order-item">
                <div class="order-id">#${order.order_id}</div>
                <div class="text-muted small">${order.buyer_name}</div>
                <div class="order-amount">$${this.formatNumber(order.grand_total_amount)}</div>
            </div>
        `).join('');

        container.innerHTML = ordersHtml;
    }

    updateChart(trendsData) {
        const ctx = document.getElementById('trendsChart');
        
        if (this.chart) {
            this.chart.destroy();
        }

        // Prepare chart data (simplified for demo)
        const chartData = {
            labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
            datasets: [{
                label: 'Orders',
                data: [
                    trendsData.daily_average_orders * 7 * 0.8,
                    trendsData.daily_average_orders * 7 * 0.9,
                    trendsData.daily_average_orders * 7 * 1.1,
                    trendsData.daily_average_orders * 7
                ],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4
            }]
        };

        this.chart = new Chart(ctx, {
            type: 'line',
            data: chartData,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            display: false
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
    }

    async syncOrders() {
        try {
            this.showNotification('Syncing orders...', 'info');
            const response = await axios.post('/api/admin/sync/', {
                enterprise_id: 1
            });
            
            this.showNotification(response.data.message, 'success');
            
            // Refresh data after sync
            setTimeout(() => {
                this.loadSummary();
                this.loadRecentOrders();
            }, 1000);
            
        } catch (error) {
            console.error('Error syncing orders:', error);
            this.showNotification('Failed to sync orders', 'error');
        }
    }

    async generateReport() {
        try {
            this.showNotification('Generating comprehensive report...', 'info');
            const response = await axios.get('/api/admin/report/?days=30');
            
            // Display report in chat
            this.addMessage('assistant', response.data.report);
            this.showNotification('Report generated successfully', 'success');
            
        } catch (error) {
            console.error('Error generating report:', error);
            this.showNotification('Failed to generate report', 'error');
        }
    }

    showLoading(elementId) {
        const element = document.getElementById(elementId);
        if (element) {
            element.innerHTML = `
                <div class="text-center">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mt-2 text-muted">Loading...</p>
                </div>
            `;
        }
    }

    showError(message) {
        this.showNotification(message, 'error');
    }

    showNotification(message, type = 'info') {
        // Create toast notification
        const toastContainer = document.getElementById('toast-container') || this.createToastContainer();
        
        const toastId = 'toast-' + Date.now();
        const toastHtml = `
            <div id="${toastId}" class="toast align-items-center text-white bg-${this.getBootstrapColor(type)} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fas fa-${this.getIcon(type)} me-2"></i>${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement);
        toast.show();
        
        // Remove toast element after it's hidden
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }

    createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '1055';
        document.body.appendChild(container);
        return container;
    }

    getBootstrapColor(type) {
        const colors = {
            'success': 'success',
            'error': 'danger',
            'warning': 'warning',
            'info': 'primary'
        };
        return colors[type] || 'primary';
    }

    getIcon(type) {
        const icons = {
            'success': 'check-circle',
            'error': 'exclamation-triangle',
            'warning': 'exclamation-circle',
            'info': 'info-circle'
        };
        return icons[type] || 'info-circle';
    }

    formatNumber(num) {
        if (typeof num === 'string') {
            num = parseFloat(num);
        }
        return num.toLocaleString('en-US', {
            minimumFractionDigits: 0,
            maximumFractionDigits: 2
        });
    }

    handleKeyPress(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            this.sendMessage();
        }
    }

    askQuestion(question) {
        // Close modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('samplesModal'));
        if (modal) {
            modal.hide();
        }
        
        // Send the question
        this.sendMessage(question);
    }
}

// Global instance
let proseraAI;

// Global functions for HTML onclick handlers
function sendMessage() {
    proseraAI.sendMessage();
}

function clearChat() {
    proseraAI.clearChat();
}

function loadSummary() {
    proseraAI.loadSummary();
}

function loadTrends() {
    proseraAI.loadTrends();
}

function loadPredictions() {
    proseraAI.loadPredictions();
}

function syncOrders() {
    proseraAI.syncOrders();
}

function generateReport() {
    proseraAI.generateReport();
}

function handleKeyPress(event) {
    proseraAI.handleKeyPress(event);
}

function askQuestion(question) {
    proseraAI.askQuestion(question);
}

// Initialize application
function initializeApp() {
    proseraAI = new ProseraAI();
    
    // Load initial data
    setTimeout(() => {
        proseraAI.loadSummary();
        proseraAI.loadRecentOrders();
    }, 1000);
    
    console.log('Prosera AI Chatbot initialized');
}
