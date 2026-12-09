import streamlit as st
from google import genai
from google.genai import types
from fpdf import FPDF

st.set_page_config(page_title="Sintetizador PDF con IA", layout="wide")
st.title("📄 Sintetizador Inteligente de Documentos PDF")

api_key = st.sidebar.text_input("Gemini API Key:", type="password")
tipo_reporte = st.sidebar.selectbox(
    "Enfoque del reporte:",
    [
        "Resumen Ejecutivo General",
        "Extracción de Riesgos, Cláusulas y Fechas Clave",
        "Puntos de Acción y Tareas Técnicas",
        "Análisis Financiero y Métricas"
    ]
)
filtro_tema = st.sidebar.text_input(
    "Filtrar por tema específico (opcional):",
    placeholder="Ej: garantías, plazos de entrega, costos..."
)

archivo_pdf = st.file_uploader("Subí un documento PDF (ej: 20+ páginas):", type=["pdf"])

def generar_pdf(texto_contenido):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Helvetica", size=11)
    # Limpiamos caracteres no compatibles con latin-1 básico para evitar errores de codificación
    texto_limpio = texto_contenido.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 7, texto_limpio)
    return bytes(pdf.output())

if archivo_pdf is not None:
    st.info(f"Archivo cargado: **{archivo_pdf.name}** ({round(archivo_pdf.size / 1024, 1)} KB)")
    
    if st.button("Generar Reporte Sintetizado", type="primary"):
        if not api_key:
            st.error("Ingresá tu Gemini API Key en la barra lateral.")
        else:
            try:
                with st.spinner("Leyendo documento completo y sintetizando información..."):
                    client = genai.Client(api_key=api_key)
                    pdf_bytes = archivo_pdf.read()
                    
                    instruccion = f"""
                    Analizá el documento PDF adjunto y generá un reporte profesional bajo el enfoque: '{tipo_reporte}'.
                    {f"Prestá especial atención y filtrá información relacionada con: {filtro_tema}." if filtro_tema else ""}
                    
                    Estructurá la salida de forma clara con:
                    1. SÍNTESIS EJECUTIVA (máximo 2 párrafos)
                    2. HALLAZGOS Y DATOS CLAVE (en viñetas con cifras o referencias exactas del texto)
                    3. CONCLUSIONES / PRÓXIMOS PASOS
                    
                    No uses formato Markdown complejo (como tablas con barras | o asteriscos dobles), usá texto limpio con guiones y mayúsculas para títulos.
                    """
                    
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[
                            types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
                            instruccion
                        ]
                    )
                    
                    resultado = response.text
                    st.subheader("📋 Reporte Generado")
                    st.text_area("Vista previa del reporte:", resultado, height=350)
                    
                    pdf_salida = generar_pdf(resultado)
                    st.download_button(
                        label="⬇️ Descargar Reporte en PDF",
                        data=pdf_salida,
                        file_name=f"reporte_{archivo_pdf.name}",
                        mime="application/pdf"
                    )
            except Exception as e:
                st.error(f"Error al procesar el PDF: {e}")