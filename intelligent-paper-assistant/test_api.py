# test_api.py
from dotenv import load_dotenv
load_dotenv()  # 加载 .env 文件中的环境变量

import os
import openai

print("=== 阿里云DeepSeek API连通性测试 ===")

# 1. 确认环境变量
api_key = os.getenv('DEEPSEEK_API_KEY')
print(f"1. 读取到的DEEPSEEK_API_KEY长度: {len(api_key) if api_key else 0}")
print(f"   密钥前缀: {api_key[:10] if api_key else '无'}...")

# 2. 配置客户端（严格按照你的后端代码）
openai.api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
openai.api_key = api_key

print(f"2. API端点设置为: {openai.api_base}")

# 3. 发起一个最简单的请求
try:
    print("3. 正在发送测试请求到API...")
    response = openai.ChatCompletion.create(
        model="deepseek-v3.2",  # 阿里云百炼上的DeepSeek模型名
        messages=[
            {"role": "system", "content": "你是一个测试助手。"},
            {"role": "user", "content": "请用中文回答：天空为什么是蓝色的？"}
        ],
        max_tokens=50,
        timeout=10  # 设置超时
    )
    # 4. 如果成功，打印结果
    answer = response.choices[0].message.content
    print(f"✅ 测试成功！AI回复: {answer}")
    print(f"   本次请求消耗Token: {response.usage.get('total_tokens')}")

except openai.error.AuthenticationError:
    print("❌ 认证失败。请检查API密钥是否正确、是否已过期或额度不足。")
except openai.error.RateLimitError:
    print("❌ 请求超限。可能是免费额度已用完或QPS超限。")
except openai.error.APIConnectionError as e:
    print(f"❌ 网络连接错误: {e}")
    print("   请检查网络，特别是代理设置。")
except openai.error.InvalidRequestError as e:
    print(f"❌ 无效请求（参数错误）: {e}")
    print("   常见原因：模型名‘deepseek-chat’不被支持或请求格式不对。")
except Exception as e:
    print(f"❌ 其他未知错误: {type(e).__name__}: {e}")

print("="*50)