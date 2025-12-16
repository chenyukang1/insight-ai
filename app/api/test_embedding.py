import json
import time
import requests

API_URL = "http://127.0.0.1:8000/embedding"

TEXTS_TO_EMBED = [
    "Python 如何调用本地 API？",
    "Codespace 部署 Embedding 模型是否可行？",
    "深度学习是人工智能的核心技术。",
    "这是一个无关紧要的测试句子。"
]

# --- 发送请求 ---
def test_embedding_api(texts: list):
    payload = {
        "texts": texts,
        "normalize": True  # 假设你的 API 支持归一化参数
    }
    headers = {"Content-Type": "application/json"}
    start_time = time.time()

    try:
        response = requests.post(
            url=API_URL,
            headers=headers,
            data=json.dumps(payload),
            timeout=10
        )
    
        if response.status_code == 200:
            data = response.json()
            embeddings = data.get("embeddings")

            # 打印结果和性能信息
            if embeddings and isinstance(embeddings, list) and len(embeddings) > 0:
                end_time = time.time()
                print("--- API 调用成功 ---")
                print(f"总耗时: {end_time - start_time:.4f} 秒")
                print(f"处理文本数量: {len(embeddings)}")
                print(f"向量维度 (dim): {len(embeddings[0])}")
                print(f"第一句话的向量片段: {embeddings[0][:5]}...")
            else:
                print("--- API 响应异常：未返回向量数据 ---")
                print(data)
        else:
            print(f"--- API 调用失败：HTTP 状态码 {response.status_code} ---")
            print(f"错误信息: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("--- 错误：无法连接到 API 服务 ---")
        print(f"请确认 Uvicorn 是否正在运行在 {API_URL} 上。")
    except Exception as e:
        print(f"--- 发生未知错误：{e} ---")

if __name__ == "__main__":
    test_embedding_api(TEXTS_TO_EMBED)