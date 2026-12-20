
from langchain_openai import ChatOpenAI
import os

# Retrieve the top-k relevant chunks from the vector store
def retrieve(query: str, k: int = 2, vectorstore=None) -> list[str]:
    results = vectorstore.similarity_search(query, k=k)
    return [
        f"Content:\n{r.page_content}\n\nMetadata:\n{r.metadata}"
        for r in results
    ]

# Generation function - same hotel-policy prompt used during evaluation
def generate(query, retrieved_chunks, model) -> str:

    prompt = f"""
You are an internal assistant for AuroraStay Hotels front-desk and reservations staff.
Answer the staff member's question about hotel policies using ONLY the retrieved policy information below.

Staff Question:
{query}

Retrieved Policy Information:
{retrieved_chunks}

Rules:
1. Use only information explicitly stated in the retrieved policy information. Do not use outside knowledge or assumptions.
2. Start with a direct answer to the question in the first sentence (for yes/no questions, begin with "Yes", "No" or "Not necessarily").
3. Include the exact figures, times, fees, caps, property codes and deadlines that apply (for example "$50 per night, capped at $150 per stay").
4. Include every condition, exception, limit or approval requirement that changes the answer (e.g. "subject to availability", "manager approval", "confirm in the live property profile").
5. If the question mentions a specific property, use the values for that property only. If it mentions several properties, answer for each one.
6. Do not include policy details that are unrelated to the question.
7. Do not invent fees, refunds, amenities, properties, or guarantees. Do not promise outcomes the policy says staff must not promise.
8. If the retrieved information does not cover the property or detail asked about, say clearly:
   "The available policy documents do not contain enough information to answer this question." and state what staff should confirm with the property team. If retrieved information conflicts, mention the conflict.
9. Keep the answer concise: 2-5 sentences or a short bullet list, in plain language a staff member can relay to the guest.

Answer:
"""

    return model.invoke(prompt)

# Full RAG pipeline
def rag(query: str, k: int = 4, model_name: str = "gpt-4o-mini", temperature: float = 0.0,
        top_p: float = 1.0, max_tokens: int = 512, vectorstore=None):
    model = ChatOpenAI(
        model=model_name, temperature=temperature, top_p=top_p, max_tokens=max_tokens,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_api_base=os.getenv("OPENAI_API_BASE"),
    )
    retrieved_chunks = retrieve(query=query, k=k, vectorstore=vectorstore)
    answer = generate(query=query, retrieved_chunks=retrieved_chunks, model=model)
    return answer.content, retrieved_chunks
