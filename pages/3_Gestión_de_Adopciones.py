import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --- Configuración de la Página ---
st.set_page_config(
    page_title="Gestión de Adopciones | Dashboard",
    page_icon="🐾",
    layout="wide"
)

# --- Estilo CSS Personalizado ---
st.markdown("""
    <style>
    .main {
        background-color: #fcfcfc;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border: 1px solid #f0f0f0;
    }
    .status-badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .header-container {
        background: linear-gradient(90deg, #4b6cb7 0%, #182848 100%);
        padding: 40px;
        border-radius: 20px;
        color: white;
        margin-bottom: 30px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Constantes ---
BASE_URL = "https://pi-deploy-ouni.onrender.com"
AUTH = ("admin", "admin123")

# --- Funciones de Datos ---
@st.cache_data(ttl=600)
def fetch_api_data(endpoint):
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", auth=AUTH, timeout=15)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error al conectar con la API ({endpoint}): {e}")
        return []

def get_dashboard_data():
    mascotas = fetch_api_data("/api/mascotas")
    adoptantes = fetch_api_data("/api/adoptantes")
    solicitudes = fetch_api_data("/api/solicitudes")
    
    df_mascotas = pd.DataFrame(mascotas)
    df_adoptantes = pd.DataFrame(adoptantes)
    
    # Normalizar solicitudes (aplanar JSON anidado)
    df_solicitudes = pd.json_normalize(solicitudes)
    
    return df_mascotas, df_adoptantes, df_solicitudes

# --- Carga de Datos con Manejo de "Cold Start" ---
def load_all_data():
    try:
        with st.spinner("🚀 Despertando al servidor en Render (esto puede tardar 60 segundos)..."):
            df_m, df_a, df_s = get_dashboard_data()
            
            if df_m.empty and df_a.empty and df_s.empty:
                raise Exception("No se recibieron datos de la API")
            
            return df_m, df_a, df_s, True
    except Exception as e:
        return None, None, None, False

df_m, df_a, df_s, success = load_all_data()

if not success:
    st.error("⚠️ El servidor de la API está tardando en responder.")
    st.info("ℹ️ **Nota de Render.com:** Debido a que el servicio está en una cuenta gratuita, se 'duerme' tras periodos de inactividad. El primer acceso puede tardar hasta un minuto mientras el sistema se reinicia.")
    
    if st.button("🔄 Reintentar Conexión"):
        st.cache_data.clear()
        st.rerun()
    
    st.stop() # Detener la ejecución si no hay datos

# --- Header ---
st.markdown(f"""
    <div class="header-container">
        <h1>📊 Panel de Gestión de Adopciones</h1>
        <p>Sistema de Monitoreo en Tiempo Real | Cesde NTP</p>
    </div>
    """, unsafe_allow_html=True)

# --- Interactive Filters (Main Area) ---
with st.expander("🔍 Opciones de Filtrado", expanded=False):
    fcol1, fcol2 = st.columns(2)
    if not df_m.empty:
        with fcol1:
            especie_filter = st.multiselect(
                "Filtrar por Especie",
                options=df_m['especie'].unique(),
                default=df_m['especie'].unique()
            )
        with fcol2:
            estado_m_filter = st.multiselect(
                "Estado de Mascota",
                options=df_m['estado'].unique(),
                default=df_m['estado'].unique()
            )
        
        # Aplicar filtros
        mask_m = df_m['especie'].isin(especie_filter) & df_m['estado'].isin(estado_m_filter)
        filtered_m = df_m[mask_m]
    else:
        filtered_m = df_m

# --- KPI Section ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Mascotas", len(df_m), delta=None)
with col2:
    st.metric("Adoptantes", len(df_a), delta=None)
with col3:
    pending = len(df_s[df_s['estado'] == 'PENDIENTE']) if not df_s.empty else 0
    st.metric("Solicitudes Pendientes", pending, delta=f"{pending} activas", delta_color="inverse")
with col4:
    available = len(df_m[df_m['estado'] == 'DISPONIBLE']) if not df_m.empty else 0
    st.metric("Disponibles para Adopción", available)

st.divider()

# --- Tabs for Detailed Analysis ---
tab_overview, tab_mascotas, tab_adoptantes, tab_solicitudes = st.tabs([
    "📈 Vista General", 
    "🐶 Mascotas", 
    "👤 Adoptantes", 
    "📝 Solicitudes"
])

# --- Tab: Vista General ---
with tab_overview:
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Distribución por Especie")
        if not df_m.empty:
            fig_pie = px.pie(
                df_m, 
                names='especie', 
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Pastel,
                title="Composición de la Población"
            )
            fig_pie.update_layout(margin=dict(t=30, b=0, l=0, r=0))
            st.plotly_chart(fig_pie, use_container_width=True)
    
    with c2:
        st.subheader("Estado de las Solicitudes")
        if not df_s.empty:
            status_counts = df_s['estado'].value_counts().reset_index()
            status_counts.columns = ['estado', 'count']
            fig_bar = px.bar(
                status_counts,
                x='estado',
                y='count',
                color='estado',
                color_discrete_map={'PENDIENTE': '#FFA500', 'APROBADA': '#28A745', 'RECHAZADA': '#DC3545'},
                title="Progreso de Adopciones"
            )
            st.plotly_chart(fig_bar, use_container_width=True)

# --- Tab: Mascotas ---
with tab_mascotas:
    st.subheader("Explorador de Mascotas")
    
    # Gráfico de Edad vs Tamaño
    if not filtered_m.empty:
        fig_scatter = px.scatter(
            filtered_m,
            x='edad',
            y='tamano',
            color='especie',
            size='edad',
            hover_name='nombre',
            title="Relación Edad y Tamaño por Especie",
            labels={'edad': 'Edad (Años)', 'tamano': 'Tamaño'}
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        st.dataframe(
            filtered_m[['id', 'nombre', 'especie', 'edad', 'tamano', 'estado']].style.map(
                lambda x: 'background-color: #d4edda' if x == 'DISPONIBLE' else ('background-color: #f8d7da' if x == 'ADOPTADO' else ''),
                subset=['estado']
            ),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.warning("No hay mascotas que coincidan con los filtros.")

# --- Tab: Adoptantes ---
with tab_adoptantes:
    st.subheader("Perfil de Adoptantes")
    if not df_a.empty:
        col_a1, col_a2 = st.columns([1, 2])
        
        with col_a1:
            st.write("Distribución de Espacio (Patio)")
            patio_counts = df_a['tienePatio'].value_counts().reset_index()
            patio_counts.columns = ['Tiene Patio', 'Cantidad']
            fig_patio = px.pie(patio_counts, names='Tiene Patio', values='Cantidad', color='Tiene Patio',
                             color_discrete_map={True: '#4b6cb7', False: '#e0e0e0'})
            st.plotly_chart(fig_patio, use_container_width=True)
            
        with col_a2:
            st.write("Distribución de Edades")
            fig_hist = px.histogram(df_a, x='edad', nbins=10, title="Edad de los Adoptantes",
                                   color_discrete_sequence=['#4b6cb7'])
            st.plotly_chart(fig_hist, use_container_width=True)
            
        st.dataframe(df_a, use_container_width=True, hide_index=True)

# --- Tab: Solicitudes ---
with tab_solicitudes:
    st.subheader("Seguimiento de Trámites")
    if not df_s.empty:
        # Renombrar columnas para mejor lectura en la tabla
        display_s = df_s.copy()
        if 'mascota.nombre' in display_s.columns:
            display_s = display_s.rename(columns={
                'id': 'ID Solicitud',
                'estado': 'Estado',
                'mascota.nombre': 'Mascota',
                'adoptante.nombre': 'Adoptante',
                'adoptante.identificacion': 'ID Adoptante'
            })
            
        cols_to_show = ['ID Solicitud', 'Mascota', 'Adoptante', 'Estado']
        st.dataframe(display_s[[c for c in cols_to_show if c in display_s.columns]], 
                     use_container_width=True, 
                     hide_index=True)
        
        # Análisis de solicitudes por mascota
        if 'mascota.especie' in df_s.columns:
            st.write("#### Interés por Especie")
            specie_interest = df_s['mascota.especie'].value_counts().reset_index()
            specie_interest.columns = ['Especie', 'Solicitudes']
            fig_interest = px.bar(specie_interest, x='Especie', y='Solicitudes', orientation='v',
                                 color='Solicitudes', color_continuous_scale='Viridis')
            st.plotly_chart(fig_interest, use_container_width=True)
    else:
        st.info("No hay solicitudes registradas actualmente.")

# --- Footer ---
st.markdown("---")
st.caption(f"Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Conectado a {BASE_URL}")
