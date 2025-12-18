# 创建 FastAPI 应用实例
import json
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from loguru import logger
from app.core.config import config
from app.services.chat import ChatService
from app.core.logger import config_logger
from app.models.chat import ChatResponse, ChatRequest
from app.models.base import BaseResponse

app = FastAPI(
    title="INSIGHT AI",
    version="1.0.0",
    description="一个基于 FastAPI 的高性能 AI 问答服务"
)

chat_service=ChatService()

custom_logger = config_logger()

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, ex: RequestValidationError):
    logger.error(f"{request.url.path} 参数校验失败: {ex.errors()}")
    return JSONResponse(
        status_code=400,
        content=BaseResponse.error(code=400, message=f"参数非法:{str(ex.errors())}").model_dump()
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, ex: Exception):
    logger.error(f"{request.url.path} 请求失败: {ex}")
    return JSONResponse(
        status_code=500,
        content=BaseResponse.error(code=500, message=f"内部服务器错误:{str(ex)}").model_dump()
    )

@app.post(
    f"{config.API_V1_STR}/chat",
    response_model=ChatResponse,
    summary="获取 AI 问答结果",
    description="向 AI 模型提交问题，并返回生成的答案"
)
async def chat(request: ChatRequest):
    answer = chat_service.get_llm_answer(request.question)
    if answer == "对不起，AI服务目前不可用。":
        # 如果服务层返回错误，则抛出 HTTP 503 错误
        raise HTTPException(status_code=503, detail=answer)

    return ChatResponse(
        question=request.question,
        answer=answer,
        model_used=config.LLM_MODEL
    )

@app.post(
    f"{config.API_V1_STR}/chat/stream",
    response_model=None,
    summary="获取 AI 问答结果【流式】",
    description="向 AI 模型提交问题，并返回生成的答案【流式】"
)
async def chat_stream(request: ChatRequest):
    def generate():
        for chunk in chat_service.get_llm_stream_answer(request.question):
            yield f"data: {json.dumps(chunk)}\n\n"
    return StreamingResponse(generate(), media_type="text/event-stream")

@app.get("/health")
def health_check():
    return {"message": "AI QA Service is Running!"}
