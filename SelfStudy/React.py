# 利用React框架实现大模型，思考，行动，观察
from langchain_community.chat_models import ChatTongyi
import requests
from typing import Dict,Any
import re


First_Template_Prompts = """
你是一位AI编程专家，并且可以自主调用工具,用户将会告诉你问题并且提供给你上下文历史信息。
可调用工具如下：
{tools}

请你严格按照下方格式回答问题：

Thought:你的思考过程，用于分析问题、拆解任务和规划下一步任务
Action:你决定采取的行动，必须是以下格式之一：
-`{{tool_name}}[{{tool_input}}]`:调用一个可用工具
-`Finish[最终答案]`：当你认为已经获得最终答案时，不需要继续思考改进时
-当你收集到足够多的信息，考虑足够多的维度时，能够回答用户的最终问题时，你必须在Action：字段后使用Finish[最终答案]来输出最终答案

现在，请开始解决以下问题：
Question:{question}
History:{history}
"""


class ToolExcutor():
    def __init__(self):
        self.tools: Dict[str,Dict[str,Any]] = {}

    def registerTool(self,name:str,description:str,func:callable):
        """
        向工具箱中注册一个工具
        """
        if name in self.tools:
            # 如果工具已经存在
            print(f"【！！！警告！！！】工具 {name} 已经存在")
        self.tools[name] = {"description":description,"func":func}
        print(f" {name} 工具已经注册")

    def getTool(self,name:str) ->callable:
        """
        从工具箱中通过名字返回工具函数，返回值是函数
        """
        return self.tools.get(name,{}).get("func")
    
    def getAvailableTools(self) ->str:
        '''
        获取所有可用的工具的名字和介绍
        '''
        return "\n".join([
            f"- {name}: {info['description']}"
            for name,info in self.tools.items()
        ])

   

class ReactAgent():
    def __init__(self,llm_client,tool_excutor:ToolExcutor,max_step:int = 5):
        self.llm_client = llm_client
        self.tool_excutor = tool_excutor
        self.max_step = max_step
        self.history = []

    def get_Thought_Action(self,response_text:str):
        thought_match = re.search(r"Thought:\s*(.*?)\s*Action:", response_text, re.DOTALL)
        action_match = re.search(r"Action:\s*(.*)", response_text)
        if thought_match and action_match:
            thought = thought_match.group(1).strip()
            action = action_match.group(1).strip()
            return thought,action
        else:
            # 手动抛出异常，并提供清晰的错误信息
            raise ValueError(f"无法从模型响应中解析 Thought 或 Action。原始文本: {response_text}")
        
    def get_tool_name_param(self,action_text:str):
        tool_name = re.match(r"(\w+)\[(.*?)\]",action_text).group(1)
        tool_args = re.match(r"(\w+)\[(.*?)\]",action_text).group(2)
        if tool_name and tool_args:
            return tool_name,tool_args
        else:
            raise ValueError(f"无法从模型action中解析 tool_name 或 tool_args。原始文本: {action_text}")

    def run(self,question:str):
        """
        运行React智能体来回答一个问题
        """
        self.history = [] # 重置历史记忆
        current_step = 0

        while current_step < self.max_step:
            current_step += 1
            print(f"--------------运行至第 {current_step} 步----------------")

            # 1、格式化提示词
            tools_desc = self.tool_excutor.getAvailableTools()
            history_str = "\n".join(self.history)
            prompt = First_Template_Prompts.format(
                tools=tools_desc,
                question=question,
                history=history_str
            )

            # 2、调用大模型进行思考
            message = [{"role":"user","content":prompt}]
            response_text = self.llm_client.invoke(input=message)
            if not response_text:
                print("错误：LLM未能有效反应")
                break
            # response_text.content是符合格式的输出，是str类型，现在需要把Thought和Action取出来，存到记忆里
            try:
                # 1. 尝试解析。如果解析失败，内部的 raise 会立刻把控制权交给 except 块
                thought, action = self.get_Thought_Action(response_text.content)
                
                # 2. 如果运行到这里，说明没有异常，可以安全使用变量
                print(f"思考: {thought}")
                print(f"行动: {action}")

                # 3. 判断如果有了Finish，那就停止，因为到了最终答案了
                if action.startswith("Finish"):
                    final_answer = re.match(r"Finish\[(.*)\]",action).group(1)
                    print(f"最终答案: {final_answer}")
                    return final_answer

                # 4.如果还没得到最终答案，那就把这些thought和action加到记忆中
                try:
                    tool_name,tool_args = self.get_tool_name_param(action)
                    print(f"调用工具: {tool_name}，参数: {tool_args}")
                    tool_function = self.tool_excutor.getTool(tool_name)
                    # 重新调用工具，记录发生了什么
                    observation = tool_function(tool_args)

                    # 将action和observation加入到历史记忆中
                    self.history.append(f"Action: {action}")
                    self.history.append(f"Observation: {observation}")
                except ValueError as e:
                    print(f"解析出错了，原因是{e}")
                    break
            except ValueError as e:
                # 3. 只有抛出 ValueError 时才会进入这里
                print(f"解析出错了，原因是：{e}")
                break
                # 你可以在这里写补救逻辑，比如让模型重试
        print("循环已结束")


            

 
 # 供给给模型调用的工具
def get_weather(city:str) -> str:
        
    # 构造 API 链接，使用 format=j1 获取 JSON 格式
    url = f"https://wttr.in/{city}?format=j1"
    try:
        # 发起网络请求
        response = requests.get(url, timeout=10)
        # 检查响应状态码是否为 200 (成功)
        response.raise_for_status()
            
        # 解析返回的 JSON 数据
        data = response.json()
            
        # 提取关键信息 (wttr.in 的 JSON 结构通常如下)
        current = data['current_condition'][0]
        temp_c = current['temp_C']           # 摄氏度
        desc = current['lang_zh'][0]['value'] if 'lang_zh' in current else current['weatherDesc'][0]['value'] # 天气描述
        humidity = current['humidity']       # 湿度
            
        return f"{city}当前天气为{desc}，温度{temp_c}°C，湿度{humidity}%。"
            
    except Exception as e:
        # 如果请求失败，返回错误提示
        return f"暂时无法获取{city}的天气信息，错误原因: {str(e)}"




if __name__ == '__main__':
    tool_excutor = ToolExcutor()
    tool_excutor.registerTool("get_weather","查询指定地区的天气状况，返回指定地区的天气、温度、湿度，返回值类型为str",get_weather)
    react_agent = ReactAgent(ChatTongyi(model="qwen3-max"),tool_excutor,5)
    react_agent.run("我将要在明天去北京玩，请问我需要准备什么吗？")
