
Analizador de Audio y Conversaciones con IA / AI Audio & Conversation Analyzer


Analizador de Audio y Conversaciones con IA es una aplicación web avanzada construida con Streamlit que automatiza la transcripción, la separación de hablantes (diarización) y el análisis psicolingüístico de archivos de audio o grabaciones de micrófono en vivo.

La plataforma utiliza modelos de Inteligencia Artificial de última generación (Faster-Whisper, Pyannote y Pysentimiento) para procesar el audio y generar guiones estructurados. No solo detecta qué se dice y quién lo dice, sino que también analiza la emoción predominante (alegría, enojo, tristeza, etc.), el sentimiento general (positivo/negativo) y la presencia de sarcasmo o ironía.

Características principales:

🎙️ Procesamiento de audio subido o grabado en vivo desde el navegador.

👥 Separación inteligente de múltiples interlocutores (Speaker Diarization).

🎭 Análisis avanzado de sentimientos, emociones básicas e ironía en español.

📊 Dashboard analítico interactivo con métricas y gráficas de la conversación.

🗄️ Gestión de sesiones respaldada por una base de datos PostgreSQL.

📥 Exportación de guiones en PDF y datos analíticos en CSV.

🚀 Instalación y Uso Rápido (Guía Paso a Paso)

Para probar este proyecto en tu computadora, solo necesitas tener instalados Git y Docker. Sigue estos sencillos pasos en tu terminal:

1. Descarga el código (Clonar el repositorio)
Usa Git para descargar una copia exacta de este proyecto a tu computadora:

git clone https://github.com/lalovaltierra/analizador-audio-ia.git


(Nota: Asegúrate de reemplazar la URL de arriba con la URL real de este repositorio).

2. Entra a la carpeta del proyecto

cd analizador-audio-ia


3. Configura tu Token de Hugging Face
Este proyecto utiliza un modelo avanzado de separación de voces (Pyannote). Para que funcione, necesitas un token gratuito:

Crea una cuenta en Hugging Face.

Acepta las condiciones en la página de pyannote/speaker-diarization-3.1.

Genera un "Access Token" en tu configuración.

Abre el archivo docker-compose.yml de este proyecto e inserta tu token en la variable HF_TOKEN=tu_huggingface_token_aqui.

4. Arranca la Inteligencia Artificial (con Docker)
Ejecuta el siguiente comando. La primera vez tomará algunos minutos porque descargará las bases de datos y configurará el entorno:

docker compose up -d --build


5. ¡Abre la aplicación!
Ve a tu navegador web favorito y entra a:
👉 http://localhost:8501

Description

AI Audio & Conversation Analyzer is an advanced web application built with Streamlit that automates transcription, speaker diarization, and psycholinguistic analysis of audio files or live microphone recordings.

The platform leverages state-of-the-art Artificial Intelligence models (Faster-Whisper, Pyannote, and Pysentimiento) to process audio and generate structured scripts. It detects not only what is said and who says it, but also analyzes the predominant emotion (joy, anger, sadness, etc.), the overall sentiment (positive/negative), and the presence of sarcasm or irony.

Key Features:

🎙️ Processing of uploaded audio files or live browser recordings.

👥 Smart separation of multiple speakers (Speaker Diarization).

🎭 Advanced analysis of sentiment, basic emotions, and irony in Spanish.

📊 Interactive analytical dashboard featuring conversation metrics and charts.

🗄️ Session management backed by a PostgreSQL database.

📥 Export capabilities for scripts (PDF) and analytical data (CSV).

🚀 Installation & Quick Start Guide

To run this project on your local machine, you only need to have Git and Docker installed. Follow these simple steps in your terminal:

1. Download the code (Clone the repository)
Use Git to download an exact copy of this project:

git clone https://github.com/lalovaltierra/analizador-audio-ia.git


(Note: Replace the URL above with the actual URL of this repository).

2. Enter the project folder

cd analizador-audio-ia


3. Set up your Hugging Face Token
This project uses an advanced speaker separation model (Pyannote). You need a free token to make it work:

Create an account on Hugging Face.

Accept the user conditions on the pyannote/speaker-diarization-3.1 page.

Generate an "Access Token" in your settings.

Open the docker-compose.yml file in this project and paste your token into the HF_TOKEN=your_huggingface_token_here variable.

4. Start the AI (using Docker)
Run the following command. The first time will take a few minutes as it downloads databases and sets up the environment:

docker compose up -d --build


5. Open the application!
Go to your favorite web browser and navigate to:
👉 http://localhost:8501
