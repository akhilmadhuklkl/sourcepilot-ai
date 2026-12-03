import os

from sourcepilot_api.security import sanitize_evidence

REFUSAL = "I don't know based on the uploaded documents."


def generate_answer(question: str, evidence: list[dict]) -> dict:
    strong_evidence = [item for item in evidence if float(item.get("score", 0)) >= 0.25]
    if not strong_evidence:
        return {"answer": REFUSAL, "grounded": False, "citations": []}

    citations = [
        {"filename": item.get("filename", "Document"), "page_number": item.get("page_number")}
        for item in strong_evidence
    ]
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {
            "answer": f"The most relevant evidence says: {strong_evidence[0].get('text', '')}",
            "grounded": True,
            "citations": citations,
            "mode": "extractive-development-fallback",
        }

    from openai import OpenAI

    context = "\n\n".join(
        f"[{index + 1}] {item.get('filename')} page {item.get('page_number')}: {sanitize_evidence(str(item.get('text', '')))}"
        for index, item in enumerate(strong_evidence)
    )
    response = OpenAI(api_key=api_key).chat.completions.create(
        model=os.getenv("CHAT_MODEL", "gpt-4o-mini"),
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": "Answer only from the supplied evidence. If it is insufficient, say you don't know. Cite sources as [1], [2].",
            },
            {"role": "user", "content": f"Question: {question}\n\nEvidence:\n{context}"},
        ],
    )
    return {
        "answer": response.choices[0].message.content or REFUSAL,
        "grounded": True,
        "citations": citations,
        "mode": "llm",
    }
