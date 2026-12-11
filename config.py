import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from streamlit.errors import StreamlitSecretNotFoundError


def get_llm(temperature=0):
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            import streamlit as st

            api_key = st.secrets.get("GROQ_API_KEY")
        except (FileNotFoundError, StreamlitSecretNotFoundError):
            api_key = None

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not configured. Set it in .env, the environment, "
            "or Streamlit secrets."
        )

    return ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=api_key,
        temperature=temperature,
    )
