from zhipuai import ZhipuAI
from app.config import config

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
            print(f"model: {response.model}")
            print(f"created: {response.created}")
            print(f"choices: {response.choices}")
            print(f"request_id: {response.request_id}")
            print(f"id: {response.id}")
            print(f"usage: {response.usage}")

            # 返回模型的回答内容
            return response.choices[0].message.reasoning_content

        except Exception as e:
            # 实际项目中应处理更详细的错误，如 API Key 无效、速率限制等
            print(f"LLM API 调用失败: {e}")
            return "对不起，AI服务目前不可用。"

    def get_llm_stream_answer(self, question: str):
        """
        调用 LLM 模型并返回流式答案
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
                max_tokens=500,
                stream=True  # 启用流式输出
            )

            for chunk in response:
                # 检查是否有内容
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    # 返回符合前端要求的格式
                    yield {
                        "output": {
                            "content": content
                        },
                        "metadata": {
                            "finishReason": None
                        }
                    }

                # 检查是否完成
                if chunk.choices[0].finish_reason == "stop":
                    yield {
                        "output": {
                            "content": ""
                        },
                        "metadata": {
                            "finishReason": "STOP"
                        }
                    }
                    break

        except Exception as e:
            print(f"LLM 流式 API 调用失败: {e}")
            yield {
                "output": {
                    "content": "对不起，AI服务目前不可用。"
                },
                "metadata": {
                    "finishReason": "STOP"
                }
            }