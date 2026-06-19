import os
import warnings
from datetime import datetime
import numpy as np
import gradio as gr
from transformers import pipeline, AutoModelForSpeechSeq2Seq, AutoProcessor
from transformers.utils import logging as hf_logging

# Quiet down noisy library logs / warnings (cosmetic only — does not affect results)
hf_logging.set_verbosity_error()
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", message=".*clean_up_tokenization_spaces.*")

# ── Model config ────────────────────────────────────────────────────────────
MODEL_NAME = "openai/whisper-large-v3-turbo"
LANGUAGE   = None   # e.g. "uk" for Ukrainian, "ru" for Russian, None = auto-detect

# Load once at startup (not on every request)
print(f"Loading model: {MODEL_NAME} ...")
model     = AutoModelForSpeechSeq2Seq.from_pretrained(MODEL_NAME, local_files_only=True)
processor = AutoProcessor.from_pretrained(MODEL_NAME, local_files_only=True)

if LANGUAGE:
    model.generation_config.language = LANGUAGE
    model.generation_config.task = "transcribe"
    model.generation_config.forced_decoder_ids = None  # avoid deprecated combo warning

transcriber = pipeline(
    "automatic-speech-recognition",
    model=model,
    tokenizer=processor.tokenizer,
    feature_extractor=processor.feature_extractor,
)
print("Model ready.")


# ── Helpers ──────────────────────────────────────────────────────────────────
def format_timestamp(seconds: float) -> str:
    """Convert float seconds → SRT timestamp string."""
    ms  = int((seconds - int(seconds)) * 1000)
    h   = int(seconds // 3600)
    m   = int((seconds % 3600) // 60)
    s   = int(seconds % 60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def build_srt(chunks: list, total_duration: float) -> str:
    """Build SRT content string from Whisper output chunks."""
    lines = []
    idx   = 1
    for chunk in chunks:
        start, end = chunk["timestamp"]
        text       = chunk["text"].strip()

        if not text or end == 0.0:
            continue
        if end is None:
            end = total_duration

        lines.append(
            f"{idx}\n{format_timestamp(start)} --> {format_timestamp(end)}\n{text}\n"
        )
        idx += 1

    return "\n".join(lines)


# ── Core transcription ────────────────────────────────────────────────────────
def transcribe_audio(audio):
    """
    Entry point for Gradio.
    `audio` is a tuple (sample_rate, numpy_array) from gr.Audio(type='numpy').
    Returns: (file_list, plain_text)
    """
    if audio is None:
        return None, "⚠️ No audio provided."

    sample_rate, waveform = audio

    # Downmix stereo → mono
    if waveform.ndim > 1:
        waveform = waveform.mean(axis=1)

    # Normalise to float32 in [-1, 1]
    if waveform.dtype != np.float32:
        waveform = waveform.astype(np.float32) / np.iinfo(np.int16).max

    total_duration = len(waveform) / int(sample_rate)

    # Run Whisper
    output = transcriber(
        {"array": waveform, "sampling_rate": int(sample_rate)},
        return_timestamps=True,
        chunk_length_s=30,
        ignore_warning=True,
    )

    plain_text = output["text"].strip()
    srt_text   = build_srt(output.get("chunks", []), total_duration)

    # Save output files (in /app/output inside Docker; or cwd locally)
    out_dir = os.environ.get("OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    srt_path = os.path.join(out_dir, f"transcription_{timestamp}.srt")
    txt_path = os.path.join(out_dir, f"transcription_{timestamp}.txt")

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt_text)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(plain_text)

    return [srt_path, txt_path], plain_text


# ── Gradio UI ────────────────────────────────────────────────────────────────
with gr.Blocks(title="Whisper Transcriber") as app:
    gr.Markdown("# 🎙️ Whisper Transcriber\nRecord from microphone or upload an audio file.")

    with gr.Row():
        audio_input = gr.Audio(
            sources=["microphone", "upload"],
            type="numpy",
            label="Audio input",
        )

    with gr.Row():
        transcribe_btn = gr.Button("Transcribe", variant="primary")

    with gr.Row():
        text_output  = gr.Textbox(label="Transcribed text", lines=8)
        files_output = gr.Files(label="Download SRT / TXT")

    transcribe_btn.click(
        fn=transcribe_audio,
        inputs=audio_input,
        outputs=[files_output, text_output],
    )

if __name__ == "__main__":
    app.launch(server_name="0.0.0.0", server_port=7860)
