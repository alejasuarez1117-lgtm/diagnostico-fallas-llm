import streamlit as st
import time
import os
from datetime import datetime
import opik
from opik import track

os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "YES"
os.environ["DEEPEVAL_PER_ATTEMPT_SECONDS_OVERRIDE"] = "300"

opik.configure(
    api_key="k24bITaAxlaBRdd5MPBf1NUC8",
    project_name="diagnostico-fallas-corte3"
)

# ════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE PÁGINA
# ════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Asistente de Diagnostico Industrial WL",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ════════════════════════════════════════════════════════════════
# CSS PERSONALIZADO — TEMA INDUSTRIAL
# ════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;500;600;700&family=Exo+2:wght@300;400;600&display=swap');

/* ── Variables ── */
:root {
    --bg-primary:    #0a0e14;
    --bg-secondary:  #111822;
    --bg-card:       #141d2b;
    --accent-orange: #ff6b2b;
    --accent-teal:   #00d4aa;
    --accent-yellow: #ffd166;
    --text-primary:  #e8edf5;
    --text-secondary:#8fa3bc;
    --border:        #1e2d42;
    --danger:        #ff4757;
    --success:       #2ed573;
}

/* ── Reset global ── */
.stApp {
    background-color: var(--bg-primary) !important;
    font-family: 'Exo 2', sans-serif;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: var(--bg-secondary) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * {
    color: var(--text-primary) !important;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stToggle label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.8rem;
    letter-spacing: 0.05em;
    color: var(--accent-teal) !important;
    text-transform: uppercase;
}

/* ── Header principal ── */
.main-header {
    background: linear-gradient(135deg, #0d1520 0%, #1a2640 50%, #0d1520 100%);
    border: 1px solid var(--border);
    border-left: 4px solid var(--accent-orange);
    padding: 1.5rem 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.main-header::before {
    content: '';
    position: absolute;
    top: 0; right: 0;
    width: 200px; height: 100%;
    background: repeating-linear-gradient(
        45deg,
        transparent,
        transparent 4px,
        rgba(255,107,43,0.04) 4px,
        rgba(255,107,43,0.04) 8px
    );
}
.main-header h1 {
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    font-size: 2.2rem;
    color: var(--text-primary);
    margin: 0;
    letter-spacing: 0.05em;
}
.main-header h1 span {
    color: var(--accent-orange);
}
.main-header p {
    font-family: 'Share Tech Mono', monospace;
    color: var(--text-secondary);
    font-size: 0.78rem;
    margin: 0.3rem 0 0 0;
    letter-spacing: 0.08em;
}
.badge {
    display: inline-block;
    background: rgba(255,107,43,0.15);
    border: 1px solid var(--accent-orange);
    color: var(--accent-orange);
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.7rem;
    padding: 0.15rem 0.6rem;
    border-radius: 2px;
    margin-right: 0.4rem;
    letter-spacing: 0.05em;
}

/* ── Cards ── */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1.25rem;
    margin-bottom: 1rem;
}
.card-title {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.75rem;
    color: var(--accent-teal);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.card-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

/* ── Agentes ── */
.agent-row {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.5rem 0.75rem;
    background: rgba(0,212,170,0.05);
    border: 1px solid rgba(0,212,170,0.2);
    border-radius: 3px;
    margin-bottom: 0.4rem;
    font-family: 'Exo 2', sans-serif;
    font-size: 0.82rem;
    color: var(--text-primary);
}
.agent-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--accent-teal);
    box-shadow: 0 0 6px var(--accent-teal);
    flex-shrink: 0;
}
.agent-model {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    color: var(--accent-teal);
    margin-left: auto;
}

/* ── Inputs de texto ── */
.stTextArea textarea {
    background-color: #0d1520 !important;
    border: 1px solid var(--border) !important;
    border-radius: 3px !important;
    color: var(--text-primary) !important;
    font-family: 'Exo 2', sans-serif !important;
    font-size: 0.92rem !important;
    padding: 0.75rem !important;
    transition: border-color 0.2s;
}
.stTextArea textarea:focus {
    border-color: var(--accent-orange) !important;
    box-shadow: 0 0 0 2px rgba(255,107,43,0.15) !important;
}
.stTextArea label {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.78rem !important;
    color: var(--accent-teal) !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ── Botón principal ── */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #ff6b2b, #e55a1f) !important;
    border: none !important;
    border-radius: 3px !important;
    color: white !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    height: 3rem !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 15px rgba(255,107,43,0.3) !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(255,107,43,0.45) !important;
}

/* ── Botón secundario ── */
.stButton > button:not([kind="primary"]) {
    background: transparent !important;
    border: 1px solid var(--border) !important;
    border-radius: 3px !important;
    color: var(--text-secondary) !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.78rem !important;
}
.stButton > button:not([kind="primary"]):hover {
    border-color: var(--accent-teal) !important;
    color: var(--accent-teal) !important;
}

/* ── Métricas ── */
[data-testid="metric-container"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 4px !important;
    padding: 0.75rem !important;
}
[data-testid="metric-container"] label {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.72rem !important;
    color: var(--text-secondary) !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 1.6rem !important;
    color: var(--accent-orange) !important;
    font-weight: 700 !important;
}

/* ── Resultado del diagnóstico ── */
.resultado-box {
    background: #080e18;
    border: 1px solid var(--border);
    border-top: 3px solid var(--accent-orange);
    border-radius: 3px;
    padding: 1.25rem 1.5rem;
    font-family: 'Exo 2', sans-serif;
    font-size: 0.9rem;
    color: var(--text-primary);
    line-height: 1.7;
    margin-top: 0.5rem;
    max-height: 500px;
    overflow-y: auto;
}
.resultado-box::-webkit-scrollbar { width: 4px; }
.resultado-box::-webkit-scrollbar-track { background: var(--bg-primary); }
.resultado-box::-webkit-scrollbar-thumb { background: var(--accent-orange); border-radius: 2px; }

/* ── Fuente chip ── */
.fuente-chip {
    display: inline-block;
    background: rgba(0,212,170,0.08);
    border: 1px solid rgba(0,212,170,0.25);
    color: var(--accent-teal);
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.68rem;
    padding: 0.2rem 0.5rem;
    border-radius: 2px;
    margin: 0.15rem;
}

/* ── Score bar ── */
.score-bar-container {
    margin: 0.4rem 0;
}
.score-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    color: var(--text-secondary);
    margin-bottom: 0.2rem;
    display: flex;
    justify-content: space-between;
}
.score-bar {
    height: 6px;
    background: var(--border);
    border-radius: 3px;
    overflow: hidden;
}
.score-fill {
    height: 100%;
    border-radius: 3px;
    transition: width 0.5s ease;
}

/* ── Expander historial ── */
.streamlit-expanderHeader {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 3px !important;
    font-family: 'Exo 2', sans-serif !important;
    color: var(--text-primary) !important;
    font-size: 0.88rem !important;
}
.streamlit-expanderContent {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border) !important;
    border-top: none !important;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
    background-color: #0d1520 !important;
    border: 1px solid var(--border) !important;
    color: var(--text-primary) !important;
    font-family: 'Exo 2', sans-serif !important;
    border-radius: 3px !important;
}

/* ── Divider ── */
hr {
    border-color: var(--border) !important;
    margin: 1rem 0 !important;
}

/* ── Info/Warning boxes ── */
.stAlert {
    background: rgba(0,212,170,0.05) !important;
    border: 1px solid rgba(0,212,170,0.2) !important;
    border-radius: 3px !important;
    color: var(--text-primary) !important;
    font-family: 'Exo 2', sans-serif !important;
}

/* ── Toggle ── */
.stToggle {
    color: var(--text-primary) !important;
}

/* ── Status pills ── */
.status-ok {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    background: rgba(46,213,115,0.1);
    border: 1px solid rgba(46,213,115,0.3);
    color: var(--success);
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    padding: 0.2rem 0.6rem;
    border-radius: 2px;
}
.status-error {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    background: rgba(255,71,87,0.1);
    border: 1px solid rgba(255,71,87,0.3);
    color: var(--danger);
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    padding: 0.2rem 0.6rem;
    border-radius: 2px;
}

/* ── Spinner ── */
.stSpinner > div {
    border-top-color: var(--accent-orange) !important;
}

/* ── Consultas rápidas ── */
.quick-btn button {
    background: rgba(255,107,43,0.07) !important;
    border: 1px solid rgba(255,107,43,0.25) !important;
    color: var(--text-primary) !important;
    font-family: 'Exo 2', sans-serif !important;
    font-size: 0.8rem !important;
    text-align: left !important;
    height: auto !important;
    padding: 0.5rem 0.75rem !important;
    line-height: 1.4 !important;
    white-space: normal !important;
}
.quick-btn button:hover {
    background: rgba(255,107,43,0.15) !important;
    border-color: var(--accent-orange) !important;
}

/* ── Download buttons ── */
.download-row {
    display: flex;
    gap: 0.5rem;
    margin-top: 0.75rem;
}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# VALIDACIÓN DE TEMA
# ════════════════════════════════════════════════════════════════

def es_consulta_industrial(pregunta: str) -> bool:
    """Valida si la pregunta es sobre diagnóstico industrial."""
    texto = pregunta.lower()

    # Temas claramente fuera de alcance
    fuera_de_alcance = [
        "torta", "receta", "cocina", "ingrediente", "pastel", "comida",
        "pelicula", "película", "cancion", "canción", "música", "musica",
        "deporte", "futbol", "fútbol", "baloncesto", "chiste", "broma",
        "clima", "tiempo", "temperatura exterior", "novela", "serie",
        "viaje", "turismo", "hotel", "restaurante", "amor", "relacion",
        "política", "politica", "historia", "geografía", "geografia",
        "matematica", "matemática", "idioma", "lenguaje"
    ]

    # Si contiene una palabra fuera de alcance → bloquear
    if any(p in texto for p in fuera_de_alcance):
        return False

    # Palabras clave industriales → permitir directamente
    palabras_clave = [
        "cnc", "robot", "banda", "transportadora", "motor", "variador",
        "servo", "husillo", "eje", "fanuc", "haas", "plc", "conveyor",
        "actuador", "sensor", "encoder", "inverter", "maquina", "máquina",
        "torno", "fresadora", "brazo", "colaborativo", "industrial",
        "falla", "fallo", "error", "alarma", "ruido", "vibra", "vibración",
        "pierde", "posición", "posicion", "detiene", "sobrecalenta",
        "corriente", "voltaje", "presión", "presion", "e-stop", "estop",
        "parada", "emergencia", "deriva", "desplaza", "desgaste",
        "diagnóstico", "diagnostico", "mantenimiento", "reparación",
        "reparacion", "inspección", "inspeccion", "calibración", "calibracion",
        "loto", "epp", "componente", "repuesto", "pieza",
        "revisar", "verificar", "comprobar", "reemplazar", "ajustar",
    ]

    if any(p in texto for p in palabras_clave):
        return True

    # Si ninguna coincide pero la pregunta es técnica (más de 5 palabras), dejar pasar
    return len(texto.split()) > 5


# ════════════════════════════════════════════════════════════════
# FUNCIONES DE EXPORTACIÓN
# ════════════════════════════════════════════════════════════════

def generar_txt(entrada: dict) -> bytes:
    """Genera un archivo .txt con el diagnóstico completo."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = "=" * 70

    contenido = f"""
{linea}
  ASISTENTE DE DIAGNOSTICO INDUSTRIAL WL
  Informe de Diagnóstico — {ts}
{linea}

CONSULTA:
{entrada['pregunta']}

{linea}
MODELO UTILIZADO: {entrada['resultado']['modelo']}
LATENCIA:         {entrada['resultado']['latencia_s']}s
FUENTES RAG:      {', '.join(entrada['resultado']['fuentes']) or 'N/A'}
{linea}

DIAGNÓSTICO GENERADO:

{entrada['resultado']['respuesta']}

"""

    scores = entrada.get("scores", {})
    if scores:
        contenido += f"\n{linea}\nEVALUACIÓN DEEPEVAL:\n{linea}\n"
        for metrica, score in scores.items():
            contenido += f"  {metrica}: {score}\n"

    contenido += f"\n{linea}\nGenerado por: Asistente de Diagnostico Industrial WL\n{linea}\n"
    return contenido.encode("utf-8")


# ════════════════════════════════════════════════════════════════
# FUNCIONES BACKEND
# ════════════════════════════════════════════════════════════════

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAISS_PATH = os.path.join(BASE_DIR, "..", "data", "faiss_db")

@st.cache_resource(show_spinner=False)
def cargar_retriever():
    from langchain_ollama import OllamaEmbeddings
    from langchain_community.vectorstores import FAISS
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    vectorstore = FAISS.load_local(
        FAISS_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )
    return vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 4})


@track(
    name="Diagnostico_Industrial_Completo",
    project_name="diagnostico-fallas-corte3",
    tags=["rag", "crewai", "streamlit"]
)
def ejecutar_diagnostico(pregunta: str, modelo: str) -> dict:
    from crewai import Agent, Task, Crew, LLM

    retriever = cargar_retriever()
    docs = retriever.invoke(pregunta)
    contexto = "\n\n---\n\n".join([d.page_content for d in docs])
    fuentes = list(set([os.path.basename(d.metadata.get("source", "?")) for d in docs]))

    llm_principal    = LLM(model=f"ollama/{modelo}", base_url="http://localhost:11434")
    llm_especialista = LLM(model="ollama/llama3.1:latest", base_url="http://localhost:11434")
    llm_verificador  = LLM(model="ollama/llama3.2:3b",     base_url="http://localhost:11434")

    analizador = Agent(
        role="Analizador de Fallas Industriales",
        goal="Identificar causas raíz de fallas en equipos industriales basándose en manuales técnicos.",
        backstory="Ingeniero de mantenimiento con 15 años de experiencia en robots, CNC y bandas transportadoras.",
        llm=llm_principal, verbose=False
    )
    especialista = Agent(
        role="Especialista Técnico en Reparación",
        goal="Definir procedimiento detallado de reparación con pasos, herramientas y repuestos.",
        backstory="Técnico certificado en equipos Fanuc, Haas y sistemas de bandas transportadoras.",
        llm=llm_especialista, verbose=False
    )
    verificador = Agent(
        role="Verificador de Seguridad Industrial",
        goal="Revisar diagnóstico y añadir protocolos de seguridad LOTO y EPP.",
        backstory="Especialista en seguridad industrial con certificación ISO 45001 y OSHA.",
        llm=llm_verificador, verbose=False
    )

    tarea_analisis = Task(
        description=f"""Analiza la falla industrial usando el contexto de los manuales técnicos.

        FALLA REPORTADA:
        {pregunta}

        CONTEXTO DE MANUALES:
        {contexto}

        Entrega: causas raíz (mínimo 3) y componentes sospechosos a inspeccionar.""",
        expected_output="Lista estructurada de causas raíz y componentes a inspeccionar",
        agent=analizador
    )
    tarea_procedimiento = Task(
        description="Con base en el análisis anterior, define: herramientas necesarias, pasos de diagnóstico ordenados y repuestos probables.",
        expected_output="Procedimiento detallado con herramientas, pasos y repuestos",
        agent=especialista,
        context=[tarea_analisis]
    )
    tarea_verificacion = Task(
        description="Revisa análisis y procedimiento. Entrega informe final con: Protocolo LOTO, EPP requerido, Pasos verificados, Advertencias, Resumen ejecutivo.",
        expected_output="Informe final verificado con protocolos de seguridad completos",
        agent=verificador,
        context=[tarea_analisis, tarea_procedimiento]
    )

    crew = Crew(
        agents=[analizador, especialista, verificador],
        tasks=[tarea_analisis, tarea_procedimiento, tarea_verificacion],
        verbose=False
    )

    inicio = time.time()
    resultado = crew.kickoff()
    latencia = round(time.time() - inicio, 2)

    # ── Registrar metadata adicional en la traza activa de Opik ──
    try:
        opik.update_current_trace(
            metadata={
                "modelo_analizador": modelo,
                "modelo_especialista": "llama3.1:latest",
                "modelo_verificador": "llama3.2:3b",
                "fuentes_rag": fuentes,
                "num_docs_recuperados": len(docs),
                "latencia_s": latencia,
            }
        )
    except Exception:
        pass

    return {
        "respuesta": str(resultado),
        "contexto": contexto,
        "fuentes": fuentes,
        "latencia_s": latencia,
        "modelo": modelo
    }


def evaluar_respuesta(pregunta: str, respuesta: str, contexto: str, modelo_juez: str) -> dict:
    from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric
    from deepeval.test_case import LLMTestCase
    from deepeval.models import OllamaModel

    juez = OllamaModel(model=modelo_juez)
    test_case = LLMTestCase(
        input=pregunta,
        actual_output=respuesta,
        retrieval_context=[contexto]
    )

    scores = {}
    for MetricClass in [AnswerRelevancyMetric, FaithfulnessMetric]:
        try:
            m = MetricClass(threshold=0.5, model=juez)
            m.measure(test_case)
            nombre = MetricClass.__name__.replace("Metric", "")
            scores[nombre] = round(m.score, 2)
        except Exception as e:
            scores[MetricClass.__name__.replace("Metric", "")] = "Error"

    return scores


# ════════════════════════════════════════════════════════════════
# PERSISTENCIA DEL HISTORIAL EN DISCO
# ════════════════════════════════════════════════════════════════
import json

HISTORIAL_PATH = os.path.join(BASE_DIR, "historial_diagnosticos.json")

def cargar_historial_disco() -> list:
    try:
        if os.path.exists(HISTORIAL_PATH):
            with open(HISTORIAL_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []

def guardar_historial_disco(historial: list):
    try:
        with open(HISTORIAL_PATH, "w", encoding="utf-8") as f:
            json.dump(historial, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

# ════════════════════════════════════════════════════════════════
# SESSION STATE
# ════════════════════════════════════════════════════════════════
if "historial" not in st.session_state:
    st.session_state.historial = cargar_historial_disco()
if "pregunta_activa" not in st.session_state:
    st.session_state.pregunta_activa = ""
if "input_version" not in st.session_state:
    st.session_state.input_version = 0


# ════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="padding: 0.5rem 0 1rem 0;">
        <div style="font-family: 'Rajdhani', sans-serif; font-weight: 700; font-size: 1.1rem;
                    color: #e8edf5; letter-spacing: 0.05em;">ADI WL</div>
        <div style="font-family: 'Exo 2', sans-serif; font-size: 0.78rem;
                    color: #8fa3bc; margin-top: 0.2rem;">William Carvajal · Laura Siabato</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown('<div class="card-title">⚙️ Configuración del sistema</div>', unsafe_allow_html=True)
    modelo_seleccionado = st.selectbox(
        "Modelo — Agente Analizador",
        ["qwen2.5:latest", "llama3.1:latest", "llama3.2:3b"],
        index=0
    )

    st.markdown("---")

    usar_juez = st.toggle("⚖️  Evaluar con DeepEval", value=False)
    modelo_juez = "qwen2.5:latest"
    if usar_juez:
        modelo_juez = st.selectbox(
            "Modelo juez",
            ["qwen2.5:latest", "llama3.2:3b"],
            index=0
        )

    st.markdown("---")

    st.markdown('<div class="card-title">🤖 Agentes activos</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="agent-row">
        <div class="agent-dot"></div>
        <span>Analizador</span>
        <span class="agent-model">{modelo_seleccionado}</span>
    </div>
    <div class="agent-row">
        <div class="agent-dot"></div>
        <span>Especialista</span>
        <span class="agent-model">llama3.1</span>
    </div>
    <div class="agent-row">
        <div class="agent-dot"></div>
        <span>Verificador</span>
        <span class="agent-model">llama3.2:3b</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    total = len(st.session_state.historial)
    if total > 0:
        latencias = [e["resultado"]["latencia_s"] for e in st.session_state.historial]
        avg_lat = round(sum(latencias) / total, 1)
        st.markdown(f"""
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-bottom: 0.75rem;">
            <div style="background: #141d2b; border: 1px solid #1e2d42; border-radius: 3px;
                        padding: 0.6rem; text-align: center;">
                <div style="font-family: 'Share Tech Mono', monospace; font-size: 0.65rem;
                            color: #8fa3bc; text-transform: uppercase;">Consultas</div>
                <div style="font-family: 'Rajdhani', sans-serif; font-size: 1.4rem;
                            color: #ff6b2b; font-weight: 700;">{total}</div>
            </div>
            <div style="background: #141d2b; border: 1px solid #1e2d42; border-radius: 3px;
                        padding: 0.6rem; text-align: center;">
                <div style="font-family: 'Share Tech Mono', monospace; font-size: 0.65rem;
                            color: #8fa3bc; text-transform: uppercase;">Lat. avg</div>
                <div style="font-family: 'Rajdhani', sans-serif; font-size: 1.4rem;
                            color: #00d4aa; font-weight: 700;">{avg_lat}s</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🗑️  Limpiar historial", use_container_width=True):
        st.session_state.historial = []
        guardar_historial_disco([])
        st.rerun()


# ════════════════════════════════════════════════════════════════
# HEADER PRINCIPAL
# ════════════════════════════════════════════════════════════════
st.markdown("""
<div class="main-header">
    <h1>🏭 <span>Asistente de Diagnostico</span> Industrial WL</h1>
    <p>ASISTENTE DE DIAGNOSTICO INDUSTRIAL WL · RAG + MULTI-AGENTE</p>
    <div style="margin-top: 0.75rem;">
        <span class="badge">RAG</span>
        <span class="badge">CrewAI</span>
        <span class="badge">Ollama</span>
        <span class="badge">DeepEval</span>
        <span class="badge">Opik</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# COLUMNAS PRINCIPALES
# ════════════════════════════════════════════════════════════════
col_main, col_meta = st.columns([3, 1], gap="medium")

with col_main:
    # ── Input de consulta ──────────────────────────────────────
    st.markdown('<div class="card-title">📡 Nueva consulta de diagnóstico</div>', unsafe_allow_html=True)

    pregunta = st.text_area(
        "Describe la falla del equipo:",
        value=st.session_state.pregunta_activa,
        placeholder="Ej: El motor del eje X de la CNC Haas hace ruido inusual y pierde posición durante el mecanizado. ¿Cuáles son las posibles causas?",
        height=110,
        key=f"input_pregunta_{st.session_state.input_version}"
    )

    st.markdown('<div style="font-family: Share Tech Mono, monospace; font-size: 0.68rem; color: #8fa3bc; text-transform: uppercase; letter-spacing: 0.08em; margin: 0.5rem 0 0.3rem 0;">⚡ Consultas rápidas</div>', unsafe_allow_html=True)

    ejemplos_cnc = [
        "— Selecciona un ejemplo —",
        "El motor del eje X de la CNC Haas hace ruido inusual y pierde posición durante el mecanizado. ¿Cuáles son las posibles causas?",
        "La CNC Fanuc muestra alarma 417 (parámetro incorrecto del servo) en el eje Z. ¿Cómo diagnostico y corrijo este error?",
        "El husillo de la CNC vibra excesivamente a más de 8000 RPM y la superficie mecanizada queda con marcas. ¿Qué debo revisar?",
    ]
    ejemplos_banda = [
        "— Selecciona un ejemplo —",
        "La banda transportadora se detiene intermitentemente sin mostrar alarma en el panel. ¿Qué componentes debo revisar primero?",
        "La correa de la banda transportadora presenta desgaste excesivo en un lado y se desplaza lateralmente. ¿Cuáles son las causas probables?",
        "El motor de la banda transportadora se sobrecalienta después de 30 minutos de operación y el variador de frecuencia dispara por sobrecorriente. ¿Cómo procedo?",
    ]
    ejemplos_robot = [
        "— Selecciona un ejemplo —",
        "El robot colaborativo reporta error E-STOP pero no hay obstáculo visible ni personal cerca. ¿Cómo diagnostico la causa raíz?",
        "El brazo robótico Fanuc presenta deriva en la posición del eje J3 después de varias horas de operación. ¿Qué puede estar fallando?",
        "El robot muestra error de colisión (collision detection) de forma intermitente sin que haya impacto real. ¿Cómo soluciono este problema?",
    ]

    q1, q2, q3 = st.columns(3)
    with q1:
        sel_cnc = st.selectbox("⚙️ CNC", ejemplos_cnc, index=0, key="sel_cnc")
        if sel_cnc != "— Selecciona un ejemplo —":
            if st.session_state.pregunta_activa != sel_cnc:
                st.session_state.pregunta_activa = sel_cnc
                st.rerun()
    with q2:
        sel_banda = st.selectbox("📦 Banda", ejemplos_banda, index=0, key="sel_banda")
        if sel_banda != "— Selecciona un ejemplo —":
            if st.session_state.pregunta_activa != sel_banda:
                st.session_state.pregunta_activa = sel_banda
                st.rerun()
    with q3:
        sel_robot = st.selectbox("🤖 Robot", ejemplos_robot, index=0, key="sel_robot")
        if sel_robot != "— Selecciona un ejemplo —":
            if st.session_state.pregunta_activa != sel_robot:
                st.session_state.pregunta_activa = sel_robot
                st.rerun()

    st.markdown("<div style='margin-top: 0.75rem;'></div>", unsafe_allow_html=True)

    if st.button("🔍  INICIAR DIAGNÓSTICO", type="primary", use_container_width=True):
        if pregunta.strip():
            es_valida = es_consulta_industrial(pregunta)

            if not es_valida:
                st.markdown("""
                <div style="background: rgba(255,71,87,0.08); border: 1px solid rgba(255,71,87,0.35);
                            border-left: 4px solid #ff4757; border-radius: 3px;
                            padding: 1rem 1.25rem; margin-top: 0.75rem;">
                    <div style="font-family: 'Share Tech Mono', monospace; font-size: 0.78rem;
                                color: #ff4757; text-transform: uppercase; letter-spacing: 0.08em;
                                margin-bottom: 0.4rem;">⛔ Consulta fuera de alcance</div>
                    <div style="font-family: 'Exo 2', sans-serif; font-size: 0.9rem; color: #e8edf5;">
                        Esta herramienta está diseñada exclusivamente para el diagnóstico de fallas en
                        equipos industriales: <strong>CNC, robots, bandas transportadoras, motores,
                        variadores y maquinaria industrial</strong>.
                    </div>
                    <div style="font-family: 'Share Tech Mono', monospace; font-size: 0.75rem;
                                color: #8fa3bc; margin-top: 0.5rem;">
                        → Describe una falla técnica de un equipo industrial para continuar.
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                with st.spinner("⏳ Los 3 agentes están analizando la falla... (puede tardar varios minutos en CPU)"):
                    try:
                        resultado = ejecutar_diagnostico(pregunta, modelo_seleccionado)
                        estado = "ok"
                    except Exception as e:
                        resultado = {"respuesta": f"Error: {e}", "contexto": "", "fuentes": [], "latencia_s": 0, "modelo": modelo_seleccionado}
                        estado = "error"

                scores = {}
                if usar_juez and estado == "ok":
                    with st.spinner("⚖️ DeepEval evaluando la calidad de la respuesta..."):
                        try:
                            scores = evaluar_respuesta(pregunta, resultado["respuesta"], resultado["contexto"], modelo_juez)
                        except Exception as e:
                            scores = {"Error": str(e)}

                st.session_state.historial.append({
                    "pregunta": pregunta,
                    "resultado": resultado,
                    "scores": scores,
                    "estado": estado
                })
                guardar_historial_disco(st.session_state.historial)
                st.session_state.pregunta_activa = ""
                st.session_state.input_version += 1
                st.rerun()
        else:
            st.warning("⚠️ Describe una falla antes de iniciar el diagnóstico.")

    # ── Último resultado ──────────────────────────────────────
    if st.session_state.historial:
        ultima = st.session_state.historial[-1]
        st.markdown("<div style='margin-top: 1.25rem;'></div>", unsafe_allow_html=True)

        estado_html = (
            '<span class="status-ok">● COMPLETADO</span>' if ultima["estado"] == "ok"
            else '<span class="status-error">● ERROR</span>'
        )
        st.markdown(f'<div class="card-title">💬 Diagnóstico más reciente &nbsp; {estado_html}</div>', unsafe_allow_html=True)

        if ultima["resultado"]["fuentes"]:
            fuentes_html = "".join([f'<span class="fuente-chip">📑 {f}</span>' for f in ultima["resultado"]["fuentes"]])
            st.markdown(f'<div style="margin-bottom: 0.75rem;">{fuentes_html}</div>', unsafe_allow_html=True)

        st.markdown(f'<div class="resultado-box">{ultima["resultado"]["respuesta"]}</div>', unsafe_allow_html=True)

        # ── Botones de descarga ────────────────────────────────
        if ultima["estado"] == "ok":
            st.markdown("<div style='margin-top: 0.75rem;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="card-title">⬇️ Descargar diagnóstico</div>', unsafe_allow_html=True)

            ts_filename = datetime.now().strftime("%Y%m%d_%H%M%S")
            txt_bytes = generar_txt(ultima)
            st.download_button(
                label="📝  Descargar TXT",
                data=txt_bytes,
                file_name=f"diagnostico_WL_{ts_filename}.txt",
                mime="text/plain",
                use_container_width=True,
                help="Descarga el diagnóstico completo en formato texto plano"
            )


with col_meta:
    # ── Panel de métricas ──────────────────────────────────────
    st.markdown('<div class="card-title">📊 Métricas</div>', unsafe_allow_html=True)

    if st.session_state.historial:
        ultima = st.session_state.historial[-1]
        lat = ultima["resultado"]["latencia_s"]
        modelo_usado = ultima["resultado"]["modelo"]

        st.metric("⏱️ Latencia", f"{lat}s")
        st.metric("🤖 Modelo", modelo_usado.replace(":latest", ""))
        st.metric("📜 Consultas", len(st.session_state.historial))

        scores = ultima.get("scores", {})
        if scores:
            st.markdown("<div style='margin-top: 0.75rem;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="card-title">⚖️ DeepEval</div>', unsafe_allow_html=True)
            for metrica, score in scores.items():
                if isinstance(score, float):
                    color = "#2ed573" if score >= 0.5 else "#ff4757"
                    pct = int(score * 100)
                    st.markdown(f"""
                    <div class="score-bar-container">
                        <div class="score-label">
                            <span>{metrica}</span>
                            <span style="color: {color}; font-weight: 600;">{score:.2f}</span>
                        </div>
                        <div class="score-bar">
                            <div class="score-fill" style="width: {pct}%; background: {color};"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f'<div style="font-family: Share Tech Mono, monospace; font-size: 0.72rem; color: #ff4757;">{metrica}: {score}</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background: #141d2b; border: 1px solid #1e2d42; border-radius: 4px;
                    padding: 1.5rem; text-align: center;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">📡</div>
            <div style="font-family: Share Tech Mono, monospace; font-size: 0.72rem;
                        color: #8fa3bc; text-transform: uppercase; letter-spacing: 0.08em;">
                Sin datos aún
            </div>
            <div style="font-family: Exo 2, sans-serif; font-size: 0.82rem;
                        color: #4a6080; margin-top: 0.3rem;">
                Envía tu primera consulta
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
    st.markdown('<div class="card-title">🔄 Pipeline</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family: Share Tech Mono, monospace; font-size: 0.7rem; color: #8fa3bc; line-height: 2;">
        <div style="color: #00d4aa;">① RAG</div>
        <div style="color: #4a6080; padding-left: 0.5rem;">↓ Recupera contexto</div>
        <div style="color: #ff6b2b;">② Analizador</div>
        <div style="color: #4a6080; padding-left: 0.5rem;">↓ Causas raíz</div>
        <div style="color: #ff6b2b;">③ Especialista</div>
        <div style="color: #4a6080; padding-left: 0.5rem;">↓ Procedimiento</div>
        <div style="color: #ff6b2b;">④ Verificador</div>
        <div style="color: #4a6080; padding-left: 0.5rem;">↓ LOTO + EPP</div>
        <div style="color: #ffd166;">⑤ Informe final</div>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# HISTORIAL
# ════════════════════════════════════════════════════════════════
if st.session_state.historial:
    st.markdown("---")
    st.markdown(f'<div class="card-title">📜 Historial de consultas &nbsp;<span style="color: #8fa3bc; font-weight: 400;">({len(st.session_state.historial)} registros)</span></div>', unsafe_allow_html=True)

    for i, entrada in enumerate(reversed(st.session_state.historial)):
        numero = len(st.session_state.historial) - i
        icono = "✅" if entrada["estado"] == "ok" else "❌"
        titulo = f"{icono} Consulta #{numero} — {entrada['pregunta'][:75]}{'...' if len(entrada['pregunta']) > 75 else ''}"

        with st.expander(titulo):
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.markdown("**💬 Diagnóstico generado:**")
                st.markdown(f'<div class="resultado-box" style="max-height: 300px;">{entrada["resultado"]["respuesta"]}</div>', unsafe_allow_html=True)

                # Descarga dentro del historial
                if entrada["estado"] == "ok":
                    st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
                    ts_hist = datetime.now().strftime("%Y%m%d_%H%M%S")
                    txt_h = generar_txt(entrada)
                    st.download_button(
                        label="📝 Descargar TXT",
                        data=txt_h,
                        file_name=f"diagnostico_WL_{numero}_{ts_hist}.txt",
                        mime="text/plain",
                        use_container_width=True,
                        key=f"txt_hist_{numero}"
                    )

            with col_b:
                st.markdown("**📄 Fuentes:**")
                for f in entrada["resultado"]["fuentes"]:
                    st.markdown(f'<span class="fuente-chip">📑 {f}</span>', unsafe_allow_html=True)
                st.markdown(f"""
                <div style="margin-top: 0.75rem; font-family: Share Tech Mono, monospace; font-size: 0.72rem;">
                    <div style="color: #8fa3bc; margin-bottom: 0.2rem;">MODELO</div>
                    <div style="color: #00d4aa;">{entrada['resultado']['modelo']}</div>
                    <div style="color: #8fa3bc; margin: 0.4rem 0 0.2rem 0;">LATENCIA</div>
                    <div style="color: #ff6b2b;">{entrada['resultado']['latencia_s']}s</div>
                </div>
                """, unsafe_allow_html=True)

                if entrada.get("scores"):
                    st.markdown(f"""<div style="margin-top: 0.75rem; font-family: Share Tech Mono, monospace;
                                        font-size: 0.72rem; color: #8fa3bc; margin-bottom: 0.2rem;">DEEPEVAL</div>""",
                                unsafe_allow_html=True)
                    for metrica, score in entrada["scores"].items():
                        color = "#2ed573" if isinstance(score, float) and score >= 0.5 else "#ff4757"
                        st.markdown(f'<div style="font-family: Share Tech Mono, monospace; font-size: 0.72rem; color: {color};">{metrica}: {score}</div>', unsafe_allow_html=True)