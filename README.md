 # 🔧 Asistente de Diagnóstico de Fallas Industriales

**Proyecto Deep Learning — Corte 1 & 2**  
**Equipo:** William Carvajal y Laura Siabato  
**Fecha:** Abril–Mayo 2026  
**Repositorio:** [diagnostico-fallas-llm](https://github.com/alejasuarez1117-lgtm/diagnostico-fallas-llm)

---

## 📋 Descripción

Sistema de diagnóstico inteligente de fallas en equipos industriales (robots, máquinas CNC y bandas transportadoras). Combina modelos de lenguaje locales (LLMs via Ollama), un pipeline **RAG (Retrieval-Augmented Generation)** sobre manuales técnicos reales, y un sistema multi-agente con **CrewAI** para guiar el diagnóstico paso a paso.

El sistema está diseñado para técnicos de mantenimiento, ingenieros de planta y estudiantes de ingeniería mecatrónica/electrónica.

---

## 🎯 Caso de Uso

En entornos de manufactura y laboratorios, los técnicos enfrentan fallas en equipos complejos que requieren consultar manuales extensos y experiencia acumulada. Este asistente:

- Busca información relevante en manuales técnicos usando RAG
- Guía el diagnóstico paso a paso con agentes de IA
- Ejecuta todo **localmente** (sin enviar datos a APIs externas), ideal para entornos industriales con datos confidenciales
- Fundamenta sus respuestas en documentos reales del fabricante, eliminando alucinaciones

| Usuario | Necesidad |
|---------|-----------|
| Técnico de mantenimiento | Diagnosticar fallas rápidamente sin buscar en manuales |
| Ingeniero de planta | Consultar procedimientos de reparación |
| Profesores y Estudiantes (Meca/Electrónica) | Aprender sobre fallas comunes de equipos industriales |

---

## 🗂️ Estructura del Repositorio

```
├── data/
│   ├── manuales_bandas/       # PDFs de bandas transportadoras
│   ├── manuales_cnc/          # PDFs de máquinas CNC
│   ├── manuales_robots/       # PDFs de robots (ej. Fanuc)
│   ├── troubleshooting/       # Guías de troubleshooting
│   ├── chroma_db/             # Base de datos vectorial ChromaDB
│   └── faiss_db/              # Base de datos vectorial FAISS
├── src/
│   ├── agents/
│   │   └── __init__.py        # Agentes CrewAI de diagnóstico
│   ├── evaluation/
│   │   └── __init__.py        # Evaluación con DeepEval
│   ├── rag/
│   │   ├── __init__.py
│   │   └── retriever.py       # Pipeline RAG con LangChain
│   └── app.py                 # Interfaz web con Streamlit
├── notebooks/
│   └── ProyectoFinal.ipynb    # Notebook principal del proyecto
├── requirements.txt
└── README.md
```

---

## 🧠 Arquitectura del Sistema

### Pipeline RAG
1. **Carga** → Lee los PDFs de manuales técnicos con `PyPDFDirectoryLoader`
2. **Chunking** → Divide el texto en fragmentos de 800 caracteres con solapamiento de 100 (`RecursiveCharacterTextSplitter`)
3. **Embeddings** → Convierte los chunks en vectores con `nomic-embed-text` via Ollama
4. **Almacenamiento** → Guarda los vectores en ChromaDB (desarrollo) y FAISS (producción)
5. **Recuperación** → Busca los 4 chunks más relevantes para cada pregunta por similitud semántica

### Sistema Multi-Agente (CrewAI)
| Agente | Modelo | Rol |
|--------|--------|-----|
| 🔍 Analizador de Fallas | `qwen2.5:latest` (configurable) | Identifica causas raíz basándose en manuales |
| 🛠️ Especialista Técnico | `llama3.1:latest` | Define procedimientos y herramientas de reparación |
| ✅ Verificador de Seguridad | `llama3.2:3b` | Añade protocolos LOTO, EPP y advertencias de seguridad |

### Flujo del Sistema

```
                        TÉCNICO / USUARIO
                               │
                 ┌─────────────▼─────────────┐
                 │     1. CONSULTA DE FALLA   │
                 │  Describe síntoma del equipo│
                 └─────────────┬─────────────┘
                               │
          ┌────────────────────▼────────────────────┐
          │          2. RAG — RETRIEVER              │
          │  Búsqueda semántica · nomic-embed-text   │
          └──────┬─────────────────────────┬────────┘
       query ◄───┤                         │ chunks
          ┌──────▼──────┐                  │
          │  ChromaDB   │──────────────────┘
          │    FAISS    │
          └─────────────┘
                               │
                 ┌─────────────▼─────────────┐
                 │  3. TOP-4 CHUNKS RELEVANTES│
                 │  Contexto de manuales PDF  │
                 └─────────────┬─────────────┘
                               │
     ┌─────────────────────────▼──────────────────────────┐
     │            SISTEMA MULTI-AGENTE — CREWAI            │
     │                                                      │
     │  ┌──────────────────────────────────────────────┐   │
     │  │  AGENTE 1 — ANALIZADOR DE FALLAS             │   │
     │  │  qwen2.5:latest · Identifica causas raíz     │   │
     │  └───────────────────────┬──────────────────────┘   │
     │                          │ context[task_1]           │
     │  ┌──────────────────────────────────────────────┐   │
     │  │  AGENTE 2 — ESPECIALISTA TÉCNICO             │   │
     │  │  llama3.1:latest · Procedimiento y tools     │   │
     │  └───────────────────────┬──────────────────────┘   │
     │                          │ context[task_1,2]         │
     │  ┌──────────────────────────────────────────────┐   │
     │  │  AGENTE 3 — VERIFICADOR DE SEGURIDAD         │   │
     │  │  llama3.2:3b · Protocolos LOTO y EPP         │   │
     │  └───────────────────────┬──────────────────────┘   │
     └───────────────┬──────────┴──────────┬───────────────┘
                     │                     │
          ┌──────────▼───────┐   ┌─────────▼────────┐
          │ DEEPEVAL          │   │ OPIK              │
          │ AnswerRelevancy   │   │ Input / Output    │
          │ Faithfulness      │   │ Latencia · Tokens │
          │ ContextualRecall  │   │ Errores           │
          └──────────┬───────┘   └─────────┬────────┘
                     └──────────┬──────────┘
                 ┌──────────────▼─────────────┐
                 │    4. INTERFAZ — STREAMLIT  │
                 │  app.py · Historial · Score │
                 └──────────────┬─────────────┘
                                │
                 ┌──────────────▼─────────────┐
                 │    DIAGNÓSTICO VERIFICADO   │
                 │ Causas · Procedimiento      │
                 │ Seguridad · Fuentes         │
                 └────────────────────────────┘
```

---

## ⚙️ Requisitos

### Modelos Ollama
```bash
ollama pull qwen2.5:latest       # 4.7 GB — Modelo principal
ollama pull llama3.1:latest      # 4.9 GB — Modelo especialista
ollama pull llama3.2:3b          # 2.0 GB — Modelo verificador / respaldo
ollama pull nomic-embed-text     # Embeddings para RAG
```

### Dependencias Python
```
Python 3.13.7
deepeval==3.9.7
opik==2.0.14
ollama==0.6.0
langchain
langchain-community
langchain-text-splitters
langchain-ollama
langchain-chroma
chromadb
faiss-cpu
pypdf
streamlit
crewai
```

Instalar todo con:
```bash
pip install -r requirements.txt
```

---

## 🚀 Cómo Ejecutar

### 1. Iniciar Ollama
```bash
ollama serve
```

### 2. Construir la base de datos vectorial
```bash
# Ejecutar las celdas del notebook o correr el script de indexación
jupyter notebook notebooks/ProyectoFinal.ipynb
```

### 3. Lanzar la interfaz web
```bash
streamlit run src/app.py
```

La aplicación estará disponible en `http://localhost:8501`

---

## 📊 Evaluación

El proyecto usa **DeepEval** con el paradigma *LLM as a Judge* para evaluar la calidad de las respuestas:

| Métrica | Umbral | Descripción |
|---------|--------|-------------|
| `AnswerRelevancyMetric` | 0.5 | Relevancia de la respuesta respecto a la pregunta |
| `FaithfulnessMetric` | 0.5 | Fidelidad al contexto recuperado de los manuales |
| `ContextualRecallMetric` | 0.5 | Cobertura del contexto relevante en la respuesta |

**Resultados Corte 1 (sin RAG):**
- 3/3 consultas aprobadas (100%)
- Score más alto: 0.90 en consulta sobre motor CNC
- Latencia promedio: ~122 segundos (CPU, sin GPU)

El trazado completo de experimentos se registra en **Opik** (`diagnostico-fallas-corte1`).

---

## 🔭 Trabajo Futuro

- [ ] Integrar GPU para reducir latencias de inferencia
- [ ] Ampliar base de manuales técnicos
- [ ] Comparación sistemática entre `qwen2.5` y `llama3.1` en métricas RAG
- [ ] Exportar reportes de diagnóstico en PDF
- [ ] Autenticación de usuarios y registro de historial persistente

---

## 👥 Autores

| Nombre | GitHub |
|--------|--------|
| William Carvajal | — |
| Laura Siabato | [@alejasuarez1117-lgtm](https://github.com/alejasuarez1117-lgtm) |
