from app.config import settings


def get_llm():
    """Lazy-load HuggingFace LLM to avoid importing torch at startup."""
    from langchain_huggingface import HuggingFaceEndpoint

    return HuggingFaceEndpoint(
        repo_id=settings.huggingface_model_id,
        huggingfacehub_api_token=settings.huggingface_api_key,
        max_new_tokens=1024,
        temperature=0.3,
        top_p=0.9,
    )


def get_chat_llm():
    """Get a ChatModel wrapper that supports tool binding."""
    from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

    endpoint = HuggingFaceEndpoint(
        repo_id=settings.huggingface_model_id,
        huggingfacehub_api_token=settings.huggingface_api_key,
        max_new_tokens=1024,
        temperature=0.3,
        top_p=0.9,
    )
    return ChatHuggingFace(llm=endpoint)


def get_llm_with_tools(tools: list):
    """Get a ChatModel with tools bound for agentic RAG."""
    chat_llm = get_chat_llm()
    return chat_llm.bind_tools(tools)
