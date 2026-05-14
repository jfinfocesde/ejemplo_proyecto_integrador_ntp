import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --- Configuración de la Página ---
st.set_page_config(
    page_title="Seguridad Vial Antioquia | Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# --- Estilo CSS ---
st.markdown("""
    <style>
    .header-style {
        background: linear-gradient(90deg, #155724 0%, #28a745 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .metric-box {
        background-color: white;
        padding: 1.5rem;
        border-radius: 8px;
        border-bottom: 4px solid #28a745;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# --- Carga de Datos ---
FILE_PATH = 'Accidentes_de_tránsito_reportados_en_los_municipios_que_tienen_convenio_con_la_Gerencia_de_Seguridad_Vial_de_Antioquia_20260309.csv'

@st.cache_data
def load_data():
    # Intentar cargar con diferentes encodings si es necesario
    df = pd.read_csv(FILE_PATH, encoding='utf-8')
    
    # Limpiar nombres de columnas con caracteres especiales
    df.columns = [col.replace('', 'N') if 'PEA' in col or 'ACOMPA' in col else col.replace('', 'O') for col in df.columns]
    # Reemplazo manual para precisión
    df.columns = [
        'FECHA', 'HORA', 'GRAVEDAD', 'CLASE', 'CAUSANTE', 'DESCRIPCION_COLISIONANTE', 
        'DESCRIPCION_OBJETO_FIJO', 'ZONA', 'ESTADO', 'AREA', 'SECTOR', 
        'LOCALIZACION', 'CLIMA', 'MUNICIPIO', 'DIRECCION', 
        'V_PEATON', 'V_ACOMPANANTE', 'V_PASAJERO', 'V_CONDUCTOR', 'V_HERIDO', 'V_MUERTO'
    ]
    
    # Procesamiento de Fechas
    df['FECHA'] = pd.to_datetime(df['FECHA'], format='%d/%m/%Y', errors='coerce')
    df['Año'] = df['FECHA'].dt.year
    df['Mes'] = df['FECHA'].dt.month_name()
    
    # Procesamiento de Horas
    df['Hora_Num'] = pd.to_datetime(df['HORA'], format='%H:%M', errors='coerce').dt.hour
    
    return df

with st.spinner("🕵️ Analizando siniestralidad vial en Antioquia..."):
    df_acc = load_data()

# --- Encabezado ---
st.markdown("""
    <div class="header-style">
        <h1>🛡️ Observatorio de Seguridad Vial: Antioquia</h1>
        <p>Análisis de accidentalidad en municipios con convenio de Gerencia de Seguridad Vial.</p>
    </div>
    """, unsafe_allow_html=True)

# --- Filtros ---
with st.expander("🔍 Filtros de Territorio y Tiempo", expanded=False):
    f1, f2, f3 = st.columns(3)
    with f1:
        muni_opt = sorted(df_acc['MUNICIPIO'].unique())
        sel_muni = st.multiselect("Municipios", options=muni_opt, default=muni_opt[:5])
    with f2:
        clase_opt = df_acc['CLASE'].unique()
        sel_clase = st.multiselect("Clase de Accidente", options=clase_opt, default=clase_opt)
    with f3:
        grav_opt = df_acc['GRAVEDAD'].unique()
        sel_grav = st.multiselect("Gravedad", options=grav_opt, default=grav_opt)

# Aplicar Filtros
df = df_acc[
    (df_acc['MUNICIPIO'].isin(sel_muni)) & 
    (df_acc['CLASE'].isin(sel_clase)) & 
    (df_acc['GRAVEDAD'].isin(sel_grav))
]

# --- Métricas ---
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    st.metric("Siniestros Reportados", f"{len(df):,}")
    st.markdown('</div>', unsafe_allow_html=True)
with m2:
    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    st.metric("Total Heridos", f"{df['V_HERIDO'].sum():,}")
    st.markdown('</div>', unsafe_allow_html=True)
with m3:
    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    muertes = df['V_MUERTO'].sum()
    st.metric("Total Fallecidos", muertes, delta=None if muertes == 0 else f"{muertes} fatalidades", delta_color="inverse")
    st.markdown('</div>', unsafe_allow_html=True)
with m4:
    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    top_m = df['MUNICIPIO'].mode()[0] if not df.empty else "N/A"
    st.metric("Municipio Crítico", top_m)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- Visualizaciones ---
tab_geo, tab_causa, tab_tiempo = st.tabs(["🗺️ Geográfico", "🛠️ Causas y Gravedad", "⏰ Análisis Temporal"])

with tab_geo:
    st.subheader("Accidentalidad por Municipio")
    df_muni = df.groupby('MUNICIPIO').size().reset_index(name='Cantidad').sort_values('Cantidad', ascending=False)
    fig_muni = px.bar(df_muni, x='Cantidad', y='MUNICIPIO', orientation='h', 
                     color='Cantidad', color_continuous_scale='Greens', text_auto=True)
    st.plotly_chart(fig_muni, use_container_width=True)

with tab_causa:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Distribución por Gravedad")
        fig_grav = px.pie(df, names='GRAVEDAD', hole=0.4, color_discrete_sequence=px.colors.qualitative.Prism)
        st.plotly_chart(fig_grav, use_container_width=True)
    with c2:
        st.subheader("Clasificación del Siniestro")
        df_c = df['CLASE'].value_counts().reset_index()
        fig_c = px.bar(df_c, x='CLASE', y='count', color='CLASE', title="Tipos de Accidentes")
        st.plotly_chart(fig_c, use_container_width=True)
        
    st.subheader("Estado del Clima vs Gravedad")
    fig_weather = px.density_heatmap(df, x="CLIMA", y="GRAVEDAD", text_auto=True, color_continuous_scale="Viridis")
    st.plotly_chart(fig_weather, use_container_width=True)

with tab_tiempo:
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("Distribución Horaria (Puntos Críticos)")
        df_hora = df.groupby('Hora_Num').size().reset_index(name='Cantidad')
        fig_hora = px.area(df_hora, x='Hora_Num', y='Cantidad', title="Siniestros por Hora del Día",
                          color_discrete_sequence=['#28a745'])
        st.plotly_chart(fig_hora, use_container_width=True)
    with col_t2:
        st.subheader("Histórico Anual")
        df_year = df.groupby('Año').size().reset_index(name='Cantidad')
        fig_year = px.bar(df_year, x='Año', y='Cantidad', color='Cantidad', color_continuous_scale='Greens')
        st.plotly_chart(fig_year, use_container_width=True)

# --- Insights ---
st.divider()
st.header("💡 Hallazgos Estratégicos")
i1, i2 = st.columns(2)
with i1:
    peak_hour = df_hora.loc[df_hora['Cantidad'].idxmax(), 'Hora_Num'] if not df_hora.empty else "N/A"
    st.success(f"""
    **Análisis de Tiempo:** La hora de mayor riesgo identificada es a las **{peak_hour}:00**. 
    Esto coincide frecuentemente con horas pico de desplazamiento laboral.
    """)
with i2:
    st.info(f"""
    **Análisis Territorial:** El municipio de **{top_m}** concentra el mayor volumen de reportes. 
    Se sugiere revisar la infraestructura vial y señalización en los puntos críticos de esta localidad.
    """)

# --- Tabla de Datos ---
st.divider()
with st.expander("📄 Explorador de Registros"):
    st.dataframe(df[['FECHA', 'MUNICIPIO', 'GRAVEDAD', 'CLASE', 'CLIMA', 'V_HERIDO', 'V_MUERTO']], 
                 use_container_width=True, hide_index=True)

st.caption(f"🚀 Dashboard de Seguridad Vial | Antioquia 2026 | Dataset: {FILE_PATH}")
