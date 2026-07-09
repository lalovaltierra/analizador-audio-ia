import sys
import os

# Agregamos la ruta principal al sistema para que Python encuentre database.py
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.getcwd())

from database import get_db_session, ConversationSession, TranscriptLine

def ver_datos():
    print("\n🔍 Conectando a la base de datos real (PostgreSQL)...")
    
    try:
        db = get_db_session()
    except Exception as e:
        print(f"❌ Error al conectar con la base de datos: {e}")
        return
    
    sesiones = db.query(ConversationSession).all()
    
    if not sesiones:
        print("⚠️ No hay sesiones guardadas en la base de datos real todavía.")
        print("Entra a http://localhost:8501 en tu navegador y crea una o procesa un audio primero.\n")
        db.close()
        return

    print(f"\n📊 Se encontraron {len(sesiones)} sesiones guardadas:")
    for sesion in sesiones:
        print(f"\n=======================================================")
        print(f"📁 Sesión ID: {sesion.id} | Título: {sesion.title} | Fecha: {sesion.created_at}")
        print(f"=======================================================")
        
        lineas = db.query(TranscriptLine).filter_by(session_id=sesion.id).all()
        
        if not lineas:
            print("   (Sesión vacía, sin guion generado)")
        
        for linea in lineas:
            # Mostramos el timestamp, hablante, sentimiento y texto de cada línea
            print(f"[{linea.timestamp}] 🗣️ {linea.speaker} (Sentimiento: {linea.sentiment} | Score: {linea.sentiment_score:.2f})")
            print(f"   💬 \"{linea.text}\"")
            print("-" * 50)
            
    print("\n✅ Consulta finalizada.\n")
    db.close()

if __name__ == "__main__":
    ver_datos()