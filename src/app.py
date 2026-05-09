
import streamlit as st
import time
import os

os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "YES"
os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "300"

st.set_page_config(
    page_title="Asistente de Diagnóstico Industrial",
    page_icon="🔧",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAISS_PATH = os.path.join(BASE_DIR, "..", "data", "faiss_db")

@st.cache_resource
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

def ejecutar_diagnostico(pregunta: str, modelo: str) -> dict:
    from crewai import Agent, Task, Crew, LLM

    retriever = cargar_retriever()

    docs = retriever.invoke(pregunta)
    contexto = "\n\n---\n\n".join([d.page_content for d in docs])
    fuentes = list(set([os.path.basename(d.metadata.get("source", "?")) for d in docs]))

    llm_principal    = LLM(model=f"ollama/{modelo}", base_url="http://localhost:11434")
    llm_especialista = LLM(model="ollama/llama3.1:latest", base_url="http://localhost:11434")
    llm_verificador  = LLM(model="ollama/llama3.2:3b", base_url="http://localhost:11434")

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
        description=f"""Analiza la falla: {pregunta}
        CONTEXTO DE MANUALES:
        {contexto}
        Entrega: causas raíz y componentes sospechosos.""",
        expected_output="Lista de causas raíz y componentes a inspeccionar",
        agent=analizador
    )
    tarea_procedimiento = Task(
        description="Define herramientas, pasos de diagnóstico y reparación ordenados.",
        expected_output="Procedimiento detallado con herramientas y pasos",
        agent=especialista,
        context=[tarea_analisis]
    )
    tarea_verificacion = Task(
        description="Añade protocolo LOTO, EPP y advertencias. Entrega informe final verificado.",
        expected_output="Informe final con protocolos de seguridad",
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

    metricas = [
        AnswerRelevancyMetric(threshold=0.5, model=juez),
        FaithfulnessMetric(threshold=0.5, model=juez)
    ]

    scores = {}
    for metrica in metricas:
        try:
            metrica.measure(test_case)
            nombre = metrica.__class__.__name__.replace("Metric", "")
            scores[nombre] = round(metrica.score, 2)
        except Exception as e:
            scores[metrica.__class__.__name__] = "Error"

    return scores

# ════════════════════════════════════════════════════════════
# INTERFAZ
# ════════════════════════════════════════════════════════════

st.title("🔧 Asistente de Diagnóstico Industrial")
st.markdown("**Deep Learning — William Carvajal y Laura Siabato**")
st.divider()

with st.sidebar:
    st.header("⚙️ Configuración")
    modelo_seleccionado = st.selectbox(
        "🤖 Modelo principal (Agente 1)",
        ["qwen2.5:latest", "llama3.1:latest", "llama3.2:3b"],
        index=0
    )
    usar_juez = st.toggle("⚖️ Evaluar con DeepEval", value=False)
    if usar_juez:
        modelo_juez = st.selectbox(
            "🧑‍⚖️ Modelo juez",
            ["qwen2.5:latest", "llama3.2:3b"],
            index=0
        )
    st.divider()
    st.markdown("**🤖 Agentes activos:**")
    st.markdown(f"🔍 Analizador → `{modelo_seleccionado}`")
    st.markdown("🛠️ Especialista → `llama3.1:latest`")
    st.markdown("✅ Verificador → `llama3.2:3b`")
    st.divider()
    if st.button("🗑️ Limpiar historial"):
        st.session_state.historial = []
        st.rerun()

if "historial" not in st.session_state:
    st.session_state.historial = []

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📋 Nueva consulta")
    pregunta = st.text_area(
        "Describe la falla del equipo:",
        placeholder="Ej: El motor del eje X de la CNC hace ruido inusual y pierde posición...",
        height=120
    )
    if st.button("🔍 Diagnosticar", type="primary", use_container_width=True):
        if pregunta.strip():
            with st.spinner("⏳ Los 3 agentes están analizando... (puede tardar varios minutos)"):
                resultado = ejecutar_diagnostico(pregunta, modelo_seleccionado)
            scores = {}
            if usar_juez:
                with st.spinner("⚖️ DeepEval evaluando la respuesta..."):
                    scores = evaluar_respuesta(
                        pregunta,
                        resultado["respuesta"],
                        resultado["contexto"],
                        modelo_juez
                    )
            st.session_state.historial.append({
                "pregunta": pregunta,
                "resultado": resultado,
                "scores": scores
            })
            st.rerun()
        else:
            st.warning("⚠️ Escribe una pregunta antes de diagnosticar")

with col2:
    st.subheader("📊 Última evaluación")
    if st.session_state.historial:
        ultima = st.session_state.historial[-1]
        scores = ultima.get("scores", {})
        if scores:
            for metrica, score in scores.items():
                if isinstance(score, float):
                    color = "🟢" if score >= 0.5 else "🔴"
                    st.metric(f"{color} {metrica}", f"{score:.2f}")
                else:
                    st.metric(metrica, score)
        else:
            st.info("Activa DeepEval en el panel izquierdo")
    st.subheader("⏱️ Última latencia")
    if st.session_state.historial:
        lat = st.session_state.historial[-1]["resultado"]["latencia_s"]
        st.metric("Tiempo de respuesta", f"{lat}s")

st.divider()
st.subheader(f"📜 Historial ({len(st.session_state.historial)} consultas)")

for i, entrada in enumerate(reversed(st.session_state.historial)):
    numero = len(st.session_state.historial) - i
    with st.expander(f"Consulta {numero}: {entrada['pregunta'][:70]}..."):
        col_a, col_b = st.columns([3, 1])
        with col_a:
            st.markdown("**💬 Diagnóstico:**")
            st.markdown(entrada["resultado"]["respuesta"])
        with col_b:
            st.markdown("**📄 Fuentes:**")
            for f in entrada["resultado"]["fuentes"]:
                st.caption(f"📑 {f}")
            st.markdown("**🤖 Modelo:**")
            st.caption(entrada["resultado"]["modelo"])
            st.markdown("**⏱️ Latencia:**")
            st.caption(f"{entrada['resultado']['latencia_s']}s")
            if entrada.get("scores"):
                st.markdown("**⚖️ DeepEval:**")
                for metrica, score in entrada["scores"].items():
                    st.caption(f"{metrica}: {score}")
