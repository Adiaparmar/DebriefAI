from dotenv import load_dotenv
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarise import summarize,generate_title
from core.extractor import extract_action_items, extract_decisions, extract_questions
from core.vector_store import build_vector_store
from core.rag_engine import build_rag_chain, ask_question


load_dotenv()

def run_pipeline(source : str, language : str = "english") -> dict:
    print("Starting AI Video Assistant")

    chunks = process_input(source)

    transcript = transcribe_all(chunks, language=language)
    print("Raw Transcription: \n")
    print(transcript)

    # title = generate_title(transcript)
    # print(f"\nTitle: {title}\n")

    # summary = summarize(transcript)
    # print(f"\nSummary: {summary}\n")

    # action_items = extract_action_items(transcript)
    # print(f"\nAction Items: {action_items}\n")

    # decisions = extract_decisions(transcript)
    # print(f"\nDecisions: {decisions}\n")

    # questions = extract_questions(transcript)
    # print(f"\nQuestions: {questions}\n")

    rag_chain = build_rag_chain(transcript)
    print(f"\nRAG Chain Built: {rag_chain}\n")

    return {
        # 'title' : title,
        'transcript' : transcript,
        # 'summary' : summary,
        # 'action_items' : action_items,
        # 'decisions' : decisions,
        # 'questions' : questions,
        'rag_chain' : rag_chain
    }

if __name__ == "__main__":
    source = input("Enter the video URL: ")
    language = input("Enter the language of the video: ")
    result = run_pipeline(source, language)

    print("\n" + "="*80)
    # print(f"Title : {result['title']}\n")
    # print(f"Summary : {result['summary']}\n")
    # print(f"Action Items : {result['action_items']}\n")
    # print(f"Decisions : {result['decisions']}\n")
    # print(f"Questions : {result['questions']}\n")
    print("="*80)

    print("\n" + "="*80)
    print("RAG Assistant - Ask Questions about the transcript")
    print("="*80)
    rag_chain = result['rag_chain']

    while True:
        query = input("\nQ: ")
        if query.lower() == "exit" or query.lower() == "quit":
            print("Exiting...")
            break
        answer = ask_question(result['rag_chain'], query)
        print(f"A: {answer}")
    