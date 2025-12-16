class AIChat {
    constructor() {
        this.messages = document.getElementById('messages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.chatContainer = document.getElementById('chatContainer');

        // 配置后端API地址
        this.apiBaseUrl = this.getApiBaseUrl();

        this.initEventListeners();
    }

    getApiBaseUrl() {
        // 方法1: 从环境变量获取（如果在Node.js环境中）
        // 方法2: 从配置对象获取
        // 方法3: 默认配置

        // 检查是否有全局配置
        if (window.AI_CHAT_CONFIG && window.AI_CHAT_CONFIG.apiBaseUrl) {
            return window.AI_CHAT_CONFIG.apiBaseUrl;
        }

        // 检查是否在开发环境
        if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
            // 开发环境，假设后端运行在8000端口
            return 'http://localhost:8000';
        }

        // 生产环境，使用当前域名
        return '';
    }

    initEventListeners() {
        // 发送按钮点击事件
        this.sendButton.addEventListener('click', () => this.sendMessage());

        // 输入框回车发送
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // 输入框自动调整高度
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 120) + 'px';
        });
    }

    sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // 清空输入框
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';

        // 添加用户消息
        this.addMessage(message, 'user');

        // 禁用发送按钮
        this.setSendButtonState(false);

        // 开始流式请求
        this.startStreamRequest(message);
    }

    addMessage(content, type, isStreaming = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message flex justify-start mb-4';

        const messageContent = document.createElement('div');

        if (type === 'user') {
            messageDiv.className = 'message flex justify-end mb-4';
            messageContent.className = 'bg-blue-500 text-white p-3 rounded-lg max-w-[80%]';
        } else if (type === 'assistant') {
            messageContent.className = 'bg-gray-100 text-gray-700 p-3 rounded-lg max-w-[80%] whitespace-pre-wrap';
        }

        if (isStreaming) {
            messageContent.classList.add('typing-indicator');
            messageDiv.id = 'currentStreamingMessage';
        }

        messageContent.textContent = content;
        messageDiv.appendChild(messageContent);

        this.messages.appendChild(messageDiv);
        this.scrollToBottom();

        return messageContent;
    }

    updateStreamingMessage(content, messageElement) {
        if (messageElement) {
            messageElement.textContent = content;
            messageElement.classList.remove('typing-indicator');
        }
        this.scrollToBottom();
    }

    scrollToBottom() {
        this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
    }

    setSendButtonState(enabled) {
        this.sendButton.disabled = !enabled;
        if (enabled) {
            this.sendButton.classList.remove('bg-gray-400', 'cursor-not-allowed');
            this.sendButton.classList.add('bg-blue-500', 'hover:bg-blue-600');
        } else {
            this.sendButton.classList.remove('bg-blue-500', 'hover:bg-blue-600');
            this.sendButton.classList.add('bg-gray-400', 'cursor-not-allowed');
        }
    }

    async startStreamRequest(message) {
        // 创建正在输入的消息元素
        let streamingMessageElement = this.addMessage('正在思考中...', 'assistant', true);
        let accumulatedContent = '';

        try {
            // 构建API URL
            const apiUrl = `${this.apiBaseUrl}/api/chat?message=${encodeURIComponent(message)}`;
            console.log('连接到API:', apiUrl); // 调试信息

            // 创建EventSource连接
            const eventSource = new EventSource(apiUrl);

            eventSource.onmessage = (event) => {
                try {
                    const result = JSON.parse(event.data);

                    // 从 result.output.content 获取文本内容
                    if (result.output && result.output.content) {
                        accumulatedContent += result.output.content;
                        this.updateStreamingMessage(accumulatedContent, streamingMessageElement);
                    }

                    // 检查结束标识 result.metadata.finishReason === STOP
                    if (result.metadata && result.metadata.finishReason === 'STOP') {
                        eventSource.close();
                        this.finishStreamingMessage(streamingMessageElement);
                        this.setSendButtonState(true);
                    }

                } catch (error) {
                    console.error('解析响应数据出错:', error);
                }
            };

            eventSource.onerror = (error) => {
                console.error('EventSource连接出错:', error);
                eventSource.close();

                if (accumulatedContent === '') {
                    this.updateStreamingMessage('抱歉，连接服务器时出现错误，请稍后重试。', streamingMessageElement);
                } else {
                    this.updateStreamingMessage(accumulatedContent + '\n\n[连接中断]', streamingMessageElement);
                }

                this.finishStreamingMessage(streamingMessageElement);
                this.setSendButtonState(true);
            };

            // 设置超时处理
            const timeout = setTimeout(() => {
                if (eventSource.readyState !== EventSource.CLOSED) {
                    eventSource.close();
                    if (accumulatedContent === '') {
                        this.updateStreamingMessage('请求超时，请检查网络连接后重试。', streamingMessageElement);
                    }
                    this.finishStreamingMessage(streamingMessageElement);
                    this.setSendButtonState(true);
                }
            }, 60000); // 60秒超时

            eventSource.addEventListener('close', () => {
                clearTimeout(timeout);
            });

        } catch (error) {
            console.error('发送请求时出错:', error);
            this.updateStreamingMessage('发送消息时出现错误，请重试。', streamingMessageElement);
            this.finishStreamingMessage(streamingMessageElement);
            this.setSendButtonState(true);
        }
    }

    finishStreamingMessage(element) {
        if (element && element.classList.contains('typing-indicator')) {
            element.classList.remove('typing-indicator');
        }

        // 移除当前流式消息的ID标记
        const streamingMessage = document.getElementById('currentStreamingMessage');
        if (streamingMessage) {
            streamingMessage.removeAttribute('id');
        }
    }
}

// 页面加载完成后初始化聊天功能
document.addEventListener('DOMContentLoaded', () => {
    new AIChat();
});