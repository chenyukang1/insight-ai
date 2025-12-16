import torch
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# --- 模型加载 ---
# 在应用启动时加载模型
try:
    model = SentenceTransformer(MODEL_NAME, device=DEVICE)
    print(f"Model {MODEL_NAME} loaded successfully on {DEVICE}.")
except Exception as e:
    print(f"Error loading model: {e}")
    exit(1)

# --- FastAPI 实例 ---
app = FastAPI(title="Embedding API Service", version="1.0")

# --- Pydantic 数据模型 ---
# 定义请求体的数据结构
class TextList(BaseModel):
    texts: list[str]
    normalize: bool = True  # 是否对向量进行归一化

# --- API 路由 ---
@app.post("/embedding")
async def get_embeddings(data: TextList):
    """
    接收文本列表，返回对应的 Embedding 向量
    """
    try:
        # 使用模型进行编码
        embeddings = model.encode(
            data.texts,
            normalize_embeddings=data.normalize,
            convert_to_tensor=True,
            show_progress_bar=False
        )

        # 将 PyTorch tensor 转换为 Python list 并返回
        # 使用 .cpu().tolist() 确保数据从 GPU 移到 CPU 并格式化
        return {
            "embeddings": embeddings.cpu().tolist(),
            "model": MODEL_NAME
        }
    except Exception as e:
        # 记录错误并返回 HTTP 500 错误
        return {"error": f"Encoding failed: {e}"}

@app.get("/health")
def health_check():
    return {"status": "ok", "device": DEVICE, "model": MODEL_NAME}