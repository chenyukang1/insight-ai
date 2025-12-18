import logging
from pathlib import Path
from loguru import logger
from loguru._logger import Logger
import sys

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "app_{time:YYYY-MM-DD}.log"

class InterceptHandler(logging.Handler):
    def emit(self, record):
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())

def config_logger() -> Logger:
    # 1. 移除默认的控制台处理器（避免重复打印）
    logger.remove()

    # 2. 配置控制台输出 (带颜色，适合开发)
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO",
    )

    # 3. 配置输出到文件 (带滚动和压缩，适合生产)
    logger.add(
        LOG_FILE,
        rotation="10 MB",  # 文件超过10MB就自动切分
        retention="1 week",  # 保留最近一周的日志
        compression="zip",  # 旧日志压缩存储
        encoding="utf-8",
        level="DEBUG",  # 文件记录更详细的级别
        enqueue=True,  # 异步写入（非常重要！在高并发或 RAG 大吞吐量时不会阻塞主线程）
    )

    # 4. 接管 Uvicorn 的所有日志器
    # Uvicorn 有三个主要的 logger: "uvicorn", "uvicorn.error", "uvicorn.access"
    logging.getLogger("uvicorn").handlers = [InterceptHandler()]
    logging.getLogger("uvicorn.access").handlers = [InterceptHandler()]

    return logger
