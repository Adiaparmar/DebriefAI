from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from core.llm_factory import get_llm, with_retry



def split_transcript(transcript: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 3000,
        chunk_overlap = 200
    )

    return splitter.split_text(transcript)

def summarize(transcript: str) -> str:
    llm = get_llm()
    map_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Summarize this portion of a meeting transcript concisely."),
            ("human", "{text}")
        ]
    )

    map_chain = map_prompt | llm | StrOutputParser()

    chunks = split_transcript(transcript)

    @with_retry
    def _invoke_map(chunk):
        return map_chain.invoke({"text": chunk})

    chunk_summaries = [_invoke_map(chunk) for chunk in chunks]

    combined = "\n\n".join(chunk_summaries)

    combined_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are an expert meeting summarizer. Combine these partial summaries into one final professional meeting summary in bullet points."),
            ("human", "{text}")
        ]
    )

    combined_chain = (
        RunnablePassthrough() | RunnableLambda(lambda x:{"text": x}) | combined_prompt | llm | StrOutputParser()

    )

    @with_retry
    def _invoke_combined(text):
        return combined_chain.invoke(text)

    return _invoke_combined(combined)
    
    
def generate_title(transcript: str) -> str:
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Based on the meeting transcript, generate a concise, professional title for this meeting summary. Max 8 words. Only return the title, nothing else."),
            ("human", "{text}")
        ]
    )
    
    return (prompt | llm | StrOutputParser()).invoke({"text": transcript})
    