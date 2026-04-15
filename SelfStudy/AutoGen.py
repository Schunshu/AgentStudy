import asyncio
import os
from autogen_agentchat.agents import AssistantAgent, CodeExecutorAgent
from autogen_agentchat.teams import RoundRobinGroupChat,SelectorGroupChat
from autogen_agentchat.conditions import TextMentionTermination
from autogen_ext.code_executors.local import LocalCommandLineCodeExecutor
from autogen_ext.models.openai import OpenAIChatCompletionClient
from langchain_community.chat_models import ChatTongyi

async def run_dev_challenge():
    # --- 1. 环境准备 ---
    model_client = OpenAIChatCompletionClient(model="qwen3-max",
                                              api_key="sk-148b4d3d28f747fd96690c4b54c3f1a2",
                                              base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                                              model_info={
                                                  "function_calling":True,
                                                  "max_tokens":4096,
                                                  "context_length":32768,
                                                  "vision":False,
                                                  "json_output":True,
                                                  "family":"qwen",
                                                  "structured_output":True
                                              }) # 使用你的通义千问配置
    
    # 创建代码执行引擎，指定一个临时文件夹运行代码
    work_dir = "coding_workspace"
    os.makedirs(work_dir, exist_ok=True)
    code_executor = LocalCommandLineCodeExecutor(work_dir=work_dir)

    # --- 2. 角色设定 ---
    # 程序员：负责写代码，逻辑必须包含在 ```python ... ``` 块中
    coder = AssistantAgent(
        "Coder", 
        model_client, 
        system_message="""你是一个程序员。
    1. 必须使用 ```python ... ``` 格式。
    2. 只有看到结果正确才回复“任务完成”。
    3. 重要：在 Windows 环境下，请确保你的 print 语句只输出 ASCII 字符，或者在代码开头加入 
       import sys, io
       sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
       以防止编码错误。"""
    )
    # 执行者：它不是 LLM，它是一个“机器人”，专门负责提取代码块并在本地运行
    executor_agent = CodeExecutorAgent(
        "Executor", 
        code_executor
    )

    # --- 3. 设定“下班”条件 ---
    # 当大家讨论出 "DONE" 这个词时，停止对话
    termination = TextMentionTermination("DONE")

    # --- 4. 组建团队 ---
    # 流程：Coder 写 -> Executor 跑 -> Coder 根据结果反馈 -> ...
    team = SelectorGroupChat(
        [coder, executor_agent], 
        model_client=model_client,
        termination_condition=termination,
        max_turns=20
    )

    # --- 5. 发布极具挑战的任务 ---
    # 任务：写一个爬虫获取百度首页标题（故意不给它安装必要库，看它会不会自我安装）
    task = "请编写一个 Python 脚本获取百度首页标题。运行成功后，请回复指令：任务完成"
    
    async for message in team.run_stream(task=task):
        print(f"--- 原始消息 ---: {message}")
        # 检查 message 是否有 source 属性 (如果是 TaskResult 则没有)
        if hasattr(message, "source"):
            print(f"\n[{message.source}] > {message.content}")
        else:
            # 这是最后返回的 TaskResult 对象
            print("\n--- 任务结束 ---")
            # TaskResult 的内容通常在 messages 列表里，或者直接看其汇总输出
            # print(message)

if __name__ == "__main__":
    asyncio.run(run_dev_challenge())