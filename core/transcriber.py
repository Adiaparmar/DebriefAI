# pyrefly: ignore [missing-import]
import whisper
import os
import torch
import tempfile
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
# pyrefly: ignore [missing-import]
from pydub import AudioSegment

load_dotenv()

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")

HINDI_MODEL_ID = "Oriserve/Whisper-Hindi2Hinglish-Swift"
HINDI_LANGUAGES = {"hindi", "hi"}
HINDI_MAX_SECONDS = 30  

_device = "cpu"
_torch_dtype = torch.float32

_whisper_model = None
_hindi_pipeline = None


def _load_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        print(f"[Transcriber] Loading standard Whisper model: '{WHISPER_MODEL}' ...")
        _whisper_model = whisper.load_model(WHISPER_MODEL)
        print("[Transcriber] Standard Whisper model loaded.")
    return _whisper_model


def _load_hindi_pipeline():
    global _hindi_pipeline
    if _hindi_pipeline is None:
        print(f"[Transcriber] Loading Hindi fine-tuned model: '{HINDI_MODEL_ID}' ...")
        model = AutoModelForSpeechSeq2Seq.from_pretrained(
            HINDI_MODEL_ID,
            torch_dtype=_torch_dtype,
            low_cpu_mem_usage=True,
            use_safetensors=True,
        )
        model.to(_device)
        processor = AutoProcessor.from_pretrained(HINDI_MODEL_ID)
        _hindi_pipeline = pipeline(
            "automatic-speech-recognition",
            model=model,
            tokenizer=processor.tokenizer,
            feature_extractor=processor.feature_extractor,
            torch_dtype=_torch_dtype,
            device=_device,
            generate_kwargs={
                "task": "transcribe",
                "language": "en", 
            },
        )
        print("[Transcriber] Hindi fine-tuned model loaded.")
    return _hindi_pipeline


def _transcribe_hindi_file(audio_path: str) -> str:
    pipe = _load_hindi_pipeline()
    audio = AudioSegment.from_file(audio_path)
    duration_s = len(audio) / 1000.0

    if duration_s <= HINDI_MAX_SECONDS:
        return pipe(audio_path)["text"]

    sub_ms = HINDI_MAX_SECONDS * 1000
    texts = []
    with tempfile.TemporaryDirectory() as tmp_dir:
        for idx, start in enumerate(range(0, len(audio), sub_ms)):
            sub_audio = audio[start : start + sub_ms]
            sub_path = os.path.join(tmp_dir, f"sub_{idx}.wav")
            sub_audio.export(sub_path, format="wav")
            result = pipe(sub_path)
            texts.append(result["text"])
            elapsed = min(start / 1000 + HINDI_MAX_SECONDS, duration_s)
            print(f"  [Hindi] sub-chunk {idx + 1} done ({elapsed:.0f}s / {duration_s:.0f}s)")

    return " ".join(texts)

def transcribe_chunk(chunk_path: str, language: str = "english", translate: bool = False) -> str:
    if language.lower() in HINDI_LANGUAGES:
        return _transcribe_hindi_file(chunk_path)
    else:
        model = _load_whisper_model()
        task = "translate" if translate else "transcribe"
        result = model.transcribe(chunk_path, task=task, language=language, verbose=False)
        return result["text"]


def transcribe_all(chunks: list, language: str = "english", translate: bool = False) -> str:
    full_transcript = ""
    for i, chunk in enumerate(chunks):
        print(f"[Transcriber] Processing chunk {i + 1}/{len(chunks)} ...")
        text = transcribe_chunk(chunk, language=language, translate=translate)
        full_transcript += text + " "

    print("[Transcriber] Transcription complete.")
    return full_transcript.strip()