import streamlit as st
import requests
import json
import folium
from streamlit_folium import st_folium, folium_static
import pandas as pd
from datetime import datetime
import geopandas as gpd
from shapely.geometry import shape
import warnings
import os
import shutil
import boto3
from dotenv import load_dotenv
import tempfile
import uuid
warnings.filterwarnings('ignore')

# Cargar variables de entorno
load_dotenv()

def style(maxwidth=None):
    letra_options = '1vw'
    letra_titulo  = '1vw'
    
    if isinstance(maxwidth,(float,int)):
        if maxwidth < 1280:
            letra_options = '10px'
            letra_titulo  = '10px'
        elif 1280 <= maxwidth < 1600:
            letra_options = '12px'
            letra_titulo  = '12px'
        elif 1600 <= maxwidth < 1920:
            letra_options = '14px'
            letra_titulo  = '14px'
        else:
            letra_options = '16px'
            letra_titulo  = '16px'

    st.markdown(
        f"""
        <style>
    
        .stApp {{
            background-color: #fff;        
            opacity: 1;
            background-size: cover;
        }}
        
        div[data-testid="collapsedControl"] {{
            color: #000;
            }}
        
        div[data-testid="collapsedControl"] svg {{
            background-image: url('https://iconsapp.nyc3.digitaloceanspaces.com/house-black.png');
            background-size: cover;
            fill: transparent;
            width: 20px;
            height: 20px;
        }}
        
        div[data-testid="collapsedControl"] button {{
            background-color: transparent;
            border: none;
            cursor: pointer;
            padding: 0;
        }}

        div[data-testid="stToolbar"] {{
            visibility: hidden; 
            height: 0%; 
            position: fixed;
            }}
        div[data-testid="stDecoration"] {{
            visibility: hidden; 
            height: 0%; 
            position: fixed;
            }}
        div[data-testid="stStatusWidget"] {{
            visibility: hidden; 
            height: 0%; 
            position: fixed;
            }}
    
        #MainMenu {{
        visibility: hidden; 
        height: 0%;
        }}
        
        header {{
            visibility: hidden; 
            height:
                0%;
            }}
            
        footer {{
            visibility: hidden; 
            height: 0%;
            }}
        
        div[data-testid="stSpinner"] {{
            color: #000000;
            background-color: #F0F0F0; 
            padding: 10px; 
            border-radius: 5px;
            }}
        
        a[href="#responsive-table"] {{
            visibility: hidden; 
            height: 0%;
            }}
        
        a[href^="#"] {{
            /* Estilos para todos los elementos <a> con href que comienza con "#" */
            visibility: hidden; 
            height: 0%;
            overflow-y: hidden;
        }}

        div[class="table-scroll"] {{
            background-color: #a6c53b;
            visibility: hidden;
            overflow-x: hidden;
            }}
            
        button[data-testid="StyledFullScreenButton"] {{
            visibility: hidden; 
            height: 0%;
        }}
        
        /* Botón Filtrar - Azul */
        .stButton button[kind="primary"] {{
                background-color: #86BC25;
                font-weight: bold;
                width: 100%;
                border: 2px solid #86BC25;
                color: white;
            }}
        
        .stButton button[kind="primary"]:hover {{
                background-color: #6B9A1F;
                font-weight: bold;
                width: 100%;
                border: 2px solid #6B9A1F;
                color: white;
        }}
        
        .stButton button[kind="primary"]:active {{
            background-color: #FFF;
                    color: #86BC25;
            border: 2px solid #FFF;
            outline: none;
        }}
        
        /* Botón Resetear - Morado */
        .stButton button:not([kind="primary"]) {{
                background-color: #C2DA2E;
                font-weight: bold;
                width: 100%;
                border: 2px solid #C2DA2E;
                color: white;
            }}
        
        .stButton button:not([kind="primary"]):hover {{
                background-color: #9BB825;
                font-weight: bold;
                width: 100%;
                border: 2px solid #9BB825;
                color: white;
        }}
        
        .stButton button:not([kind="primary"]):active {{
            background-color: #FFF;
            color: #C2DA2E;
            border: 2px solid #FFF;
            outline: none;
        }}
        
        /* Botón de descarga - Verde */
        .stLinkButton button {{
            background-color: #86BC25;
            font-weight: bold;
            width: 100%;
            border: 2px solid #86BC25;
            color: white;
        }}
        
        .stLinkButton button:hover {{
            background-color: #86BC25;
            font-weight: bold;
            width: 100%;
            border: 2px solid #86BC25;
            color: white;
        }}
        
        .stLinkButton button:active {{
            background-color: #FFF;
            color: #86BC25;
            border: 2px solid #FFF;
            outline: none;
        }}

        [data-testid="stMultiSelect"] {{
            border: 5px solid #F0F0F0;
            background-color: #F0F0F0;
            border-radius: 5px;
            padding: 5px; 
        }}
        li[role="option"] > div {{
            font-size: {letra_options};
        }}
        div[data-testid="stMultiSelect"] div[data-baseweb="select"] span {{
            font-size: {letra_options};
        }}
        
        [data-baseweb="select"] > div {{
            background-color: #fff;
        }}
        
        [data-testid="stTextInput"] {{
            border: 5px solid #F0F0F0;
            background-color: #F0F0F0;
            border-radius: 5px;
            padding: 5px;
            font-size: {letra_options};
        }}
    
    
        [data-testid="stSelectbox"] {{
            border: 5px solid #F0F0F0;
            background-color: #F0F0F0;
            border-radius: 5px;
            padding: 5px;  
        }}
        
        button[data-testid="StyledFullScreenButton"] {{
            visibility: hidden; 
            height: 0%;
            
        }}

        [data-testid="stNumberInput"] {{
            border: 5px solid #F0F0F0;
            background-color: #F0F0F0;
            border-radius: 5px;
            padding: 5px;
            font-size: {letra_options};
        }}
        
        [data-baseweb="input"] > div {{
            background-color: #fff;
        }}
        
        div[data-testid="stNumberInput-StepUp"]:hover {{
            background-color: #A16CFF;
        }}
        
        label[data-testid="stWidgetLabel"] p {{
            font-size: {letra_titulo};
            font-weight: bold;
            color: #3C3840;
            font-family: 'Aptos Narrow';
        }}
        
        span[data-baseweb="tag"] {{
          background-color: #5F59EB;
        }}
        
        [data-testid="stDateInput"] {{
            border: 5px solid #F0F0F0;
            background-color: #F0F0F0;
            border-radius: 5px;
            padding: 5px; 
        }}
            
        .stDownloadButton button {{
            background-color: #DAE8D8;
            font-weight: bold;
            width: 100%;
            border: 2px solid #DAE8D8;
            color: black;
        }}
        
        .stDownloadButton button:hover {{
            background-color: #DAE8D8;
            color: black;
            border: #DAE8D8;
        }}        

        [data-testid="stNumberInput-Input"]::placeholder {{
            font-size: 8px;
        }}
        
        [data-testid="stTextInput-Input"] {{
            font-size: {letra_options};
        }}


        .stLinkButton button,
        .stLinkButton a {{
            background-color: #A16CFF;
            font-weight: bold;
            width: 100%;
            border: 2px solid #A16CFF;
            color: white;
            transition: background-color 0.2s ease;
        }}
        
        .stLinkButton button:hover,
        .stLinkButton a:hover {{
            background-color: #9BB825;
            border-color: #7F4BFF;
        }}
        
        .stLinkButton button:active,
        .stLinkButton a:active {{
            background-color: #FFF;
            color: #C2DA2E;
            border-color: #FFF;
            outline: none;
        }}
        
        /* Estado deshabilitado */
        .stLinkButton button:disabled,
        .stLinkButton a[disabled] {{
            background-color: #cccccc !important;
            color: #666666 !important;
            border-color: #cccccc !important;
            cursor: not-allowed !important;
            opacity: 0.6;
        }}
        
        .stLinkButton button:disabled:hover,
        .stLinkButton a[disabled]:hover {{
            background-color: #cccccc !important;
            border-color: #cccccc !important;
        }}


        </style>
        """,
        unsafe_allow_html=True
    )

# streamlit run D:\Dropbox\Empresa\Urbex\Clientes\Deloitte\APP\app.py
# Configuración de la página
st.set_page_config(
    page_title="Mapa de Lotes - Deloitte",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Aplicar estilos
style()


def main():
    
    # Variables de estado inicial
    formato = {
        'data_lotes_busqueda': pd.DataFrame(),
        'geojson_data_busqueda_default': None,
        'zoom_start_data_busqueda_default': 10,
        'latitud_busqueda_default': 4.6097, 
        'longitud_busqueda_default': -74.0817,
        'search_count_busqueda_default': 0,
        'reporte_busqueda_default': False,
        'first_time_load': 0,
        'data': pd.DataFrame(),
        'geojson': None
    }

    # Inicializar variables de estado
    for key, value in formato.items():
        if key not in st.session_state: 
            st.session_state[key] = value

    # Logo de Deloitte en la parte superior derecha
    col_logo, col_spacer = st.columns([0.8, 0.2])
    with col_logo:
        st.markdown("")
    with col_spacer:
        st.markdown("""
        <div style="background-color: #000000; padding: 10px; border-radius: 5px; display: inline-block;">
            <img src="https://www.deloitte.com/content/dam/assets-shared/logos/svg/a-d/deloitte.svg" width="150" style="background-color: #000000;">
        </div>
        """, unsafe_allow_html=True)
    
    # Botón de descarga Excel
    col_excel1, col_excel2, col_excel3 = st.columns([0.4, 0.2, 0.4])
    with col_excel2:
        if st.button("Descargar Excel", use_container_width=True, type="primary"):
            if not st.session_state.data.empty:
                with st.spinner("Generando archivo Excel..."):
                    try:
                        # Preparar datos para exportar
                        dataexport = st.session_state.data.copy()
                        
                        # Preparar datos específicos para Excel
                        dataexport = prepare_excel_data(dataexport)
                        
                        # Convertir columnas de fecha a string
                        dataexport = convert_date_columns_to_string(dataexport)
                        
                        # Subir a DigitalOcean Spaces
                        url = upload_excel_to_spaces(dataexport, '_temp')
                        
                        st.success("✅ Archivo Excel generado exitosamente!")
                        st.link_button('Haz clic aquí para descargar', url, disabled=False)
                        
                    except Exception as e:
                        st.error(f"❌ Error al generar Excel: {str(e)}")
            else:
                st.warning("⚠️ No hay datos para descargar. Aplique filtros primero.")
    
    st.markdown("---")

    # Definición de filtros disponibles
    FILTROS = [
        {'nombre': 'RFPP Cuenca alta del río Bogotá', 'variable': 'rfpp_cuenca_alta_del_rio_bogota'},
        {'nombre': 'Zona de manejo y preservación ambiental', 'variable': 'zona_de_manejo_y_preservacion_ambiental'},
        {'nombre': 'Ronda Hidráulica', 'variable': 'ronda_hidraulica'},
        {'nombre': 'Cuerpo de Agua', 'variable': 'cuerpo_de_agua'},
        {'nombre': 'Amenaza de inundación por desbordamiento', 'variable': 'amenaza_de_inundacion_por_desbordamiento'},
        {'nombre': 'Amenaza por encharcamiento', 'variable': 'amenaza_por_encharcamiento'},
        {'nombre': 'Amenaza por movimiento en masa en centros poblados', 'variable': 'amenaza_por_movimiento_en_masa_en_centros_poblados'},
        {'nombre': 'Amenaza por movimiento en masa en suelo rural', 'variable': 'amenaza_por_movimiento_en_masa_en_suelo_rural'},
        {'nombre': 'Estructura Ecológica Principal', 'variable': 'estructura_ecologica_principal'},
        {'nombre': 'Área afectada por incendio forestal', 'variable': 'area_afectada_por_incendio_forestal'},
        {'nombre': 'Áreas con condición de amenaza de incendios forestales en suelo rural', 'variable': 'areas_con_condicion_de_amenaza_de_incendios_forestales_en_suelo_rural'},
        {'nombre': 'Sistema Distrital de Áreas Protegidas', 'variable': 'sistema_distrital_de_areas_protegidas'},
        {'nombre': 'Suelo Reserva', 'variable': 'suelo_reserva'},
        {'nombre': 'Zonificación de la Reserva Thomas Van Der Hammen', 'variable': 'zonificacion_de_la_reserva_thomas_van_der_hammen'},
        {'nombre': 'Zonificación Reserva Protectora Bosque Oriental de Bogotá', 'variable': 'zonificacion_reserva_protectora_bosque_oriental_de_bogota'}
    ]

    # Panel de filtros en el sidebar
    with st.sidebar:
        # Botones de acción superiores (al inicio)
        col1_top, col2_top = st.columns(2)
        
        with col1_top:
            resetear_top = st.button("Resetear", use_container_width=True, key="resetear_top")
            if resetear_top:
                # Resetear variables de estado
                variable_reset = formato.copy()
                for key, value in variable_reset.items():
                    st.session_state[key] = value
                st.rerun()
        
        with col2_top:
            buscar_top = st.button("Filtrar", use_container_width=True, type="primary", key="filtrar_top")
        
        st.markdown("---")
        
        # Filtros principales
        st.subheader("Filtros Principales")
        
        expansion = st.selectbox(
            "Expansión",
            options=["Todos", "Sí", "No"],
            index=0
        )
        
        rural = st.selectbox(
            "Rural",
            options=["Todos", "Sí", "No"],
            index=0
        )
        
        st.markdown("---")
        
        # Filtros de área del lote
        st.subheader("Filtros de Área del Lote")
        
        col_area1, col_area2 = st.columns(2)
        
        with col_area1:
            areaminlote = st.number_input(
                "Área mínima (m²)",
                min_value=10000,
                value=10000,
                step=1000,
                help="Área mínima del lote en metros cuadrados"
            )
        
        with col_area2:
            areamaxlote = st.number_input(
                "Área máxima (m²)",
                min_value=0,
                value=None,
                step=1000,
                help="Área máxima del lote en metros cuadrados (opcional)"
            )
        
        st.markdown("---")
        
        # Filtros específicos
        st.subheader("Filtros Específicos")
        
        # Crear diccionario para almacenar los filtros
        filtros_seleccionados = {}
        
        # Filtros de tipo selectbox
        for filtro in FILTROS:
            filtros_seleccionados[filtro['variable']] = st.selectbox(
                filtro['nombre'],
                options=["Todos", "Sí", "No"],
                index=0,
                key=f"select_{filtro['variable']}"
            )
        
        st.markdown("---")
        
        # Filtros de porcentaje (rango)
        st.subheader("Filtros de Porcentaje")
        
        porcentaje_filtros = {}
        for filtro in FILTROS:
            st.write(f"**{filtro['nombre']}**")
            col1, col2 = st.columns(2)
            
            with col1:
                min_val = st.number_input(
                    "Mínimo (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=0.0,
                    step=0.1,
                    key=f"min_{filtro['variable']}"
                )
            
            with col2:
                max_val = st.number_input(
                    "Máximo (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=100.0,
                    step=0.1,
                    key=f"max_{filtro['variable']}"
                )
            
            porcentaje_filtros[f"porcentaje_area_{filtro['variable']}"] = {
                "min": min_val if min_val > 0 else None,
                "max": max_val if max_val < 100 else None
            }
        
        st.markdown("---")
        
        # Botones de acción inferiores
        col1_bottom, col2_bottom = st.columns(2)
        
        with col1_bottom:
            resetear_bottom = st.button("Resetear", use_container_width=True, key="resetear_bottom")
            if resetear_bottom:
                # Resetear variables de estado
                variable_reset = formato.copy()
                for key, value in variable_reset.items():
                    st.session_state[key] = value
                st.rerun()
        
        with col2_bottom:
            buscar_bottom = st.button("Filtrar", use_container_width=True, type="primary", key="filtrar_bottom")
        
        # Determinar si se presionó cualquier botón de filtrar
        buscar = buscar_top or buscar_bottom

    # Área principal del mapa
    col1, col2, col3 = st.columns([1, 10,1])

    with col2:
        # Mapa ocupa toda la visual del panel derecho
        
        # Crear placeholder para el loader
        loader_placeholder = st.empty()
        
        # Cargar datos iniciales si es la primera vez
        if st.session_state.first_time_load == 0:
            # Mostrar loader personalizado
            with loader_placeholder.container():
                st.markdown("""
                <div style="
                    position: fixed;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    background-color: rgba(255, 255, 255, 0.8);
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    z-index: 9999;
                    flex-direction: column;
                ">
                    <div style="
                        background-color: white;
                        padding: 30px;
                        border-radius: 10px;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                        text-align: center;
                    ">
                        <div style="font-size: 24px; margin-bottom: 20px;">🔄</div>
                        <div style="font-size: 18px; font-weight: bold; color: #0066CC;">Cargando datos iniciales...</div>
                        <div style="margin-top: 15px;">
                            <div style="
                                width: 40px;
                                height: 40px;
                                border: 4px solid #f3f3f3;
                                border-top: 4px solid #0066CC;
                                border-radius: 50%;
                                animation: spin 1s linear infinite;
                                margin: 0 auto;
                            "></div>
                        </div>
                    </div>
                </div>
                <style>
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
                </style>
                """, unsafe_allow_html=True)
            
            st.session_state.data = getdatalotes(inputvar={})
            st.session_state.first_time_load = 1
            loader_placeholder.empty()
        
        # Si se presiona el botón Filtrar, aplicar filtros
        if buscar:
            # Mostrar loader para filtrado
            with loader_placeholder.container():
                st.markdown("""
                <div style="
                    position: fixed;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    background-color: rgba(255, 255, 255, 0.8);
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    z-index: 9999;
                    flex-direction: column;
                ">
                    <div style="
                        background-color: white;
                        padding: 30px;
                        border-radius: 10px;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                        text-align: center;
                    ">
                        <div style="font-size: 24px; margin-bottom: 20px;">🔍</div>
                        <div style="font-size: 18px; font-weight: bold; color: #0066CC;">Aplicando filtros...</div>
                        <div style="margin-top: 15px;">
                            <div style="
                                width: 40px;
                                height: 40px;
                                border: 4px solid #f3f3f3;
                                border-top: 4px solid #0066CC;
                                border-radius: 50%;
                                animation: spin 1s linear infinite;
                                margin: 0 auto;
                            "></div>
                        </div>
                    </div>
                </div>
                <style>
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
                </style>
                """, unsafe_allow_html=True)
            
            # Diccionario de conversión de texto a número
            conversion_map = {"Sí": 1, "No": 0, "Todos": "Todos"}
            
            # Construir el payload para la API basado en los filtros
            input_data = {
                "expansion": conversion_map.get(expansion, expansion),
                "rural": conversion_map.get(rural, rural),
            }
            
            # Agregar filtros específicos
            for filtro in FILTROS:
                valor_seleccionado = filtros_seleccionados[filtro['variable']]
                input_data[filtro['variable']] = conversion_map.get(valor_seleccionado, valor_seleccionado)
            
            # Agregar filtros de porcentaje
            input_data.update(porcentaje_filtros)
            
            # Obtener datos filtrados de la API
            st.session_state.data = getdatalotes(inputvar=input_data)
            loader_placeholder.empty()
        
        # Aplicar filtros de área del lote localmente
        data_filtrada = st.session_state.data.copy()
        
        if not data_filtrada.empty and 'areapolygon' in data_filtrada.columns:
            # Filtro de área mínima
            data_filtrada = data_filtrada[data_filtrada['areapolygon'] >= areaminlote]
            
            # Filtro de área máxima (solo si se especifica un valor)
            if areamaxlote is not None and areamaxlote > 0:
                data_filtrada = data_filtrada[data_filtrada['areapolygon'] <= areamaxlote]
        
        # Crear placeholder para el mapa
        map_placeholder = st.empty()
        
        # Mostrar spinner mientras se procesa el mapa
        with map_placeholder.container():
            st.markdown("""
            <div style="
                position: relative;
                width: 100%;
                height: 700px;
                background-color: #f8f9fa;
                border-radius: 10px;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                border: 2px dashed #dee2e6;
            ">
                <div style="
                    width: 50px;
                    height: 50px;
                    border: 5px solid #f3f3f3;
                    border-top: 5px solid #86BC25;
                    border-radius: 50%;
                    animation: spin 1s linear infinite;
                    margin-bottom: 20px;
                "></div>
                <div style="
                    color: #86BC25;
                    font-size: 18px;
                    font-weight: bold;
                    text-align: center;
                ">
                    🗺️ Renderizando mapa...
                </div>
                <div style="
                    color: #6c757d;
                    font-size: 14px;
                    text-align: center;
                    margin-top: 10px;
                ">
                    Procesando datos geográficos
                </div>
            </div>
            
            <style>
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            </style>
            """, unsafe_allow_html=True)
        
        # Procesar datos filtrados para el mapa
        st.session_state.geojson = data2geopandas(data_filtrada)
        
        # Crear mapa
        m = folium.Map(
            location=[st.session_state.latitud_busqueda_default, st.session_state.longitud_busqueda_default], 
            zoom_start=st.session_state.zoom_start_data_busqueda_default,
            tiles="cartodbpositron"
        )
        
        # Agregar polígonos al mapa si hay datos
        if st.session_state.geojson and st.session_state.geojson != []:
            popup = folium.GeoJsonPopup(
                fields=["popup"],
                aliases=[""],
                localize=True,
                labels=True,
            )
            folium.GeoJson(st.session_state.geojson, style_function=style_function_geojson, popup=popup).add_to(m)
            
            # Agregar leyenda al mapa
            legend_html = '''
            <div id="map-legend" style="position: fixed; top: 10px; left: 10px; background: rgba(255,255,255,0.9); padding: 10px; font-family: Arial, sans-serif; border: 1px solid #ccc; border-radius: 4px; z-index: 999; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                <div style="font-weight: bold; margin-bottom: 8px; color: #333;">Leyenda</div>
                <div style="display: flex; align-items: center; margin-bottom: 5px;">
                    <span style="display: inline-block; width: 20px; height: 20px; background-color: #86BC25; margin-right: 8px; border: 1px solid #333;"></span>
                    <span style="font-size: 12px;">Lotes sin transacciones</span>
                </div>
                <div style="display: flex; align-items: center; margin-bottom: 5px;">
                    <span style="display: inline-block; width: 20px; height: 20px; background-color: #2E7D32; margin-right: 8px; border: 1px solid #333;"></span>
                    <span style="font-size: 12px;">Lotes con transacciones</span>
                </div>
            </div>
            '''
            m.get_root().html.add_child(folium.Element(legend_html))
        else:
            st.info("Seleccione los filtros y haga clic en 'Filtrar' para visualizar los lotes.")

        # Mostrar el mapa (reemplaza el spinner)
        map_placeholder.empty()
        folium_static(m, width=1600, height=700)
     
    # Mostrar estadísticas si hay datos
    if not st.session_state.data.empty:
        # CSS para las tarjetas de estadísticas
        st.markdown("""
        <style>
        .stats-card {
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border: 1px solid #e0e0e0;
            text-align: center;
            margin: 10px 0;
        }
        .stats-icon {
            width: 50px;
            height: 50px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 15px;
            font-size: 24px;
            border: 2px solid;
        }
        .stats-value {
            font-size: 28px;
            font-weight: bold;
            color: #333;
            margin: 10px 0;
        }
        .stats-label {
            font-size: 14px;
            color: #666;
            margin: 0;
        }
        .icon-blue { background-color: #E3F2FD; border-color: #2196F3; color: #2196F3; }
        .icon-green { background-color: #E8F5E8; border-color: #4CAF50; color: #4CAF50; }
        .icon-purple { background-color: #F3E5F5; border-color: #9C27B0; color: #9C27B0; }
        .icon-orange { background-color: #FFF3E0; border-color: #FF9800; color: #FF9800; }
        .icon-red { background-color: #FFEBEE; border-color: #F44336; color: #F44336; }
        .icon-teal { background-color: #E0F2F1; border-color: #009688; color: #009688; }
        </style>
        """, unsafe_allow_html=True)
        
        # Crear tarjetas de estadísticas en grid 3x3
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Total de Lotes
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-icon icon-blue">📊</div>
                <div class="stats-value">{len(st.session_state.data):,}</div>
                <div class="stats-label">Total de Lotes</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Área Mínima
            area_min = st.session_state.data['areapolygon'].min()
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-icon icon-green">📏</div>
                <div class="stats-value">{area_min:,.0f}</div>
                <div class="stats-label">Área Mínima (m²)</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Área Máxima
            area_max = st.session_state.data['areapolygon'].max()
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-icon icon-green">📏</div>
                <div class="stats-value">{area_max:,.0f}</div>
                <div class="stats-label">Área Máxima (m²)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            # Área Promedio
            area_promedio = st.session_state.data['areapolygon'].mean()
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-icon icon-purple">📊</div>
                <div class="stats-value">{area_promedio:,.0f}</div>
                <div class="stats-label">Área Promedio (m²)</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Lotes con Expansión
            expansion_count = st.session_state.data['expansion'].sum() if 'expansion' in st.session_state.data.columns else 0
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-icon icon-orange">🏗️</div>
                <div class="stats-value">{expansion_count:,}</div>
                <div class="stats-label">Lotes con Expansión</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Lotes Rurales
            rural_count = st.session_state.data['rural'].sum() if 'rural' in st.session_state.data.columns else 0
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-icon icon-teal">🌾</div>
                <div class="stats-value">{rural_count:,}</div>
                <div class="stats-label">Lotes Rurales</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            # Conteo de predios con cuantía > 0
            cuantia_count = (st.session_state.data['cuantia'] > 0).sum() if 'cuantia' in st.session_state.data.columns else 0
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-icon icon-red">💰</div>
                <div class="stats-value">{cuantia_count:,}</div>
                <div class="stats-label">Predios con Cuantía</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Mediana de Cuantía
            if 'cuantia' in st.session_state.data.columns:
                cuantia_mediana = st.session_state.data['cuantia'].median()
                if pd.notna(cuantia_mediana):
                    st.markdown(f"""
                    <div class="stats-card">
                        <div class="stats-icon icon-red">💰</div>
                        <div class="stats-value">${cuantia_mediana:,.0f}</div>
                        <div class="stats-label">Mediana Cuantía</div>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Mediana de Cuantía por m²
            if 'cuantiamt2' in st.session_state.data.columns:
                cuantiamt2_mediana = st.session_state.data['cuantiamt2'].median()
                if pd.notna(cuantiamt2_mediana):
                    st.markdown(f"""
                    <div class="stats-card">
                        <div class="stats-icon icon-orange">📐</div>
                        <div class="stats-value">${cuantiamt2_mediana:,.0f}</div>
                        <div class="stats-label">Mediana Cuantía/m²</div>
                    </div>
                    """, unsafe_allow_html=True)
        

    
@st.cache_data(show_spinner=False)
def getdatalotes(inputvar={}):
    """Obtener datos de lotes de la API"""
    response = requests.post("https://api.urbex.com.co/deloitteLotes", json=inputvar)
    try:
        #r = response.json()
        #return r['datageometry']
        
        r = response.json()
        r = pd.DataFrame(r['datageometry'])
        
        # Calcular cuantía por metro cuadrado
        if not r.empty and 'cuantia' in r.columns and 'areapolygon' in r.columns:
            # Filtrar registros con cuantía > 0 y área > 0
            mask = (r['cuantia'] > 0) & (r['areapolygon'] > 0)
            r.loc[mask, 'cuantiamt2'] = r.loc[mask, 'cuantia'] / r.loc[mask, 'areapolygon']
            # Para registros que no cumplen la condición, asignar NaN
            r.loc[~mask, 'cuantiamt2'] = None
        
        return r
    except:
        return []

@st.cache_data(show_spinner=False)
def data2geopandas(data):
    
    geojson = pd.DataFrame().to_json()
    if 'wkt' in data: 
        data = data[data['wkt'].notnull()]
        
        
    if not data.empty:
        data['geometry'] = gpd.GeoSeries.from_wkt(data['wkt'])
        data             = gpd.GeoDataFrame(data, geometry='geometry')
        # Asignar color según cuantía
        data['color'] = '#86BC25'  # Verde claro para lotes sin transacciones
        if 'cuantia' in data.columns:
            data.loc[data['cuantia'] > 0, 'color'] = '#2E7D32'  # Verde oscuro para predios con transacciones
        data['popup']    = None
        data.index       = range(len(data))
        
        for idd,items in data.iterrows():
            
            buildinfinfo = ""

            # Barrio catastral (scacodigo)
            try:    
                buildinfinfo += f"""<b> Barrio Catastral:</b> {items['scacodigo']}<br>""" if isinstance(items['scacodigo'],str) and items['scacodigo'] != '' else ''
            except: pass
            
            # Área del polígono
            try:    
                buildinfinfo += f"""<b> Área del Polígono:</b> {items['areapolygon']:,.0f} m²<br>""" if isinstance(items['areapolygon'],(float,int)) and items['areapolygon'] > 0 else ''
            except: pass
            
            # Cuantía
            try:    
                if isinstance(items['cuantia'],(float,int)) and items['cuantia'] > 0:
                    buildinfinfo += f"""<b> Cuantía:</b> ${items['cuantia']:,.0f}<br>"""
            except: pass
            
            # Cuantía por metro cuadrado
            try:    
                if isinstance(items['cuantiamt2'],(float,int)) and items['cuantiamt2'] > 0:
                    buildinfinfo += f"""<b> Cuantía/m²:</b> ${items['cuantiamt2']:,.0f}<br>"""
            except: pass
            
            # Avalúo catastral
            try:    
                buildinfinfo += f"""<b> Avalúo Catastral:</b> ${items['avaluo_catastral']:,.0f}<br>""" if isinstance(items['avaluo_catastral'],(float,int)) and items['avaluo_catastral'] > 0 else ''
            except: pass
            
            # Impuesto predial
            try:    
                buildinfinfo += f"""<b> Impuesto Predial:</b> ${items['impuesto_predial']:,.0f}<br>""" if isinstance(items['impuesto_predial'],(float,int)) and items['impuesto_predial'] > 0 else ''
            except: pass
            
            # Localidad
            try:    
                buildinfinfo += f"""<b> Localidad:</b> {items['localidad']}<br>""" if isinstance(items['localidad'],str) and items['localidad'] != '' else ''
            except: pass
            
            # URL del PDF del SINUPOT
            try:    
                if isinstance(items['url'],str) and items['url'] != '':
                    buildinfinfo += f"""<br><a href="{items['url']}" target="_blank" style="color: #036270; text-decoration: none; font-weight: bold;">📄 Ver PDF SINUPOT</a><br>"""
            except: pass
            
            # URL Predial
            try:    
                if isinstance(items['urlpredial'],str) and items['urlpredial'] != '':
                    buildinfinfo += f"""<a href="{items['urlpredial']}" target="_blank" style="color: #036270; text-decoration: none; font-weight: bold;">📋 Ver PDF Predial</a><br>"""
            except: pass
            
            # URL SNR
            try:    
                if isinstance(items['urlsnr'],str) and items['urlsnr'] != '':
                    buildinfinfo += f"""<a href="{items['urlsnr']}" target="_blank" style="color: #036270; text-decoration: none; font-weight: bold;">🏛️ Ver PDF SNR</a><br>"""
            except: pass    
            # <a href="{urllink}" target="_blank" style="color: black; text-decoration: none;">
            popup_content =  f'''
            <!DOCTYPE html>
            <html>
                <body>
                    <div id="popupContent" style="cursor:pointer; display: flex; flex-direction: column; flex: 1;width:200px;font-size: 12px;">
                    {buildinfinfo}
                    </div>
                </body>
            </html>
            '''
            data.loc[idd,'popup'] = popup_content
            
        geojson = data.to_json()

    return geojson

def uploadparquet_S3(data, folder, nombre):
    """Función para subir archivos parquet a S3"""
    # Credenciales de AWS
    ACCESS_KEY  = os.getenv("ACCESS_KEY_S3")
    SECRET_KEY  = os.getenv("SECRET_KEY_S3")
    REGION      = os.getenv("REGION_S3")
    BUCKET_NAME = os.getenv("BUCKET_NAME_S3")
     
    # Guardar parquet localmente (temporal)
    user_path = os.path.expanduser("~") 
    subfolder = folder.split('/')[0].strip() 
    filepath  = os.path.join(user_path, "Downloads", subfolder, f"{nombre}.parquet") 
    data.to_parquet(filepath, engine="pyarrow", compression="snappy") 
    filename  = f"{folder}/{nombre}.parquet" 
 
    # Cliente S3 de AWS (sin endpoint_url personalizado)
    session = boto3.session.Session() 
    client  = session.client('s3', 
                            region_name=REGION,
                            aws_access_key_id=ACCESS_KEY, 
                            aws_secret_access_key=SECRET_KEY) 
 
    # Subir archivo a S3
    with open(filepath, 'rb') as f: 
        client.upload_fileobj(f, BUCKET_NAME, filename, 
                             ExtraArgs={'ContentType': 'application/x-parquet', 
                                       'ACL': 'private'}) 
    
    # URL del archivo en S3
    result = {
        'filename': filename,
        'url': f'https://{BUCKET_NAME}.s3.{REGION}.amazonaws.com/{filename}'
    } 
 
    # Limpiar archivo temporal
    if os.path.exists(filepath): 
        os.remove(filepath) 
         
    return result

def upload_excel_to_spaces(data, folder):
    """Función para subir archivos Excel a DigitalOcean Spaces"""
    ACCESS_KEY  = os.getenv("ACCESS_KEY_iconos")
    SECRET_KEY  = os.getenv("SECRET_KEY_iconos") 
    REGION      = os.getenv("REGION_iconos")
    BUCKET_NAME = os.getenv("BUCKET_NAME_iconos")

    # Crear archivo temporal Excel
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as temp_excel:
        temp_excel_path = temp_excel.name
        data.to_excel(temp_excel_path, index=False)
    
    # Configurar cliente S3 para DigitalOcean Spaces
    session = boto3.session.Session()
    client  = session.client('s3',
                              region_name=REGION,
                              endpoint_url=f'https://{REGION}.digitaloceanspaces.com',
                              aws_access_key_id=ACCESS_KEY,
                              aws_secret_access_key=SECRET_KEY)
    
    # Generar nombre único para el archivo
    random_filename = f"{uuid.uuid4()}.xlsx"
    filename        = f"{folder}/{random_filename}"
    
    # Configurar fecha de expiración (2 días)
    from datetime import timedelta
    expiration_date = datetime.utcnow() + timedelta(days=2)
    
    # Subir archivo a DigitalOcean Spaces
    with open(temp_excel_path, 'rb') as f:
        client.upload_fileobj(
            f,
            BUCKET_NAME,
            filename,
            ExtraArgs={
                'ContentType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                'ACL': 'public-read',
                'Expires': expiration_date
            }
        )
    
    # Limpiar archivo temporal
    if os.path.exists(temp_excel_path):
        os.remove(temp_excel_path)

    # Retornar URL pública del archivo
    return f'https://{BUCKET_NAME}.{REGION}.digitaloceanspaces.com/{filename}'

def convert_date_columns_to_string(data):
    """Convertir columnas de fecha a formato string yyyy-mm-dd"""
    data_copy = data.copy()
    
    # Identificar columnas de fecha
    date_columns = []
    for col in data_copy.columns:
        if data_copy[col].dtype == 'datetime64[ns]' or 'datetime' in str(data_copy[col].dtype):
            date_columns.append(col)
    
    # Convertir columnas de fecha a string con formato yyyy-mm-dd
    for col in date_columns:
        try:
            data_copy[col] = pd.to_datetime(data_copy[col]).dt.strftime('%Y-%m-%d')
        except:
            # Si hay error, mantener la columna como está
            pass
    
    return data_copy

def prepare_excel_data(data):
    """Preparar datos para exportar a Excel con nombres de columnas correctos"""
    # Crear copia de los datos
    excel_data = data.copy()
    
    # Diccionario de mapeo de columnas (nombre_original: nombre_excel)
    column_mapping = {
        'prenbarrio': 'Barrio catastral',
        'prechip': 'Chip',
        'precedcata': 'Cedula catastral',
        'predirecc': 'Direccion',
        'precdestin': 'Destino economico',
        'latitud': 'Latitud',
        'longitud': 'Longitud',
        'areapolygon': 'Area del poligono',
        'areatotalconst': 'Area total construida',
        'areatotalterreno': 'Area total del terreno',
        'porcentaje_1': 'Porcentaje area construida sobre area del poligono',
        'perimetro_urbano': 'Perimetro urbano',
        'area_rural': 'Area rural',
        'porcentaje_area_rural': 'Porcentaje area rural',
        'rfpp_cuenca_alta_del_rio_bogota': 'RFPP Cuenca alta del rio Bogota',
        'area_rfpp_cuenca_alta_del_rio_bogota': 'Area RFPP Cuenca alta del rio Bogota',
        'porcentaje_area_rfpp_cuenca_alta_del_rio_bogota': 'Porcentaje area RFPP Cuenca alta del rio Bogota',
        'zona_de_manejo_y_preservacion_ambiental': 'Zona de manejo y preservacion ambiental',
        'porcentaje_area_zona_de_manejo_y_preservacion_ambiental': 'Porcentaje area zona de manejo y preservacion ambiental',
        'ronda_hidraulica': 'Ronda hidraulica',
        'porcentaje_area_ronda_hidraulica': 'Porcentaje area ronda hidraulica',
        'cuerpo_de_agua': 'Cuerpo de agua',
        'porcentaje_area_cuerpo_de_agua': 'Porcentaje area cuerpo de agua',
        'amenaza_de_inundacion_por_desbordamiento': 'Amenaza de inundacion por desbordamiento',
        'porcentaje_area_amenaza_de_inundacion_por_desbordamiento': 'Porcentaje area amenaza de inundacion por desbordamiento',
        'amenaza_por_encharcamiento': 'Amenaza por encharcamiento',
        'porcentaje_area_amenaza_por_encharcamiento': 'Porcentaje area amenaza por encharcamiento',
        'amenaza_por_movimiento_en_masa_en_centros_poblados': 'Amenaza por movimiento en masa en centros poblados',
        'porcentaje_area_amenaza_por_movimiento_en_masa_en_centros_poblados': 'Porcentaje area amenaza por movimiento en masa en centros poblados',
        'amenaza_por_movimiento_en_masa_en_suelo_rural': 'Amenaza por movimiento en masa en suelo rural',
        'porcentaje_area_amenaza_por_movimiento_en_masa_en_suelo_rural': 'Porcentaje area amenaza por movimiento en masa en suelo rural',
        'estructura_ecologica_principal': 'Estructura ecologica principal',
        'porcentaje_area_estructura_ecologica_principal': 'Porcentaje area estructura ecologica principal',
        'area_afectada_por_incendio_forestal': 'Area afectada por incendio forestal',
        'porcentaje_area_area_afectada_por_incendio_forestal': 'Porcentaje area area afectada por incendio forestal',
        'areas_con_condicion_de_amenaza_de_incendios_forestales_en_suelo_rural': 'Areas con condicion de amenaza de incendios forestales en suelo rural',
        'porcentaje_area_areas_con_condicion_de_amenaza_de_incendios_forestales_en_suelo_rural': 'Porcentaje area areas con condicion de amenaza de incendios forestales en suelo rural',
        'sistema_distrital_de_areas_protegidas': 'Sistema distrital de areas protegidas',
        'porcentaje_area_sistema_distrital_de_areas_protegidas': 'Porcentaje area sistema distrital de areas protegidas',
        'suelo_reserva': 'Suelo reserva',
        'porcentaje_area_suelo_reserva': 'Porcentaje area suelo reserva',
        'zonificacion_de_la_reserva_thomas_van_der_hammen': 'Zonificacion de la reserva Thomas Van Der Hammen',
        'porcentaje_area_zonificacion_de_la_reserva_thomas_van_der_hammen': 'Porcentaje area zonificacion de la reserva Thomas Van Der Hammen',
        'zonificacion_reserva_protectora_bosque_oriental_de_bogota': 'Zonificacion reserva protectora bosque oriental de Bogota',
        'porcentaje_area_zonificacion_reserva_protectora_bosque_oriental_de_bogota': 'Porcentaje area zonificacion reserva protectora bosque oriental de Bogota',
        'matriculainmobiliaria': 'Matricula inmobiliaria',
        'avaluo_catastral': 'Avaluo catastral',
        'impuesto_predial': 'Impuesto predial',
        'impuesto_ajustado': 'Impuesto ajustado',
        'expansion': 'Suelo de expansion',
        'url': 'Url sinupot',
        'urlpredial': 'Url predial',
        'urlsnr': 'Url transaccion',
        'localidad': 'Localidad',
        'rural': 'Uso rural',
        'fecha_documento_publico': 'Fecha escritura',
        'oficina': 'Circulo notarial',
        'entidad': 'Notaria',
        'cuantia': 'Valor transaccion',
        'cuantiamt2': 'Valor transaccion por mt2'
    }
    
    # Columnas que NO van en el Excel
    columns_to_exclude = [
        'barmanpre', 'preaterre', 'preaconst', 'prevetustz', 'precuso', 'preauso',
        'porcentaje_2', 'oficina2code', 'wkt', 'geometry'
    ]
    
    # Eliminar columnas que no van en el Excel
    for col in columns_to_exclude:
        if col in excel_data.columns:
            excel_data = excel_data.drop(columns=[col])
    
    # Renombrar columnas según el mapeo
    excel_data = excel_data.rename(columns=column_mapping)
    
    return excel_data

def style_function_color(feature):
    return {
        'fillColor': '#828DEE',
        'color':'#828DEE',
        'weight': 1,
    }

def style_function_geojson(feature):
    # Obtener el color desde las propiedades del feature
    color = feature.get('properties', {}).get('color', '#86BC25')
    return {
        'fillColor': color,
        'color': color,
        'weight': 2,
        'fillOpacity': 0.6
    }

main()