-- 文档表
CREATE TABLE document (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,          -- 关联用户
    file_name VARCHAR(255) NOT NULL,
    file_path TEXT,                 -- 文件在 OSS 或本地的存储路径
    file_type VARCHAR(50),          -- pdf, md, docx
    file_size INT,
    status VARCHAR(20) DEFAULT 'processing', -- processing, completed, error
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 文档切片表
-- 首先需要启用向量插件
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE document_chunk (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doc_id UUID REFERENCES document(id) ON DELETE CASCADE,
    content TEXT NOT NULL,          -- 切片的文本内容
    -- 向量维度：根据你用的模型定。
    -- 智谱 embedding-3 是 1024 或 2048 维
    -- OpenAI text-embedding-3-small 是 1536 维
    embedding vector(1024),
    tokens INT,                     -- 该切片消耗的 token 数
    meta_data JSONB,                -- 存储扩展信息（例如：所在页码、段落编号）
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引（非常重要！HNSW 算法在检索时极快）
CREATE INDEX ON document_chunk USING hnsw (embedding vector_cosine_ops);

-- 对话历史表
CREATE TABLE chat_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    session_id VARCHAR(100) NOT NULL, -- 同一个对话框的 ID
    role VARCHAR(20),                 -- 'user' 或 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
