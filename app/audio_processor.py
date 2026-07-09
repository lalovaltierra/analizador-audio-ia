import os
import torch
from faster_whisper import WhisperModel
from pyannote.audio import Pipeline
from pysentimiento import create_analyzer

class AudioAnalysisPipeline:
    def __init__(self):
        print("Cargando Modelos de IA en memoria (puede tomar unos segundos)...")
        hf_token = os.getenv("HF_TOKEN")
        self.diarization_pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1", 
            token=hf_token
        )
        
        # FORZAMOS MODO CPU: Esto evita el error de "libcublas.so.12 no encontrado" 
        # dentro del contenedor Docker que carece de drivers nativos de NVIDIA.
        print("Configurando Whisper en modo CPU seguro...")
        self.stt_model = WhisperModel("small", device="cpu", compute_type="int8")
        
        # Cargamos los 3 analizadores de Pysentimiento
        self.sentiment_analyzer = create_analyzer(task="sentiment", lang="es")
        self.emotion_analyzer = create_analyzer(task="emotion", lang="es")
        self.irony_analyzer = create_analyzer(task="irony", lang="es")
        print("✅ Todos los modelos reales están listos.")

    def process_full_audio(self, audio_path):
        results = []
        diarization = self.diarization_pipeline(audio_path)
        annotation = diarization.speaker_diarization if hasattr(diarization, "speaker_diarization") else diarization
        segments, _ = self.stt_model.transcribe(audio_path, language="es")
        
        # Diccionario para traducir emociones de inglés a español
        emo_map = {
            "joy": "Alegría", "anger": "Enojo", "sadness": "Tristeza", 
            "fear": "Miedo", "surprise": "Sorpresa", "disgust": "Asco", "others": "Neutral"
        }
        
        for segment in segments:

            texto_limpio = segment.text.strip()

            # Si el texto está vacío (ruido o silencio), lo saltamos para que no rompa el PDF
            if not texto_limpio:
                continue

            segment_speaker = "Desconocido"
            max_overlap = 0.0
            
            for turn, _, speaker in annotation.itertracks(yield_label=True):
                overlap_start = max(segment.start, turn.start)
                overlap_end = min(segment.end, turn.end)
                overlap = max(0.0, overlap_end - overlap_start)
                if overlap > max_overlap:
                    max_overlap = overlap
                    segment_speaker = speaker 

            if "SPEAKER_" in segment_speaker:
                num = int(segment_speaker.split("_")[1]) + 1
                segment_speaker = f"Persona {num}"



            # 1. Sentimiento General
            sent_result = self.sentiment_analyzer.predict(texto_limpio)
            if sent_result.output == "POS":
                sentiment_label, score = "Positivo", sent_result.probas["POS"]
            elif sent_result.output == "NEG":
                sentiment_label, score = "Negativo", -sent_result.probas["NEG"]
            else:
                sentiment_label, score = "Neutral", 0.0

            # 2. Emoción Dominante
            emo_result = self.emotion_analyzer.predict(texto_limpio)
            emocion_es = emo_map.get(emo_result.output, "Neutral")

            # 3. Sarcasmo / Ironía
            iro_result = self.irony_analyzer.predict(texto_limpio)
            is_ironic = "Irónico" if iro_result.output == "irony" else "No Irónico"

            m, s = divmod(int(segment.start), 60)
            results.append({
                "timestamp": f"{m:02d}:{s:02d}",
                "speaker": segment_speaker,
                "text": texto_limpio,
                "sentiment": sentiment_label,
                "score": float(score),
                "emotion": emocion_es,
                "is_ironic": is_ironic
            })
            
        return results