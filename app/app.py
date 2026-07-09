import streamlit as st

# 1. ESTO DEBE IR HASTA ARRIBA: Configuración de la página
st.set_page_config(page_title="AI Audio Script & Analytics", layout="wide", initial_sidebar_state="expanded")

import pandas as pd
import plotly.express as px
import os
import time
import unicodedata
import re
from database import init_db, get_db_session, ConversationSession, TranscriptLine
from audio_processor import AudioAnalysisPipeline
from fpdf import FPDF

# 2. Inicialización segura de la base de datos
init_db()

# 🚀 3. LA SOLUCIÓN AL CONGELAMIENTO: Caché de modelos
# Esto evita que Streamlit recargue los gigabytes de IA en cada clic
@st.cache_resource(show_spinner="Cargando 5 Modelos de IA pesados en memoria (solo la primera vez, tomará unos minutos)...")
def cargar_pipeline():
    return AudioAnalysisPipeline()

pipeline = cargar_pipeline()
db = get_db_session()

# Inyección de estilos CSS
st.markdown("""
    <style>
        .speaker-card { padding: 12px 16px; border-radius: 6px; margin-bottom: 10px; background-color: #f8f9fa; }
        .sentiment-badge { float: right; font-size: 0.85em; padding: 2px 8px; border-radius: 12px; font-weight: bold; margin-left: 5px;}
        .badge-positivo { background-color: #d4edda; color: #155724; }
        .badge-neutral { background-color: #e2e3e5; color: #383d41; }
        .badge-negativo { background-color: #f8d7da; color: #721c24; }
        .badge-ironia { background-color: #fff3cd; color: #856404; border: 1px solid #ffeeba;}
    </style>
""", unsafe_allow_html=True)

# Emojis para las emociones
EMOJI_MAP = {
    "Alegría": "😃", "Enojo": "😡", "Tristeza": "😢", 
    "Miedo": "😨", "Sorpresa": "😲", "Asco": "🤢", "Neutral": "😐"
}

def quitar_acentos(texto):
    try: return unicodedata.normalize('NFKD', str(texto)).encode('ASCII', 'ignore').decode('utf-8')
    except: return str(texto)

def generar_pdf(lineas_dialogo, titulo_sesion):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", size=12)
    pdf.set_font("helvetica", style="B", size=16)
    pdf.cell(0, 10, text=f"Reporte de Conversacion: {quitar_acentos(titulo_sesion)}", new_x="LMARGIN", new_y="NEXT", align='C')
    pdf.ln(5)
    pdf.set_font("helvetica", size=10)
    
    for l in lineas_dialogo:
        emocion = l.emotion if l.emotion else "Neutral"
        ironia = " [SARCASMO]" if l.is_ironic == "Irónico" else ""
        cabecera = f"[{l.timestamp}] {quitar_acentos(l.speaker)} | {quitar_acentos(l.sentiment)} | {quitar_acentos(emocion)}{ironia}"
        
        # --- LIMPIEZA EXTREMA Y BLINDAJE ---
        # 1. Quitamos saltos de línea raros, tabulaciones y los volvemos espacios simples
        texto_final = quitar_acentos(l.text)
        texto_final = re.sub(r'\s+', ' ', texto_final).strip()
        
        # 2. Cortamos palabras anormalmente largas (>70 caracteres sin espacios) que vuelven loco al PDF
        texto_final = re.sub(r'([^\s]{70})', r'\1 ', texto_final)
        cabecera = re.sub(r'([^\s]{70})', r'\1 ', cabecera)
        
        if not texto_final:
            texto_final = "[Audio ininteligible o silencio]"
            
        try:
            # Intentamos dibujar la cabecera y el texto en el PDF
            pdf.set_x(pdf.l_margin) # Reseteo de cursor preventivo
            pdf.set_font("helvetica", style="B", size=10)
            pdf.multi_cell(0, 6, text=cabecera)
            
            pdf.set_x(pdf.l_margin) # Reseteo de cursor preventivo
            pdf.set_font("helvetica", size=11)
            pdf.multi_cell(0, 6, text=texto_final)
        except Exception:
            # 3. Si FPDF colapsa, SU CURSOR SE QUEDA ATASCADO EN EL BORDE. 
            # Lo forzamos a regresar al margen izquierdo y saltar de línea.
            pdf.set_x(pdf.l_margin)
            pdf.set_y(pdf.get_y() + 6) 
            pdf.set_font("helvetica", size=11)
            pdf.multi_cell(0, 6, text="[Contenido omitido: Formato inusual detectado por la IA]")
        # -----------------------------------
        
        pdf.ln(3)
        
    return bytes(pdf.output())

# --- BARRA LATERAL ---
st.sidebar.title("🎙️ Control de Sesiones")
sessions = db.query(ConversationSession).order_by(ConversationSession.created_at.desc()).all()
session_options = {f"{s.title} ({s.created_at.strftime('%H:%M:%S')})": s.id for s in sessions}

if st.sidebar.button("➕ Crear Nueva Sesión"):
    new_sess = ConversationSession(title=f"Conversación {len(sessions) + 1}")
    db.add(new_sess)
    db.commit()
    st.rerun()

current_session_id = None
current_session_title = ""

if session_options:
    selected_session_label = st.sidebar.selectbox("Seleccionar Sesión Activa", list(session_options.keys()))
    current_session_id = session_options[selected_session_label]
    current_session_title = selected_session_label.split(" (")[0]
else:
    st.sidebar.info("👆 No hay sesiones. Crea una para comenzar.")

if not current_session_id:
    st.info("👋 ¡Bienvenido al Analizador de Audio con IA! Crea una nueva sesión en el menú para comenzar.")
    st.stop()

# --- DATOS DE LA SESIÓN ---
all_lines = db.query(TranscriptLine).filter(TranscriptLine.session_id == current_session_id).order_by(TranscriptLine.id.asc()).all()
unique_speakers = sorted(list(set([l.speaker for l in all_lines])))
palette = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22"]
speaker_colors = {spk: palette[i % len(palette)] for i, spk in enumerate(unique_speakers)}

# --- EDITOR DE NOMBRES ---
st.sidebar.markdown("---")
st.sidebar.markdown("### 🏷️ Renombrar Personas")
if unique_speakers:
    for spk in unique_speakers:
        col1, col2 = st.sidebar.columns([3, 1])
        with col1:
            nuevo_nombre = st.text_input("Renombrar", value=spk, key=f"rn_in_{spk}_{current_session_id}", label_visibility="collapsed")
        with col2:
            if st.button("💾", key=f"rn_btn_{spk}_{current_session_id}", help="Guardar Nombre"):
                if nuevo_nombre and nuevo_nombre != spk:
                    # Actualiza el nombre en toda la base de datos para esta sesión
                    db.query(TranscriptLine).filter_by(session_id=current_session_id, speaker=spk).update({"speaker": nuevo_nombre})
                    db.commit()
                    st.rerun()
else:
    st.sidebar.caption("Sube un audio primero.")

st.sidebar.markdown("---")
if st.sidebar.button("🗑️ Eliminar Sesión Actual", type="primary"):
    audios_to_del = set([l.audio_path for l in all_lines if l.audio_path])
    for aud in audios_to_del:
        if os.path.exists(aud):
            try: os.remove(aud)
            except: pass
    db.query(TranscriptLine).filter_by(session_id=current_session_id).delete()
    db.query(ConversationSession).filter_by(id=current_session_id).delete()
    db.commit()
    st.rerun()

# --- CONTENIDO PRINCIPAL ---
tab1, tab2 = st.tabs(["🔴 Captura y Guion en Vivo", "📊 Dashboard Analítico Completo"])

with tab1:
    st.subheader("Captura Automatizada y Generación de Guion")
    input_method = st.radio("Selecciona fuente:", ["📂 Subir Archivo", "🎙️ Grabar en Vivo"], horizontal=True)
    audio_path_to_process = None
    
    if input_method == "📂 Subir Archivo":
        uploaded_file = st.file_uploader("Cargar audio (.mp3, .wav)", type=["mp3", "wav"], key=f"up_{current_session_id}")
        if uploaded_file and st.button("Procesar Archivo Subido"):
            os.makedirs("/workspace/stored_audios", exist_ok=True)
            audio_path_to_process = os.path.join("/workspace/stored_audios", uploaded_file.name)
            with open(audio_path_to_process, "wb") as f: f.write(uploaded_file.getbuffer())
    elif input_method == "🎙️ Grabar en Vivo":
        if hasattr(st, 'audio_input'):
            audio_value = st.audio_input("Presiona el símbolo de micrófono para iniciar y detener la grabación:", key=f"mic_{current_session_id}")
            if audio_value and st.button("Analizar Grabación"):
                os.makedirs("/workspace/stored_audios", exist_ok=True)
                audio_path_to_process = os.path.join("/workspace/stored_audios", f"mic_{int(time.time())}.wav")
                with open(audio_path_to_process, "wb") as f: f.write(audio_value.getbuffer())
    
    if audio_path_to_process:
        with st.spinner("🧠 Separando voces y analizando emociones (puede tardar unos minutos)..."):
            try:
                resultados = pipeline.process_full_audio(audio_path_to_process)
                for res in resultados:
                    line = TranscriptLine(
                        session_id=current_session_id, timestamp=res["timestamp"],
                        speaker=res["speaker"], text=res["text"],
                        sentiment=res["sentiment"], sentiment_score=res["score"],
                        emotion=res["emotion"], is_ironic=res["is_ironic"],
                        audio_path=audio_path_to_process
                    )
                    db.add(line)
                db.commit()
                st.rerun()
            except Exception as e:
                st.error(f"Ocurrió un error al procesar el audio: {e}")

    # --- SECCIÓN DE GESTIÓN DE ARCHIVOS ---
    st.markdown("---")
    st.markdown("### 🗂️ Gestión de Archivos y Descargas de esta Sesión")
    if all_lines:
        unique_audios = list(set([l.audio_path for l in all_lines if l.audio_path]))
        
        st.download_button(
            "📄 Descargar Guion (PDF)", 
            generar_pdf(all_lines, current_session_title), 
            f"guion_{current_session_id}.pdf", 
            "application/pdf"
        )

        if unique_audios:
            st.markdown("#### 🎧 Audios procesados:")
            for idx, audio_p in enumerate(unique_audios):
                if audio_p:  # Asegurarnos de que no sea None
                    c1, c2, c3 = st.columns([2, 1, 1])
                    with c1: st.write(f"**Archivo:** `{os.path.basename(audio_p)}`")
                    with c2:
                        if os.path.exists(audio_p):
                            with open(audio_p, "rb") as audio_file:
                                st.download_button(
                                    label="⬇️ Descargar Audio", data=audio_file,
                                    file_name=os.path.basename(audio_p), mime="audio/wav", key=f"dl_{idx}_{current_session_id}"
                                )
                        else:
                            st.warning("Físico no encontrado")
                    with c3:
                        if st.button("🗑️ Borrar Audio y Textos", key=f"del_{idx}_{current_session_id}"):
                            if os.path.exists(audio_p):
                                try: os.remove(audio_p)
                                except: pass
                            db.query(TranscriptLine).filter_by(session_id=current_session_id, audio_path=audio_p).delete()
                            db.commit()
                            st.rerun()

    st.markdown("---")
    col_script, col_realtime_chart = st.columns([1.2, 0.8])
    
    with col_script:
        st.markdown("#### 📝 Guion con Emociones")
        for l in all_lines:
            color = speaker_colors.get(l.speaker, "#333")
            emocion_str = l.emotion if l.emotion else "Neutral"
            emoji = EMOJI_MAP.get(emocion_str, "😐")
            
            ironia_html = '<span class="sentiment-badge badge-ironia">🎭 Sarcasmo</span>' if l.is_ironic == "Irónico" else ''
            
            # --- SOLUCIÓN A ETIQUETAS ROTAS EN MARKDOWN ---
            st.markdown(f"""
                <div class="speaker-card" style="border-left: 5px solid {color};">
                    <span class="sentiment-badge badge-{l.sentiment.lower()}">{l.sentiment}</span> {ironia_html}
                    <strong>🗣️ {l.speaker}</strong> {emoji} <small style='color:#666;'>[{l.timestamp}]</small>
                    <p style='margin: 4px 0 0 0; color:#333;'>{l.text}</p>
                </div>
            """, unsafe_allow_html=True)

    with col_realtime_chart:
        st.markdown("#### 📈 Flujo de Positividad")
        if all_lines:
            df_live = pd.DataFrame([{"Tiempo": l.timestamp, "Hablante": l.speaker, "Score": l.sentiment_score} for l in all_lines])
            fig_live = px.line(df_live, x="Tiempo", y="Score", color="Hablante", markers=True, color_discrete_map=speaker_colors, range_y=[-1.1, 1.1])
            st.plotly_chart(fig_live, use_container_width=True)

with tab2:
    st.subheader("Análisis de Sentimientos y Emociones")
    if all_lines:
        df_global = pd.DataFrame([{"Hablante": l.speaker, "Sentimiento": l.sentiment, "Valor": l.sentiment_score, "Emocion": l.emotion} for l in all_lines])
        
        c1, c2, c3 = st.columns(3)
        with c1: st.metric("Total Intervenciones", len(df_global))
        with c2: st.metric("Índice de Positividad", f"{df_global['Valor'].mean():.2f}")
        with c3: st.metric("Hablante Activo", df_global["Hablante"].value_counts().index[0])
            
        st.markdown("---")
        
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown("##### 🎭 Mapa de Emociones Detectadas")
            fig_pie = px.pie(df_global, names="Emocion", hole=0.3, color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col_g2:
            st.markdown("##### ⚖️ Balance Neto por Persona")
            df_avg = df_global.groupby("Hablante")["Valor"].mean().reset_index()
            fig_bar = px.bar(df_avg, x="Hablante", y="Valor", color="Hablante", color_discrete_map=speaker_colors, range_y=[-1, 1])
            st.plotly_chart(fig_bar, use_container_width=True)
            
        st.markdown("---")
        st.markdown("##### 📥 Exportación Analítica")
        st.download_button(
            label="Descargar Reporte Analítico en CSV",
            data=df_global.to_csv(index=False).encode('utf-8'),
            file_name=f"analisis_sesion_{current_session_id}.csv",
            mime="text/csv"
        )
    else:
        st.warning("Sin datos para analizar.")