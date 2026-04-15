import os
from util.path_tool import get_abs_path
import hashlib
from util.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader

def get_file_md5(file_path:str) -> str:
    '''
    计算文件的MD5值
     - file_path: 文件路径
    '''
    if not os.path.exists(file_path):
        logger.error(f"文件不存在: {file_path}")
        return

    if not os.path.isfile(file_path):
        logger.error(f"路径不是文件: {file_path}")
        return

    md5 = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(4096)  # 每次读取4KB
                if not chunk:
                    break
                md5.update(chunk)
                return md5.hexdigest()
    except Exception as e:
        logger.error(f"计算文件MD5时发生错误: {e}")
        return

def get_allFileInDir(dir_path:str,allowedType:tuple[str]):
    '''
    获取目录下所有指定类型的文件路径
     - dir_path: 目录路径
     - allowedType: 允许的文件类型，例如 ('.txt', '.pdf')
    '''
    if not os.path.isdir(dir_path):
        logger.error(f"路径不是目录: {dir_path}")
        return []

    file_paths = []
    for file in os.listdir(dir_path):
        if file.endswith(allowedType):
            file_paths.append(os.path.join(dir_path, file))
    
    # 转成元组返回，增加不可变性
    return tuple(file_paths)

def get_PDF(file_path:str,password=None) -> list[Document] | None:
    '''
    加载PDF文件并返回Document对象
     - file_path: PDF文件路径
     - password: PDF文件密码（可选）
    '''
    try:
        loader = PyPDFLoader(file_path, password=password)
        document = loader.load()
        return document
    except Exception as e:
        logger.error(f"加载PDF文件时发生错误: {e}")
        return None
    
def get_Text(file_path:str,encoding:str='utf-8') -> list[Document] | None:
    '''
    加载文本文件并返回Document对象
     - file_path: 文本文件路径
     - encoding: 文件编码，默认为 'utf-8'
    '''
    try:
        loader = TextLoader(file_path, encoding=encoding)
        document = loader.load()
        return document
    except Exception as e:
        logger.error(f"加载文本文件时发生错误: {e}")
        return None


if __name__ == "__main__":
    # 测试文件处理工具类
    test_file = get_abs_path('config/rag.yml')
    md5_value = get_file_md5(test_file)
    print(f"文件MD5值: {md5_value}")

    test_dir = get_abs_path('config')
    allowed_types = ('.txt', '.pdf','.yml')
    files = get_allFileInDir(test_dir, allowed_types)
    print(f"目录下的指定类型文件: {files}")
