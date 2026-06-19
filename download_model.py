from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

MODEL_NAME = "openai/whisper-large-v3-turbo"

print(f"Downloading {MODEL_NAME} ...")
AutoProcessor.from_pretrained(MODEL_NAME)
AutoModelForSpeechSeq2Seq.from_pretrained(MODEL_NAME)
print("Done.")
