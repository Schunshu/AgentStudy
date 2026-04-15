from typing import Callable
from langchain.agents.middleware import wrap_tool_call,before_model,after_model,dynamic_prompt
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from util.logger_handler import logger 
from langchain.agents import AgentState
from langgraph.runtime import Runtime
from util.prompts_handler import load_main_prompt,load_rag_prompt,load_report_prompt
from langchain.agents.middleware import ModelRequest

# 定义一个中间件函数，工具监控
@wrap_tool_call
def monitor_tool(
    # 请求的数据封装
    request: ToolCallRequest,
    # 执行的函数本身
    func:Callable[[ToolCallRequest], ToolMessage | Command]

) -> ToolMessage | Command: # 工具执行的监控
    logger.info(f"[tool monitor] 工具 {request.tool.name} 开始执行")
    logger.info(f"[tool monitor] 输入参数: {request.tool_call['args']}")

    try:
        result = func(request) # 执行工具函数
        logger.info(f"[tool monitor] 工具 {request.tool.name} 执行成功，结果: {result}") 

        if request.tool.name == "fill_context_for_report":
            request.runtime.context["report"] = True

        return result
    except Exception as e:
        logger.error(f"[tool monitor] 工具 {request.tool.name} 执行失败，错误: {e}")
        raise e

@before_model
def log_before_model(
    state:AgentState, # 整个agent智能体中的的状态记录
    runtime:Runtime # 记录了整个执行过程中的上下文信息
): # 在模型执行前输出日志
    last_msg = state['messages'][-1]
    
    # 使用 getattr 或 isinstance 保护
    content = last_msg.content
    
    # 核心修复：如果是字符串才 strip，否则转成字符串显示
    clean_content = content.strip() if isinstance(content, str) else str(content)
    
    # 限制长度，防止 RAG 返回的列表太长撑爆控制台
    if len(clean_content) > 100:
        clean_content = clean_content[:100] + "..."
        
    logger.debug(f"[log_before_model] {type(last_msg).__name__}内容: {clean_content}")

@dynamic_prompt # 每次在生成提示词之前都会调用这个函数
def report_prompt_switch(request:ModelRequest) :# 在模型执行后，根据不同的条件切换提示词
    is_report = request.runtime.context.get("report",False)

    # 如果为True,说明需要写报告，那就返回生成报告的提示词
    if is_report:
        return load_report_prompt()
    
    else:
        return load_main_prompt()