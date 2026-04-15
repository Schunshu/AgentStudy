import os
from util.config_handler import chroma_conf
from util.path_tool import get_abs_path
from model.factory import embedding_model, chat_model
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from util.file_handler import get_Text,get_PDF,get_allFileInDir,get_file_md5
from util.logger_handler import logger
from langchain_core.documents import Document

class VectorStore:
    def __init__(self):
        self.vector_store = Chroma(
            collection_name=chroma_conf["collection_name"],
            embedding_function=embedding_model,
            persist_directory=chroma_conf["persist_directory"]
        )
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf["chunk_size"],
            chunk_overlap=chroma_conf["chunk_overlap"],
            separators=chroma_conf["separators"],
            length_function=len
        )
    
    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k": chroma_conf["k"]})


    def load_document(self):

        def check_md5_hex(file_path:str):
            if not os.path.exists(get_abs_path(chroma_conf["md5_hex_store"])):
                # 如果md5_hex_store文件不存在，创建一个空文件
                open(get_abs_path(chroma_conf["md5_hex_store"]), 'w', encoding='utf-8').close()
                return False
            
            # 如果文件存在，那么就读取出来已经存进去的md5值，挨个比对，如果有相同的就说明这个文件已经存过了，不需要再存一次了
            with open(get_abs_path(chroma_conf["md5_hex_store"]), 'r', encoding='utf-8') as f:
                for line in f.readlines():
                    strip_line = line.strip()
                    if strip_line == file_path:
                        return True  # 如果文件路径已经存在于md5_hex_store中，说明这个文件已经存过了，返回True
                return False

        def save_md5_hex(file_path:str):
            with open(get_abs_path(chroma_conf["md5_hex_store"]), 'a', encoding='utf-8') as f:
                f.write(file_path + '\n')  # 将文件路径写入md5_hex_store中，每个路径占一行
            
        def get_file_documents(file_path:str):
            if file_path.endswith('.txt'):
                return get_Text(file_path)
            elif file_path.endswith('.pdf'):
                return get_PDF(file_path)
            else:
                return []
            
        allowed_files: tuple[str] = get_allFileInDir(
            dir_path=get_abs_path(chroma_conf["data_path"]),
            allowedType=tuple(chroma_conf["allow_knowledge_file_type"])
        )# 获取所有允许的文件路径，都是绝对路径

        for file in allowed_files:
            # 遍历所有允许的文件路径
            #获取文件的md5值
            md5_file_path = get_file_md5(file)

            if check_md5_hex(md5_file_path):
                # 如果这个文件的md5值已经存在于md5_hex_store中，说明这个文件已经存过了，跳过这个文件
                logger.info(f"文件已存在于向量数据库中，跳过: {file}")
                continue

            try:
                documents:list[Document] = get_file_documents(file)
                if not documents:
                    logger.warning(f"无法加载文件，未获取到Document对象: {file}")
                    continue
                # 将文件分割成小块
                split_docs = self.spliter.split_documents(documents)
                
                if not split_docs:
                    logger.warning(f"文件分割后没有得到任何文档块: {file}")
                    continue
                # 将分割后的文档块添加到向量数据库中
                self.vector_store.add_documents(split_docs)
                # 将这个文件的md5值保存到md5_hex_store中
                save_md5_hex(md5_file_path)
                logger.info(f"成功加载文件并添加到向量数据库: {file}")
            except Exception as e:
                logger.error(f"处理文件时发生错误: {file}, 错误信息: {e}")
                continue


if __name__ == "__main__":
    vs = VectorStore()
    vs.load_document()

    re = vs.get_retriever()

    res = re.invoke("延长设备寿命")
    print(type(str(res)))
    for r in res:
        print(r.page_content)

