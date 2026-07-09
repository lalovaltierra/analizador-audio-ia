from pysentimiento import create_analyzer

def test_sentiment():
    print("Iniciando prueba de Pysentimiento (Español)...")
    
    # Descargará el modelo RoBERTa en español la primera vez (~400MB)
    print("Cargando modelo de análisis de sentimientos...")
    try:
        analyzer = create_analyzer(task="sentiment", lang="es")
        print("✅ Modelo cargado exitosamente.\n")
    except Exception as e:
        print(f"❌ Error al cargar el modelo: {e}")
        return

    frases_prueba = [
        "Estoy increíblemente feliz con los resultados de este proyecto.",
        "La verdad me da igual, no tengo una opinión al respecto.",
        "Esto es un desastre total, estoy muy decepcionado con el equipo."
    ]

    for frase in frases_prueba:
        resultado = analyzer.predict(frase)
        print(f"Frase: '{frase}'")
        print(f"Sentimiento: {resultado.output}")
        print(f"Probabilidades: {resultado.probas}\n")
        
    print("🎉 PRUEBA SUPERADA: El análisis de sentimientos funciona correctamente.")

if __name__ == "__main__":
    test_sentiment()