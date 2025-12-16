// AI聊天应用配置
window.AI_CHAT_CONFIG = {
    // 后端API基础URL
    // 开发环境示例: 'http://localhost:8000'
    // 生产环境示例: 'https://your-domain.com' 或 ''（使用相对路径）
    apiBaseUrl: 'http://localhost:8000',

    // 其他配置选项
    settings: {
        // 超时时间（毫秒）
        timeout: 60000,

        // 是否启用调试模式
        debug: true,

        // 请求重试次数
        retryCount: 3
    }
};