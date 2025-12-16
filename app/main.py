# 创建 FastAPI 应用实例
import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from app.config import config
from app.core.chat_service import ChatService
from app.models.schamas import AnswerResponse, QuestionRequest

app = FastAPI(
    title="INSIGHT AI",
    version="1.0.0",
    description="一个基于 FastAPI 的高性能 AI 问答服务"
)

chat_service=ChatService()

@app.post(
    f"{config.API_V1_STR}/chat",
    response_model=AnswerResponse,
    summary="获取 AI 问答结果",
    description="向 AI 模型提交问题，并返回生成的答案"
)
async def chat(request: QuestionRequest):
    print(request.question)
    answer = chat_service.get_llm_answer(request.question)
    if answer == "对不起，AI服务目前不可用。":
        # 如果服务层返回错误，则抛出 HTTP 503 错误
        raise HTTPException(status_code=503, detail=answer)

    return AnswerResponse(
        question=request.question,
        answer=answer,
        model_used=config.LLM_MODEL
    )

@app.get("/api/chat")
async def chat_stream(message: str):
    def generate():
        for chunk in chat_service.get_llm_stream_answer(message):
            yield f"data: {json.dumps(chunk)}\n\n"
    return StreamingResponse(generate(), media_type="text/plain")

@app.get("/health")
def health_check():
    return {"message": "AI QA Service is Running!"}