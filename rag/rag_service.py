'''
总结服务类：用户提问，搜索参考资料，将提问和参考资料提交给模型，让模型总结回复
'''
from rag.vectorStore import VectorStore
from util.prompts_handler import load_rag_prompt
from model.factory import chat_model
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document


# 自定义函数，打印一下提示词
def print_prompt(pro):
    print("="*20)
    print(pro.to_string())
    print("="*20)
    return pro

class RagSummarizeService:
    def __init__(self):
        self.vector_store = VectorStore()
        self.retriever = self.vector_store.get_retriever()
        self.prompt_text = load_rag_prompt()
        self.model = chat_model
        self.prompt_template = PromptTemplate.from_template(self.prompt_text)
        self.chain = self._init_chain()

    def _init_chain(self):
            chain = self.prompt_template | print_prompt | self.model | StrOutputParser()
            return chain
        
    def retriever_docs(self, query:str) -> list[Document]:
            return self.retriever.invoke(query)
        
    def rag_summarize(self,query:str) -> str:
            # 参考资料
            context_docs = self.retriever_docs(query)

            context = ""
            counter = 0
            for doc in context_docs:
                counter += 1
                context += f"【参考资料{counter}】：{doc.page_content} | 参考元数据:{doc.metadata}\n"

            return self.chain.invoke({"input": query, "context": context})
        

if __name__ == "__main__":
    rag_service = RagSummarizeService()
    # query = "如何延长设备寿命？"
    query = "维修"
    answer = rag_service.rag_summarize(query)
    print("RAG总结回复:", answer)