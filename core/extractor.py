from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from core.llm_factory import get_llm, with_retry


def build_chain(system_prompt : str):
    llm = get_llm(temperature=0.2)
    return (
        RunnablePassthrough() | RunnableLambda(lambda x: {"text" : x}) | ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", "{text}")
        ]
    ) | llm | StrOutputParser()
    )


def extract_action_items(transcript : str) -> str:
    chain = build_chain(
        "You are an exprt meeting analyst. From the meeting transcript, extract all action items. For each provide:\n"
        "- Task description\n"
        "- Owner (Who is responsible)\n"
        "- Deadline (If mentioned, else write 'Not specified')\n\n"
        "Format as a numbered list. If none found say 'No action items found.'"
    )

    @with_retry
    def _invoke(text):
        return chain.invoke(text)

    return _invoke(transcript)


def extract_decisions(transcript : str) -> str:
    chain = build_chain(
        "You are an exprt meeting analyst. From the meeting transcript, extract all decisions made. For each provide:\n"
        "- Decision description\n"
        "- Owner (Who is responsible)\n"
        "- Deadline (If mentioned, else write 'Not specified')\n\n"
        "Format as a numbered list. If none found say 'No decisions found.'"
    )

    @with_retry
    def _invoke(text):
        return chain.invoke(text)

    return _invoke(transcript)
    

def extract_questions(transcript : str) -> str:
    chain = build_chain(
        "You are an exprt meeting analyst. From the meeting transcript, extract all questions asked. For each provide:\n"
        "- Question description\n"
        "- Owner (Who asked)\n"
        "Format as a numbered list. If none found say 'No questions found.'"
    )

    @with_retry
    def _invoke(text):
        return chain.invoke(text)

    return _invoke(transcript)
