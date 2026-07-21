import streamlit as st
import os
import sys

# Deshabilitamos completamente cualquier interacción con la consola para evitar OSError 22
os.environ["TQDM_DISABLE"] = "1"
sys.stdout = open(os.devnull, 'w')
sys.stderr = open(os.devnull, 'w')

from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.memory import ConversationBufferMemory
from langchain_classic.chains import ConversationalRetrievalChain

# Tu API Key sigue aquí
api_key = "AQ.Ab8RN6LJvx7YIhMQaMrNco3IbDOv9OyPcKV6_aHjEDYn0ibnuw"
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)

# Configuración de la base de datos vectorial
DB_PATH = os.path.join(os.getcwd(), "db")

@st.cache_resource
def load_vectorstore():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'}
    )
    return Chroma(persist_directory=DB_PATH, embedding_function=embeddings)

vectorstore = load_vectorstore()

# 3. Memoria
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

# 4. Cadena de conversación
qa_chain = ConversationalRetrievalChain.from_llm(
    llm=llm,
    retriever=vectorstore.as_retriever(),
    memory=memory
)

# 5. Interfaz Streamlit
st.title("Asistente de Discipulado")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Pregunta sobre las clases..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = qa_chain.invoke({"question": prompt})
        answer = response["answer"]
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
