# 管理提示词
# from config import prompts
from util.logger_handler import logger
from util.path_tool import get_abs_path
from util.config_handler import prompts_conf

def load_main_prompt():
    try:
        main_prompt_path = get_abs_path(prompts_conf["main_prompt_path"])
    except KeyError as e:
        logger.error(f"主提示词路径配置缺失: {e}")
        raise e
    
    try:
        return open(main_prompt_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f"加载主提示词时发生错误: {e}")
        raise e

def load_rag_prompt():
    try:
        rag_prompt_path = get_abs_path(prompts_conf["rag_summarize_prompt_path"])
    except KeyError as e:
        logger.error(f"RAG提示词路径配置缺失: {e}")
        raise e
    
    try:
        return open(rag_prompt_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f"加载RAG提示词时发生错误: {e}")
        raise e
    

def load_report_prompt():
    try:
        report_prompt_path = get_abs_path(prompts_conf["report_prompt_path"])
    except KeyError as e:
        logger.error(f"报告提示词路径配置缺失: {e}")
        raise e
    
    try:
        return open(report_prompt_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f"加载报告提示词时发生错误: {e}")
        raise e
    
if __name__ == "__main__":
    main_prompt = load_main_prompt()
    rag_prompt = load_rag_prompt()
    report_prompt = load_report_prompt()
    print("主提示词内容:", main_prompt[:100], "...")
    print("RAG提示词内容:", rag_prompt[:100], "...")
    print("报告提示词内容:", report_prompt[:100], "...")