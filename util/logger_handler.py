# 处理日志
import os,logging
from util.path_tool import get_abs_path
from datetime import datetime

# 日志文件路径
LOG_DIR = get_abs_path('logs')

# 确保日志目录存在
os.makedirs(LOG_DIR, exist_ok=True)

# 日志格式配置
DEFAULT_LOG_FORMAT = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s')

def get_logger(name: str = "agent", console_level=logging.INFO,file_level=logging.DEBUG,log_file=None) -> logging.Logger:
    logger = logging.getLogger(name);logger.setLevel(logging.DEBUG) # 设置日志级别
    
    # 避免重复添加Handler
    if logger.handlers:
        return logger

    # 控制台Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(DEFAULT_LOG_FORMAT)
    logger.addHandler(console_handler)

    # 文件Handler
    if log_file is None:
        log_file = os.path.join(LOG_DIR, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(file_level)
    file_handler.setFormatter(DEFAULT_LOG_FORMAT)
    logger.addHandler(file_handler)

    return logger


logger = get_logger()

if __name__ == "__main__":
    logger.debug("这是一个调试日志")
    logger.info("这是一个信息日志")
    logger.warning("这是一个警告日志")
    logger.error("这是一个错误日志")
    logger.critical("这是一个严重错误日志")