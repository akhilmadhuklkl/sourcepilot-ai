import logging
import os

from sourcepilot_api.security import sanitize_evidence

REFUSAL = "I don't know based on the uploaded documents."
logger = logging.getLogger("sourcepilot.answering")


def generate_answer(question: str, evidence: list[dict]) -> dict:
    # Qdrant cosine scores can be low for short OCR/PDF text even when the
    # retrieved chunk is clearly relevant. Keep a modest floor, then let the
    # grounded prompt decide whether the evidence answers the question.
    strong_evidence = [item for item in evidence if float(item.get("score", 0)) >= 0.11]
    if not strong_evidence:
        return {"answer": REFUSAL, "grounded": False, "citations": []}

    citations = [
        {"filename": item.get("filename", "Document"), "page_number": item.get("page_number")}
        for item in strong_evidence
    ]
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {
            "answer": f"The most relevant evidence says: {strong_evidence[0].get('text', '')}",
            "grounded": True,
            "citations": citations,
            "mode": "extractive-development-fallback",
            "usage": {},
        }

    from google import genai

    context = "\n\n".join(
        f"[{index + 1}] {item.get('filename')} page {item.get('page_number')}: {sanitize_evidence(str(item.get('text', '')))}"
        for index, item in enumerate(strong_evidence)
    )
    prompt = f"""Answer only from the supplied evidence. If it is insufficient, say you don't know. Cite sources as [1], [2].

Question: {question}

Evidence:
{context}"""
    try:
        with genai.Client(api_key=api_key) as client:
            response = client.models.generate_content(
                model=os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite"), contents=prompt
            )
        answer = response.text or REFUSAL
        mode = "llm"
        usage_metadata = getattr(response, "usage_metadata", None)
        usage = {
            key: getattr(usage_metadata, key)
            for key in ("prompt_token_count", "candidates_token_count", "total_token_count")
            if usage_metadata is not None and getattr(usage_metadata, key, None) is not None
        }
    except Exception as error:  # noqa: BLE001 - provider SDK errors vary by transport and status.
        logger.warning("gemini_answer_failed error_type=%s code=%s message=%s", type(error).__name__, getattr(error, "code", None), str(error)[:200])
        # Keep the document workflow usable when Gemini is temporarily
        # unavailable; never invent an answer outside retrieved evidence.
        answer = f"The most relevant evidence says: {strong_evidence[0].get('text', '')}"
        mode = "extractive-api-fallback"
        usage = {}
    return {
        "answer": answer,
        "grounded": True,
        "citations": citations,
        "mode": mode,
        "usage": usage,
    }
