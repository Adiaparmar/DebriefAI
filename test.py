from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarise import summarize,generate_title
from core.extractor import extract_action_items, extract_decisions, extract_questions

source = "https://www.youtube.com/watch?v=_Q-e_nczWqM&t=223s"

chunks = process_input(source)
transcript = transcribe_all(chunks,language="english")



print("\n" + "#"*80)
print("\nTitle:")
print("#"*80) 
title = generate_title(transcript)
print(title)

print("\n" + "#"*80)
print("\nSummary:")
print("#"*80) 
summary = summarize(transcript)
print(summary)


print("\n" + "#"*80)
print("\nTranscript:")
print("#"*80)
print(transcript)

print("\n" + "#"*80)
print("\nAction Items:")
print("#"*80)
action_items = extract_action_items(transcript)
print(action_items)

print("\n" + "#"*80)
print("\nDecisions:")
print("#"*80)
decisions = extract_decisions(transcript)
print(decisions)

print("\n" + "#"*80)
print("\nQuestions:")
print("#"*80)
questions = extract_questions(transcript)
print(questions)


