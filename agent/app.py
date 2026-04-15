from agent.react_agent import ReactAgent
import streamlit as st
import time

# 设置页面配置
st.set_page_config(page_title="智慧机器人问答系统", layout="centered")
st.title("🤖 智慧机器人问答系统")
st.divider()

# 1. 初始化 Agent 和 消息历史
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

if "message" not in st.session_state:
    st.session_state["message"] = []
    # 初始欢迎语
    st.session_state["message"].append({"role": "assistant", "content": "您好，我是智慧机器人客服，有什么需要我帮助您的？"})

# 2. 渲染历史消息（确保页面刷新后内容不丢失）
for message in st.session_state["message"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. 处理用户输入
prompt = st.chat_input("请输入您的问题...")

if prompt:
    # 展示并保存用户输入
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})
    
    # 准备存储本次回答的容器
    response_messages = []

    # 4. 在助理气泡中开始处理
    with st.chat_message("assistant"):
        # 定义核心去重捕获器：专门解决 values 模式下的重复问题
        def capture(generator, cache_list):
            last_len = 0  # 记录上一次 chunk 的长度
            full_text = ""
            
            for chunk in generator:
                # 只有当 chunk 是字符串时才处理，防止 RAG 列表导致报错
                if not isinstance(chunk, str):
                    continue
                
                # 去重核心：只取出当前 chunk 相比上一次新增的部分
                new_parts = chunk[last_len:]
                
                if new_parts:
                    for char in new_parts:
                        time.sleep(0.01)  # 模拟打字机速度
                        yield char
                    
                    full_text = chunk # 更新当前已获知的完整文本
                    last_len = len(chunk) # 更新长度标记
            
            # 将最终的完整文本存入缓存列表，供 session_state 使用
            cache_list.append(full_text)

        # 5. 结合 Spinner 和 流式输出
        with st.spinner("智能客服思考中..."):
            # 获取后端生成器
            res_stream = st.session_state["agent"].excute_stream(prompt)
            
            # 使用 write_stream 调用我们自定义的 capture
            # write_stream 会自动处理 yield 出来的每一个字符
            answer = st.write_stream(capture(res_stream, response_messages))

    # 6. 将最终回答存入状态
    if response_messages:
        st.session_state["message"].append({"role": "assistant", "content": response_messages[-1]})
    
    # 强制刷新以确保界面同步
    st.rerun()