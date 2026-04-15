from model.factory import chat_model
from agent.tools.agent_tool import get_rag_knowledge,get_model_answer,get_city_weather,get_user_city,get_user_id,get_month,external_tool,get_user_record,fill_context_for_report
from agent.tools.middleware import monitor_tool,log_before_model,report_prompt_switch
from langchain.agents import create_agent
from util.prompts_handler import load_main_prompt
from langchain_core.messages import AIMessage

class ReactAgent:
    def __init__(self):
        # 创建一个ReactAgent实例，初始化agent
        self.agent=create_agent(
            model=chat_model,
            system_prompt=load_main_prompt(),
            middleware=[monitor_tool,log_before_model,report_prompt_switch],
            tools=[get_rag_knowledge,get_model_answer,get_city_weather,get_user_city,get_user_id,get_month,external_tool,get_user_record,fill_context_for_report]
        )
        
    def excute_stream(self,query:str):
        input_dict = {
            "messages":[
                {
                    "role":"user","content":query
                }
            ]
        }
        for chunk in self.agent.stream(input=input_dict,stream_mode="values",context={"report":False}):
            latest_message = chunk["messages"][-1]
            if latest_message.content:
                yield latest_message.content.strip() + '\n'

if __name__ == '__main__':
    agent = ReactAgent()
    for chunk in agent.excute_stream("请你根据我的地区给我推荐机器人"):
        print(chunk,end="",flush=True)