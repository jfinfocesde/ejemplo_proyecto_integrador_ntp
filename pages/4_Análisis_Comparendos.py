import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --- Configuración de la Página ---
st.set_page_config(
    page_title="Analítica Avanzada de Comparendos",
    page_icon="🚦",
    layout="wide"
)

# --- Estilo CSS Mejorado ---
st.markdown("""
    <style>
    .stApp {
        background-color: #f4f7f9;
    }
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 2.5rem;
        border-radius: 1rem;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    .metric-container {
        background: white;
        padding: 1.5rem;
        border-radius: 0.75rem;
        border-top: 4px solid #3b82f6;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# --- Carga y Limpieza de Datos ---
FILE_PATH = 'Reporte_Comparendos_20260514.csv'

@st.cache_data
def load_data():
    df = pd.read_csv(FILE_PATH)
    
    # Pre-procesamiento crítico
    df['NRO COMPARENDO'] = df['NRO COMPARENDO'].astype(str)
    df['FECHA COMP'] = pd.to_datetime(df['FECHA COMP'], format='%d/%m/%Y', errors='coerce')
    
    # Limpieza de valores monetarios
    df['VALOR_NUM'] = df['VALOR'].astype(str).str.replace('.', '', regex=False).replace('nan', '0')
    df['VALOR_NUM'] = pd.to_numeric(df['VALOR_NUM'], errors='coerce').fillna(0)
    
    # Enriquecimiento temporal
    df['Mes'] = df['FECHA COMP'].dt.month_name()
    df['Mes_Num'] = df['FECHA COMP'].dt.month
    df['DiaSemana'] = df['FECHA COMP'].dt.day_name()
    df['Dia_Num'] = df['FECHA COMP'].dt.dayofweek
    df['Año'] = df['FECHA COMP'].dt.year
    
    return df

with st.spinner("🚀 Procesando inteligencia de datos vial..."):
    df_raw = load_data()

# --- Header Principal ---
st.markdown("""
    <div class="main-header">
        <h1>🚦 Inteligencia de Datos: Reporte de Comparendos</h1>
        <p>Análisis profundo de infracciones, recaudación y patrones de comportamiento vial.</p>
    </div>
    """, unsafe_allow_html=True)

# --- Filtros Inteligentes (Main Area) ---
with st.expander("🛠️ Panel de Control y Filtros", expanded=False):
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        years = st.multiselect("Año", options=sorted(df_raw['Año'].dropna().unique()), default=sorted(df_raw['Año'].dropna().unique()))
    with c2:
        clases = st.multiselect("Clase de Vehículo", options=df_raw['CLASE'].dropna().unique(), default=df_raw['CLASE'].dropna().unique())
    with c3:
        servicios = st.multiselect("Servicio", options=df_raw['SERVICIO'].dropna().unique(), default=df_raw['SERVICIO'].dropna().unique())
    with c4:
        estados = st.multiselect("Estado Jurídico", options=df_raw['ESTADO'].unique(), default=df_raw['ESTADO'].unique())

# Aplicar filtros
df = df_raw[
    (df_raw['Año'].isin(years)) & 
    (df_raw['CLASE'].isin(clases)) & 
    (df_raw['SERVICIO'].isin(servicios)) & 
    (df_raw['ESTADO'].isin(estados))
]

# --- KPIs Resumen ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Volumen Total", f"{len(df):,}")
    st.markdown('</div>', unsafe_allow_html=True)
with k2:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Recaudación Proyectada", f"${df['VALOR_NUM'].sum():,.0f}")
    st.markdown('</div>', unsafe_allow_html=True)
with k3:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    val_medio = df['VALOR_NUM'].mean()
    st.metric("Ticket Promedio", f"${val_medio:,.0f}")
    st.markdown('</div>', unsafe_allow_html=True)
with k4:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    top_v = df['PLACA'].mode()[0] if not df.empty else "N/A"
    st.metric("Infractor Recurrente", top_v)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- Secciones de Análisis ---
tab1, tab2, tab3, tab4 = st.tabs(["📅 Temporal", "🚘 Vehicular", "📊 Infracciones", "💡 Insights Pro"])

# --- TAB 1: Análisis Temporal ---
with tab1:
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("Tendencia de Comparendos por Mes")
        df_mes = df.groupby(['Mes_Num', 'Mes']).size().reset_index(name='Cantidad').sort_values('Mes_Num')
        fig_mes = px.bar(df_mes, x='Mes', y='Cantidad', text_auto='.2s',
                        color='Cantidad', color_continuous_scale='Blues')
        st.plotly_chart(fig_mes, use_container_width=True)
        
    with col_t2:
        st.subheader("Actividad por Día de la Semana")
        dias_orden = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        df_dia = df.groupby('DiaSemana').size().reindex(dias_orden).reset_index(name='Cantidad')
        fig_dia = px.line(df_dia, x='DiaSemana', y='Cantidad', markers=True, line_shape='spline',
                         color_discrete_sequence=['#ef4444'])
        st.plotly_chart(fig_dia, use_container_width=True)

    st.subheader("Mapa de Calor: Concentración por Día y Mes")
    df_heat = df.groupby(['Mes', 'DiaSemana']).size().unstack(fill_value=0)
    df_heat = df_heat.reindex(index=df['Mes'].unique(), columns=dias_orden)
    fig_heat = px.imshow(df_heat, text_auto=True, aspect="auto", color_continuous_scale='YlOrRd')
    st.plotly_chart(fig_heat, use_container_width=True)

# --- TAB 2: Análisis Vehicular ---
with tab2:
    c_v1, c_v2 = st.columns(2)
    with c_v1:
        st.subheader("Distribución por Clase de Vehículo")
        fig_clase = px.treemap(df, path=['CLASE'], values='VALOR_NUM', 
                              color='VALOR_NUM', color_continuous_scale='Viridis')
        st.plotly_chart(fig_clase, use_container_width=True)
    
    with c_v2:
        st.subheader("Tipo de Servicio")
        fig_serv = px.sunburst(df, path=['SERVICIO', 'CLASE'], values='VALOR_NUM',
                              color='SERVICIO', color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_serv, use_container_width=True)

    st.subheader("Top 10 Placas con más Comparendos")
    top_placas = df['PLACA'].value_counts().head(10).reset_index()
    top_placas.columns = ['PLACA', 'Cantidad']
    fig_top_p = px.bar(top_placas, x='PLACA', y='Cantidad', color='Cantidad',
                      color_continuous_scale='Reds', text_auto=True)
    st.plotly_chart(fig_top_p, use_container_width=True)

# --- TAB 3: Infracciones ---
with tab3:
    st.subheader("Análisis de Gravedad de Infracciones")
    df_infra = df.groupby('INFRACCION').agg({'VALOR_NUM': 'sum', 'NRO COMPARENDO': 'count'}).reset_index()
    df_infra.columns = ['INFRACCION', 'Recaudación', 'Volumen']
    fig_bubble = px.scatter(df_infra, x='Volumen', y='Recaudación', size='Recaudación', 
                           color='INFRACCION', hover_name='INFRACCION', log_x=True)
    st.plotly_chart(fig_bubble, use_container_width=True)

    col_i1, col_i2 = st.columns(2)
    with col_i1:
        st.subheader("Inmovilizaciones por Infracción")
        df_inmo = df[df['INMOVILIZADO'] == 'SI']['INFRACCION'].value_counts().head(10).reset_index()
        fig_inmo = px.pie(df_inmo, names='INFRACCION', values='count', hole=0.5)
        st.plotly_chart(fig_inmo, use_container_width=True)
    
    with col_i2:
        st.subheader("Efectividad de POLCA")
        df_polca = df.groupby('POLCA').size().reset_index(name='Cantidad')
        fig_polca = px.bar(df_polca, x='POLCA', y='Cantidad', color='POLCA',
                          color_discrete_map={'SI': '#1e3a8a', 'NO': '#94a3b8'})
        st.plotly_chart(fig_polca, use_container_width=True)

# --- TAB 4: Insights Pro ---
with tab4:
    st.header("🔬 Análisis de Hallazgos Críticos")
    
    # Insight 1: Recaudación
    top_infra_val = df.groupby('INFRACCION')['VALOR_NUM'].sum().idxmax()
    max_val = df.groupby('INFRACCION')['VALOR_NUM'].sum().max()
    
    # Insight 2: Tiempo
    peak_day = df_dia.loc[df_dia['Cantidad'].idxmax(), 'DiaSemana']
    
    # Insight 3: Vehículos
    top_clase = df['CLASE'].value_counts().idxmax()

    st.info(f"""
    **1. Impacto Financiero:** La infracción **{top_infra_val}** es la mayor generadora de ingresos con un total de **${max_val:,.0f}**. 
    Se recomienda priorizar campañas de prevención sobre este código específico.
    """)
    
    st.warning(f"""
    **2. Concentración Temporal:** El día **{peak_day}** registra el mayor volumen de infracciones. 
    Esto sugiere una necesidad de mayor presencia de agentes de tránsito en estos días específicos.
    """)
    
    st.success(f"""
    **3. Perfil de Infractor:** Los vehículos de tipo **{top_clase}** son los más sancionados. 
    El enfoque de las auditorías preventivas debería centrarse en este segmento del parque automotor.
    """)

# --- Footer ---
st.divider()
st.caption(f"🚀 Sistema Analítico Cesde EDA | Reporte Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')} | Dataset: {FILE_PATH}")
