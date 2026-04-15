# 存放agent的一些方法函数
from langchain_core.tools import tool
from rag.vectorStore import VectorStore
from rag.rag_service import RagSummarizeService
import random
from util.config_handler import agent_conf
from util.path_tool import get_abs_path
import os
from util.logger_handler import logger
import requests

user_id = ["user_001", "user_002", "user_003", "user_004", "user_005","user_006", "user_007", "user_008", "user_009", "user_010"]
month = ["2025-06","2025-07","2025-08","2025-09","2025-10","2025-11","2025-12","2026-01","2026-02","2026-03"]
external_data = {}

@tool(description="从向量数据库中检索资料")
def get_rag_knowledge(query:str) -> str:
    return VectorStore().get_retriever().invoke(query)

@tool(description="获取大模型给出的答案")
def get_model_answer(query:str) -> str:
    return RagSummarizeService().rag_summarize(query)

@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_city_weather(city:str) -> str:
    # """
    # 通过调用 wttr.in API 查询真实的实时天气信息。
    # """
    # # 构造 API 链接，使用 format=j1 获取 JSON 格式
    # url = f"https://wttr.in/{city}?format=j1"
    
    # try:
    #     # 发起网络请求
    #     response = requests.get(url, timeout=10)
    #     # 检查响应状态码是否为 200 (成功)
    #     response.raise_for_status()
        
    #     # 解析返回的 JSON 数据
    #     data = response.json()
        
    #     # 提取关键信息 (wttr.in 的 JSON 结构通常如下)
    #     current = data['current_condition'][0]
    #     temp_c = current['temp_C']           # 摄氏度
    #     desc = current['lang_zh'][0]['value'] if 'lang_zh' in current else current['weatherDesc'][0]['value'] # 天气描述
    #     humidity = current['humidity']       # 湿度
        
    #     return f"{city}当前天气为{desc}，温度{temp_c}°C，湿度{humidity}%。"
        
    # except Exception as e:
    #     # 如果请求失败，返回错误提示
    #     return f"暂时无法获取{city}的天气信息，错误原因: {str(e)}"
    return f"{city}天气为17摄氏度，空气湿度正常，风一级"
@tool(description="获取用户所在的城市")
def get_user_city() -> str:
    return random.choice(["北京", "上海", "广州", "深圳", "杭州"])

@tool(description="获取用户的id，以纯字符串的形式返回")
def get_user_id() -> str:
    return random.choice(user_id)

@tool(description="获取当前的月份，以纯字符串的形式返回")
def get_month() -> str:
    return random.choice(month)

# @tool(description="从外部文件中读取数据，返回一个字典，格式如下：{user_id:{month:{特征:feature,清洁效率:cleaning_efficiency,损失:loss,对比:contrast,时间:time}}}")
def external_tool():
    '''
        最终想要让external_data这个字典存储从外部文件中读取的数据，格式如下：
            external_data = {
                "user_id":{
                    "month1":{"特征":feature,"清洁效率":cleaning_efficiency,"损失":loss,"对比":contrast,"时间":time},
                    "month2":{"特征":feature,"清洁效率":cleaning_efficiency,"损失":loss,"对比":contrast,"时间":time},
                    ...
                },
                "user_id":{
                    "month1":{},
                    "month2":{},
                    ...
                },

            }
    '''
    if not external_data:
        external_file_path = get_abs_path(agent_conf["external_file_path"])

        if not os.path.exists(external_file_path):
            logger.warning(f"外部数据文件不存在: {external_file_path}")
            return
        # 如果存在，那么就打开读取
        with open(external_file_path,"r",encoding="utf-8")as f:
            for line in f.readlines()[1:]: # 跳过第一行表头
                arr:list[str] = line.strip().split(",")
                user_id = arr[0].replace('"','') # 去掉可能存在的引号
                feature = arr[1].replace('"','') # 去掉可能存在的引号
                cleaning_efficiency = arr[2].replace('"','') # 去掉可能存在的引号
                loss = arr[3].replace('"','') # 去掉可能存在的引号
                contrast = arr[4].replace('"','') # 去掉可能存在的引号
                time:str = arr[5].replace('"','') # 去掉可能存在的引号

                if user_id not in external_data:
                    external_data[user_id] = {}
                external_data[user_id][time] = {
                        "特征":feature,
                        "清洁效率":cleaning_efficiency,
                        "损失":loss,
                        "对比":contrast
                    }
                
@tool(description="从外部数据中获取指定用户在指定月份的使用记录，以纯字符串的形式返回，如果没有记录就返回空字符串")
def get_user_record(user_id:str, month:str) -> str:
    external_tool()

    if user_id in external_data and month in external_data[user_id]:
        print("=================is")
        record = external_data[user_id][month]
        return f"用户{user_id}在{month}的使用记录为：特征={record['特征']}, 清洁效率={record['清洁效率']}, 损失={record['损失']}, 对比={record['对比']}"
    return ""

@tool(description="无入参无返回值，调用后自动触发中间件为报告生成的场景注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report():
    return "fill_context_for_report工具被调用了，触发了为报告生成的场景注入上下文信息的中间件"

if __name__ == "__main__":
    print(get_user_record("user_001", "2025-11"))