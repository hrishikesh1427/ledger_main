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
