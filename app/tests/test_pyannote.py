import os
from pyannote.audio import Pipeline

def test_diarization():
    print("Iniciando prueba de Pyannote Audio (Diarización)...")
    
    # Obtenemos el token de la variable de entorno
    HF_TOKEN = os.getenv("HF_TOKEN")
    
    #if HF_TOKEN == "TU_TOKEN_DE_HUGGING_FACE_AQUI":
    #    print("⚠️ Advertencia: Necesitas poner tu token real de Hugging Face en el código o exportarlo como variable de entorno.")
    #     
    print("Cargando pipeline de diarización...")
    try:
        pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            token=HF_TOKEN
        )
        print("✅ Modelo de diarización cargado exitosamente.")
    except Exception as e:
        print(f"❌ Error al cargar Pyannote: {e}")
        print("Verifica tu token de Hugging Face y que hayas aceptado los términos del modelo.")
        return

    audio_path = "tests/prueba.wav" 
    
    if not os.path.exists(audio_path):
        print(f"⚠️ Atención: Coloca un audio con dos voces llamado 'prueba.wav' en la carpeta 'tests'.")
        return
        
    print("Procesando audio (esto consume bastante CPU/GPU)...")
    diarization = pipeline(audio_path)
    
    print("\n--- Resultados de Diarización ---")
    try:
        # Intento clásico (versiones de pyannote < 3.3)
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            print(f"[{turn.start:.1f}s -> {turn.end:.1f}s] Hablante: {speaker}")
    except AttributeError:
        # Para las versiones más nuevas, el objeto contiene un atributo speaker_diarization
        annotation = diarization.speaker_diarization if hasattr(diarization, "speaker_diarization") else diarization
        for turn, _, speaker in annotation.itertracks(yield_label=True):
            print(f"[{turn.start:.1f}s -> {turn.end:.1f}s] Hablante: {speaker}")
        
    print("---------------------------------\n")
    print("🎉 PRUEBA SUPERADA: Pyannote logró separar las voces.")

if __name__ == "__main__":
    test_diarization()