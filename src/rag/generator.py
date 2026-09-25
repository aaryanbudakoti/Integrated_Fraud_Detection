import os
from dotenv import load_dotenv

load_dotenv()

def generate_answer(query, sources):
    if not sources:
        return (
            "No sufficiently relevant local regulatory evidence was retrieved. "
            "Add source documents to data/knowledge_base and build the RAG index."
        )

    context = "\n\n".join(
        f"[{i+1}] {s['title']}\n{s['text']}"
        for i, s in enumerate(sources)
    )

    api_key = os.getenv("LLM_API_KEY", "").strip()
    if not api_key:
        return (
            "Local retrieval completed. No LLM API key is configured, so the "
            "prototype is returning the retrieved evidence rather than generating "
            "an unsupported answer.\n\n"
            + context
        )

    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider != "openai":
        return "LLM provider is not implemented in this local prototype. Retrieved evidence:\n\n" + context

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        model = os.getenv("LLM_MODEL") or "gpt-4.1-mini"
        prompt = f"""You are an investigation support assistant.
Use only the supplied retrieved evidence for regulatory claims.
Do not invent requirements.
If evidence is insufficient, say so.
Cite sources as [1], [2], etc.

QUESTION:
{query}

RETRIEVED EVIDENCE:
{context}
"""
        response = client.responses.create(model=model, input=prompt)
        return response.output_text
    except Exception as exc:
        return f"LLM generation failed safely: {exc}\n\nRetrieved evidence:\n{context}"
