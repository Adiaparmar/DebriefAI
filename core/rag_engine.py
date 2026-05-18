import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from core.llm_factory import get_llm
from core.vector_store import get_retriever, build_vector_store, load_vector_store


def format_docs(docs):
    return "\n\n".join([doc.page_content for doc in docs])


def build_rag_chain(transcripts:str):
    vector_store = build_vector_store(transcripts)
    retriever = get_retriever(vector_store, k = 4)
    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", """ You are an expert meeting assistant. Answer the user's questions based ONLY on the meeting transcript context provided below.
            
            If the answer is not found in the context, say: "I could not find the information in the transcript."
            
            Always be concise and precise. If quoting someone, mention it clearly.

            Context from the transcript:
            {context}

            """),
            ("human", "{question}")
        ]
    )

    rag_chain = (
        {"context" : retriever | RunnableLambda(format_docs),
         "question": RunnablePassthrough()} | prompt | llm | StrOutputParser()
    )
    return rag_chain

def load_rag_chain():
    vector_store = load_vector_store()
    retriever = get_retriever(vector_store, k = 4)
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", """ You are an expert meeting assistant. Answer the user's questions based ONLY on the meeting transcript context provided below.
            
            If the answer is not found in the context, say: "I could not find the information in the transcript."
            
            Always be concise and precise. If quoting someone, mention it clearly.

            Context from the transcript:
            {context}

            """),
            ("human", "{question}")
        ]
    )

    rag_chain = (
        {"context" : retriever | RunnableLambda(format_docs),
         "question": RunnablePassthrough()} | prompt | llm | StrOutputParser()
    )
    return rag_chain

def ask_question(rag_chain, question:str) -> str:
    print(f"Q: {question}\n")
    answer = rag_chain.invoke(question)
    print(f"Answer: {answer}\n")
    print("-"*80)