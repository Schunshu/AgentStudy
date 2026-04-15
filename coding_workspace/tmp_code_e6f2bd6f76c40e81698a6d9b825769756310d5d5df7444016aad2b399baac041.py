import requests

# 发送 HTTP 请求获取百度首页内容
response = requests.get("https://www.baidu.com")
response.encoding = 'utf-8'  # 设置编码以正确解析中文

# 手动提取标题（不依赖 BeautifulSoup）
html_text = response.text
start = html_text.find("<title>") + len("<title>")
end = html_text.find("</title>")
title = html_text[start:end] if start != -1 and end != -1 else "未找到标题"

print(title)
