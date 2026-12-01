import os
os.environ["HF_HUB_OFFLINE"] = "1"

import streamlit as st
from search import retrieve, build_prompt, ask_llm

st.title("FactoryMind")
st.caption("Ask questions about the Dobot CR Series manual")

question = st.text_input("Your question")

if st.button("Ask") and question:
    with st.spinner("Searching and thinking..."):
        found = retrieve(question)
        answer = ask_llm(build_prompt(question, found))
    st.subheader("Answer")
    st.write(answer)
    st.subheader("Sources")
    for c in found:
        st.write("Page", c["printed_page"], "|", c["section_path"])