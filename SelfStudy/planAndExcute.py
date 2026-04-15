#plan and excute模式，先规划，再执行
from langchain_community.chat_models import ChatTongyi
import ast


question = "小明有100块钱，想要买苹果和西瓜，苹果10块钱一斤，西瓜15块钱一斤，他想要尽量实现苹果和西瓜最终的重量一致，请问该怎么买"

# 1、构建规划提示词，plan
plan_prompts = """
你是一个构建计划的plan大师，在用户像你提问的时候，你将剖析任务，将用户提出的复杂问题分解成一个由多个简单步骤组成的行动计划。
请确保计划中的每个步骤都是一个独立的、可执行的子任务，并且严格按照逻辑顺序排列。
你的输出必须是一个Python列表，其中列表中的每一个元素都是描述简单的子任务的字符串。问题在下方：
问题：{questions}
请严格按照一下格式输出你的计划，```python与```作为前后缀是必要的，便于用户拆分分解：
```python
["步骤1","步骤2","步骤3"]
```

"""
plan_prompt = plan_prompts.format(questions=question)
plan_message = [{"role":"user","content":plan_prompt}]
plan_model = ChatTongyi(
    model="qwen3-max"
    
)
print("------------开始构建计划----------------")

# 2、大模型拿到规划提示词，按照要求构建计划，并输出指定格式，方便后续大模型执行
plan_list = []
plan_res = plan_model.invoke(plan_message)
if plan_res:

    # plan_res.content是str类型，可以把```python```剔除掉，然后把剩下的str变成list即可
    print(plan_res.content)
    # 去掉了标志```python```
    plan_res_split = plan_res.content.split("```python")[1].split("```")[0]
    # 只需要转成list即可
    plan_res_split_toList = ast.literal_eval(plan_res_split)

# 3、构建执行提示词
excute_prompts = """
你是一位顶级AI执行专家，你的任务是严格按照给定的计划，一步步解决问题。
你将收到原始问题，完整的回答，以及到目前为止已经完成的步骤和结果。
请你专注于解决“当前步骤”，并进输出该步骤的最终答案，不要输出任何额外的解释或者对话

# 原始问题：
{questions}

# 完整计划：
{plan}

# 历史步骤以及结果：
{history}

# 当前步骤
{current_step}

请仅输出“当前步骤”的回答
"""
excute_model = ChatTongyi(
    model="qwen3-max"
)
history = ""
excute_res = ""
for i,step in enumerate(plan_res_split_toList):
    print(f"第{i + 1}次循环:")
    excute_prompt = excute_prompts.format(
        questions=question,
        plan=plan_res_split_toList,
        history=history if history else "无",
        current_step=step 
    )
    excute_message = [{"role":"user","content":excute_prompt}]
    excute_res = excute_model.invoke(excute_message).content

    # 更新记忆
    history += f"步骤 {i + 1}:{step} \n 结果{excute_res}\n\n"
    print(f"步骤{i+1}已完成，结果:{excute_res}")

# 循环结束后，最后一步的响应就是最终答案
final_answer = excute_res
print(f"最终答案是:{excute_res}")
    