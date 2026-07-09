import os
from faster_whisper import WhisperModel

def test_transcription():
    print("Iniciando prueba de Faster-Whisper...")
    
    # Configurar modelo (descargará el modelo "small" la primera vez)
    # Cambia device="cuda" si tienes GPU NVIDIA configurada localmente
    model_size = "small"
    print(f"Cargando modelo '{model_size}' (esto puede tardar la primera vez)...")
    try:
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        print("✅ Modelo cargado exitosamente.")
    except Exception as e:
        print(f"❌ Error al cargar el modelo: {e}")
        return

    # Ruta de audio de prueba
    audio_path = "tests/prueba.wav" 
    
    if not os.path.exists(audio_path):
        print(f"⚠️ Atención: No se encontró el archivo '{audio_path}'.")
        print("Para probar la transcripción real, coloca un pequeño archivo de audio (ej. 5 seg) llamado 'prueba.wav' en la carpeta 'tests'.")
        return
        
    print("Procesando audio...")
    segments, info = model.transcribe(audio_path, beam_size=5)
    
    print(f"Idioma detectado: {info.language} (Probabilidad: {info.language_probability})")
    
    print("\n--- Transcripción ---")
    for segment in segments:
        print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
    print("---------------------\n")
    print("🎉 PRUEBA SUPERADA: Faster-Whisper funciona correctamente.")

if __name__ == "__main__":
    test_transcription()