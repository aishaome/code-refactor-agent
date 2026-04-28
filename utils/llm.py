"""
统一 LLM 初始化 - 支持 OpenAI 兼容接口（小米 MiMo）
"""

import os
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def get_llm(model: str = "auto", temperature: float = 0.1):
    openai_key = os.getenv("OPENAI_API_KEY")
    openai_base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")

    if openai_key and openai_base_url != "https://api.openai.com/v1":
        print(f"🔗 使用 OpenAI 兼容接口: {openai_base_url}")
        return ChatOpenAI(
            model="gpt-4o" if model == "auto" else model,
            temperature=temperature,
            api_key=openai_key,
            base_url=openai_base_url,
            max_tokens=8192
        )

    if anthropic_key:
        print("🔗 使用 Anthropic Claude")
        return ChatAnthropic(
            model="claude-3-5-sonnet-20241022" if model == "auto" else model,
            temperature=temperature,
            api_key=anthropic_key,
            max_tokens=8192
        )

    raise ValueError("请在 .env 中设置 OPENAI_API_KEY 或 ANTHROPIC_API_KEY")