
import os
import re
import streamlit as st
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:7860")

st.set_page_config(page_title="AuroraStay Policy Assistant", page_icon="🏨", layout="wide")

with st.sidebar:
    st.header("⚙️ Parameters")
    k = st.slider("k (chunks to retrieve)", 1, 10, 4,
                  help="Number of relevant chunks fetched from the vector store.")
    temperature = st.slider("Temperature", 0.0, 1.0, 0.0, 0.1,
                            help="Lower values make the output more focused and consistent.")
    max_tokens = st.slider("Max tokens", 64, 2048, 512, 64,
                           help="Maximum number of tokens in the generated answer.")
    st.caption("Internal POC - answers are generated only from AuroraStay policy documents. "
               "Verify before quoting fees to guests.")

st.title("🏨 AuroraStay Policy Assistant")
st.write("Ask a question about AuroraStay booking, room, refund, charges or guest-conduct policies.")

response_type = st.radio("Response mode", ["Answer + Relevant Chunks", "Answer only"], horizontal=True)

query = st.text_input("Your question",
                      placeholder="e.g., What is the pet fee at ASH-CHI Loop for a non-service dog?")

def chunk_label(chunk):
    doc = re.search(r"'document': '([^']+)'", chunk)
    sec = re.search(r"'section': '([^']+)'", chunk)
    return f"{doc.group(1) if doc else 'Source'} | {sec.group(1) if sec else ''}"

if st.button("Submit", type="primary"):
    if not query.strip():
        st.warning("Please enter a question.")
    else:
        endpoint = "/v1/answer" if response_type == "Answer only" else "/v1/answer_with_relevant_chunks"
        payload = {"query": query, "k": k, "temperature": temperature, "top_p": 1.0, "max_tokens": max_tokens}
        try:
            with st.spinner("Searching policies and drafting an answer…"):
                response = requests.post(f"{BACKEND_URL}{endpoint}", json=payload, timeout=300)
            if response.status_code == 200:
                result = response.json()
                st.subheader("Answer")
                st.write(result["answer"])
                if response_type != "Answer only":
                    st.subheader("Supporting policy sources")
                    for i, chunk in enumerate(result["relevant_chunks"], start=1):
                        with st.expander(f"Source {i}: {chunk_label(chunk)}"):
                            st.text(chunk.split("\n\nMetadata:")[0].replace("Content:\n", ""))
            else:
                st.error(f"Unable to get a response from the RAG API. Status code: {response.status_code}")
        except requests.exceptions.RequestException:
            st.error("Unable to connect to the RAG API. Please make sure the backend service is running.")
