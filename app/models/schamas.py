from pydantic import BaseModel, Field

class QuestionRequest(BaseModel):
    """
    定义问答 API 的输入请求体结构
    """
    question: str = Field(
        ..., 
        min_length=5, 
        max_length=500,
        description="用户想要提问的问题。"
    )

class AnswerResponse(BaseModel):
    """
    定义问答 API 的输出响应体结构
    """
    question: str = Field(..., description="原始问题")
    answer: str = Field(..., description="AI 模型生成的答案")
    model_used: str = Field(..., description="使用的 LLM 模型名称")