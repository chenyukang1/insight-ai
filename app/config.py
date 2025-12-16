from dotenv import find_dotenv, load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv(find_dotenv())

class Config(BaseSettings) :
    """
    应用配置类，从环境变量加载配置
    """
    model_config = SettingsConfigDict(
        # 告诉 Pydantic-settings 从项目根目录加载 .env 文件
        env_file='.env',
        # 允许未在类中定义的额外环境变量被忽略
        extra='ignore' 
    )

    ZHIPUAI_API_KEY: str = "YOUR_DEFAULT_KEY"
    LLM_MODEL : str = "glm-4.6"
    API_V1_STR: str = "/api/v1"

config  = Config()