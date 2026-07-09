import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Añadimos el directorio raíz del contenedor al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    # IMPORTANTE: Cambiamos 'from app.database' a 'from database' 
    # porque dentro de Docker ya estamos en la raíz de la app
    from database import Base, ConversationSession, TranscriptLine
except ImportError as e:
    print(f"❌ Error de importación: {e}")
    print("Asegúrate de que 'database.py' esté en la carpeta 'app' y las pruebas en 'app/tests'")
    sys.exit(1)

def test_db_connection():
    print("\nIniciando prueba de Base de Datos...")
    
    # Usamos SQLite en memoria solo para la prueba rápida
    engine = create_engine("sqlite:///:memory:", echo=False)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # 1. Crear tablas
    Base.metadata.create_all(bind=engine)
    print("✅ Tablas creadas exitosamente.")
    
    # 2. Insertar datos
    db = SessionLocal()
    nueva_sesion = ConversationSession(title="Sesión de Prueba Unitaria")
    db.add(nueva_sesion)
    db.commit()
    db.refresh(nueva_sesion)
    
    nueva_linea = TranscriptLine(
        session_id=nueva_sesion.id,
        timestamp="00:05",
        speaker="Persona 1",
        text="Hola, esto es una prueba estructurada.",
        sentiment="Neutral",
        sentiment_score=0.0
    )
    db.add(nueva_linea)
    db.commit()
    print("✅ Datos insertados exitosamente.")
    
    # 3. Leer datos
    sesion_recuperada = db.query(ConversationSession).first()
    lineas = db.query(TranscriptLine).filter_by(session_id=sesion_recuperada.id).all()
    
    if lineas and lineas[0].text == "Hola, esto es una prueba estructurada.":
        print("🎉 PRUEBA SUPERADA: La base de datos lee y escribe correctamente.\n")
    else:
        print("❌ Error al recuperar los datos.\n")
        
    db.close()

if __name__ == "__main__":
    test_db_connection()