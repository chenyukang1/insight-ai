from loguru import logger
from zhipuai import ZhipuAI
from app.core.config import config

client = ZhipuAI(
    api_key=config.ZHIPUAI_API_KEY
)

class ChatService:
    """
    处理与 LLM 交互的业务逻辑服务
    """
    def get_llm_answer(self, question: str) -> str:
        """
        调用 LLM 模型并返回答案
        """
        try:
            # 构造发送给模型的提示
            system_prompt = "你是一个专业的AI助手，请简洁准确地回答用户的问题。"

            response = client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                temperature=0.7,
                max_tokens=500
            )
            if response.model:
                logger.debug(f"model: {response.model}")

            logger.debug(f"created: {response.created}")
            logger.debug(f"choices: {response.choices}")
            logger.debug(f"request_id: {response.request_id}")
            logger.debug(f"id: {response.id}")
            logger.debug(f"usage: {response.usage}")

            # 返回模型的回答内容
            return response.choices[0].message.reasoning_content or ""

        except Exception as e:
            # 实际项目中应处理更详细的错误，如 API Key 无效、速率限制等
            logger.error(f"LLM API 调用失败: {e}")
            return "对不起，AI服务目前不可用。"

    def get_llm_stream_answer(self, question: str):
        """
        调用 LLM 模型并返回流式答案
        """
        try:
            # 构造发送给模型的提示
            system_prompt = "你是一个善解人意的美女老师。请直接给出答案，不要进行任何分析或开场白"

            response = client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                temperature=0.7,
                max_tokens=500,
                stream=True  # 启用流式输出
            )

            for chunk in response:
                # 检查是否有内容
                reasoning_content = getattr(chunk.choices[0].delta, "reasoning_content", None)
                finish_reason = getattr(chunk.choices[0], "finish_reason", None)
                if reasoning_content:
                    # 返回符合前端要求的格式
                    yield {
                        "output": {
                            "content": reasoning_content
                        }
                        # "metadata": {
                        #     "finishReason": None
                        # }
                    }

                # 检查是否完成
                if finish_reason:
                    logger.info("本次对话完成")
                    logger.info(f"对话结束原因: {finish_reason}")
                    if chunk.usage:
                        logger.info(f"输入token: {chunk.usage.prompt_tokens}")
                        logger.info(f"输出token: {chunk.usage.completion_tokens}")
                    yield {
                        "metadata": {
                            "finishReason": finish_reason,
                            "prompt_tokens": chunk.usage.prompt_tokens if chunk.usage else "",
                            "completion_tokens": chunk.usage.completion_tokens if chunk.usage else ""
                        }
                    }
                    break

        except Exception as e:
            logger.error(f"LLM 流式 API 调用失败: {e}")
            yield {
                "output": {
                    "content": "对不起，AI服务目前不可用。"
                },
                "metadata": {
                    "finishReason": "STOP"
                }
            }
