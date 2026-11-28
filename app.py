import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Configuración de la página
st.set_page_config(page_title="Terremotos Significativos", page_icon="🌍", layout="wide")
st.title("🌍 Análisis de Sismos Significativos (1965–2016)")
st.subheader("Datos de eventos sísmicos con magnitud igual o superior a 5.5")
st.divider()

# CARGA DE DATOS
@st.cache_data(show_spinner="Cargando datos...")
def cargar_datos():
    try:
        df = pd.read_csv("dataset.csv")
    except:
        try:
            df = pd.read_csv("./dataset.csv")
        except Exception as e:
            st.error(f"No se pudo cargar el archivo de datos. Error: {type(e).__name__}")
            st.warning("Verifica que el archivo dataset.csv esté subido en tu repositorio de GitHub.")
            st.stop()
    
    # Normalizar nombres
    df.columns = df.columns.str.strip()
    
    # Buscar columna de magnitud
    col_magnitud = None
    for col in df.columns:
        if 'magnitud' in col.lower():
            col_magnitud = col
            break
    
    # Crear categorías de magnitud
    bins = [5.5, 5.8, 6.2, 6.7, np.inf]
    etiquetas = ['5.5 - 5.7 (Leve)',
                 '5.8 - 6.1 (Moderado)',
                 '6.2 - 6.6 (Fuerte)',
                 '≥ 6.7 (Muy fuerte)']
    df['Categoria_Magnitud'] = pd.cut(df[col_magnitud], bins=bins, labels=etiquetas, right=False)
    
    # Buscar columna de fecha
    col_fecha = None
    for col in df.columns:
        if 'date' in col.lower() or 'fecha' in col.lower():
            col_fecha = col
            break
    
    if col_fecha:
        df['Date'] = pd.to_datetime(df[col_fecha], errors='coerce')
        df['Anio'] = df['Date'].dt.year

    return df, col_magnitud

# Ejecutar carga
df, col_magnitud = cargar_datos()
# --- FILTROS INTERACTIVOS ---
st.header("Filtros")

# Obtener valores únicos ordenados
categorias = sorted(df['Categoria_Magnitud'].dropna().unique().tolist())
categoria_seleccionada = st.selectbox("Selecciona una categoría de magnitud:", 
                                       ["Todas"] + categorias)

# Filtro por profundidad
min_profundidad = float(df['Depth'].min())
max_profundidad = float(df['Depth'].max())
rango_profundidad = st.slider("Selecciona rango de profundidad (km):", 
                              min_value=min_profundidad, 
                              max_value=max_profundidad,
                              value=(min_profundidad, max_profundidad))

# Aplicar filtros
df_filtrado = df.copy()

if categoria_seleccionada != "Todas":
    df_filtrado = df_filtrado[df_filtrado['Categoria_Magnitud'] == categoria_seleccionada]

df_filtrado = df_filtrado[(df_filtrado['Depth'] >= rango_profundidad[0]) & 
                          (df_filtrado['Depth'] <= rango_profundidad[1])]

st.info(f"Mostrando {len(df_filtrado):,} de {len(df):,} registros totales")
st.divider()

# --- RESUMEN GENERAL ---
st.success(f"✅ Datos cargados: {len(df):,} registros | Periodo: {int(df['Anio'].min())} - {int(df['Anio'].max())}")

with st.expander("📋 Ver datos completos"):
    st.dataframe(df, use_container_width=True)

st.divider()
st.header(" 1. Resumen del Conjunto de Datos")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total de registros", f"{len(df_filtrado):,}")
with col2:
    st.metric("Magnitud promedio", f"{df_filtrado[col_magnitud].mean():.2f}")
with col3:
    st.metric("Magnitud máxima", f"{df_filtrado[col_magnitud].max():.1f}")
with col4:
    st.metric("Magnitud mínima", f"{df_filtrado[col_magnitud].min():.1f}")

st.info("""
 Interpretación: El conjunto de datos cuenta con 23,412 registros de sismos significativos 
registrados durante 52 años. La magnitud promedio es de aproximadamente 5.88, con valores 
que van desde 5.5 hasta más de 8.0 en escala de magnitud sísmica.
""")

st.divider()
st.header(" 2. Distribución por Categoría de Magnitud")

conteo = df_filtrado['Categoria_Magnitud'].value_counts()
st.bar_chart(conteo, use_container_width=True)

st.info("""
 Interpretación: La mayoría de los sismos registrados corresponden a la categoría 
"Leve" (5.5 - 5.7), seguidos por los "Moderados". A medida que aumenta la magnitud, 
la frecuencia disminuye, siendo los sismos "Muy fuertes" los menos comunes pero los 
que tienen mayor impacto.
""")

st.divider()
st.header(" 3. Evolución de Sismos por Año")

sismos_por_anio = df_filtrado.groupby('Anio').size()
st.line_chart(sismos_por_anio, use_container_width=True)

st.info("""
 Interpretación: El gráfico muestra la cantidad de sismos registrados cada año. 
Se observa que la actividad sísmica ha variado a lo largo de las décadas, con algunos 
periodos de mayor actividad que otros. Esto puede deberse tanto a cambios reales en 
la actividad sísmica como a mejoras en la tecnología de detección a lo largo del tiempo.
""")

st.divider()
st.header(" 4. Distribución de la Magnitud")

fig, ax = plt.subplots(figsize=(10, 5))
sns.histplot(df_filtrado[col_magnitud], bins=30, kde=True, color='#2ecc71', ax=ax)
ax.set_xlabel('Magnitud')
ax.set_ylabel('Cantidad de sismos')
ax.set_title('Histograma de Magnitudes')
st.pyplot(fig)

st.info("""
 Interpretación: La distribución de magnitudes se concentra principalmente entre 
5.5 y 6.5, formando una distribución asimétrica hacia la derecha. Esto confirma que 
los sismos de gran magnitud son eventos menos frecuentes.
""")

st.divider()
st.header(" 5. Profundidad vs. Magnitud")

fig2, ax2 = plt.subplots(figsize=(10, 6))
sns.scatterplot(x='Magnitude', y='Depth', data=df_filtrado, alpha=0.5, color='#3498db', ax=ax2)
ax2.set_xlabel('Magnitud')
ax2.set_ylabel('Profundidad (km)')
ax2.set_title('Relación entre Profundidad y Magnitud')
st.pyplot(fig2)

st.info("""
Relación entre magnitud y profundidad:
El coeficiente de correlación entre magnitud y profundidad es de 0.02, un valor muy cercano a cero. Esto significa que prácticamente no hay una relación lineal entre ambas variables: saber a qué profundidad ocurrió un sismo no nos ayuda a predecir qué magnitud tuvo.

⚠️ Aclaración importante: Esto NO demuestra que las variables sean completamente independientes, solo que no varían juntas de forma lineal. Podrían tener algún otro tipo de relación que este análisis no detecta.
""")

st.divider()
st.header(" Conclusiones Generales")


st.write("""
A partir del análisis realizado con los datos de sismos significativos entre 1965 y 2016, 
se pueden destacar las siguientes conclusiones:

- 🔹 Predominan los sismos de magnitud moderada: Más de la mitad de los eventos registrados 
  tienen una magnitud entre 5.5 y 6.1, siendo los eventos extremos los menos frecuentes.

- 🔹 Estabilidad en la actividad: La cantidad anual de sismos ha mostrado cierta variación, 
  sin embargo, esto puede estar influenciado por una mejor cobertura de estaciones de monitoreo.

- 🔹 No hay relación directa entre profundidad y magnitud: Los sismos pueden ocurrir a 
  distintas profundidades independientemente de su intensidad.

- 🔹 Importancia del monitoreo continuo: Conocer el comportamiento histórico de los sismos 
  ayuda a entender el riesgo sísmico y prepararse mejor ante eventos futuros.

>  El análisis de datos sísmicos es fundamental para la prevención de desastres naturales 
> y la seguridad de las comunidades en zonas de riesgo.
""")

st.divider()
st.caption(" Análisis realizado con datos de terremotos significativos | Dashboard creado para el trabajo de análisis de datos")



