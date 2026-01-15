import streamlit as st
import pandas as pd
import plotly.express as px
import mysql.connector

@st.cache_resource
def conectar_mysql():
    return mysql.connector.connect(
        host='localhost',
        port=3306,
        user='root',
        password='',
        database='mi_dashboard'
    )

@st.cache_data
def obtener_datos():
    conn = conectar_mysql()
    query = "SELECT producto, cantidad FROM ventas"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

st.set_page_config(
    page_title="Pro Dashboard", 
    page_icon="💼",
    layout="wide"
)

st.title("🚀 Sales Dashboard")

st.write("🚀 Welcome to your professional dashboard")


df = obtener_datos()
df_filtrado = df.copy()

with st.sidebar:
    st.title("🎲 Controls")
    fecha_inicio = st.date_input("Start date")
    productos_seleccionados = st.multiselect(
        "Filter products",
        df['producto'].unique()  
    )

    if st.button("Apply filters"):
        df_filtrado = df[df['producto'].isin(productos_seleccionados)]


col1, col2, col3 = st.columns(3)

with col1:
    total_unidades = df['cantidad'].sum() 
    st.metric("💰 Total Stock", f"{total_unidades}", delta="12.5%")

with col2:
    variedad = df['producto'].nunique()
    st.metric("📦 Variety", f"{variedad} Items", delta="1 Item", delta_color="normal")

with col3:
    max_val = df['cantidad'].max()
    promedio = df['cantidad'].mean()
    diferencia = max_val - promedio
    
    producto_top = df.loc[df['cantidad'].idxmax(), 'producto']
    st.metric("🏆 Top Product", producto_top, delta=f"+{diferencia:.0f} above average")


# Charts

col1, col2 = st.columns(2)

# Line Chart
with col1:
    fig_lineas = px.line(
        df, 
        x='producto',        
        y='cantidad',       
        title='📈 Stock Trend',
        template='plotly_dark'
    )

    fig_lineas.update_layout(height=400)
    st.plotly_chart(fig_lineas, use_container_width=True)


# Interactive Bar Chart
with col2:
    ventas_producto = df_filtrado.groupby('producto')['cantidad'].sum().reset_index()
    fig_barras = px.bar(
        ventas_producto, 
        x='producto', 
        y='cantidad',        
        title='💰 Sales by Product',
        template='plotly_dark'
    )

    st.plotly_chart(fig_barras, use_container_width=True)


with st.expander("📝 View detailed data"):
    st.dataframe(df_filtrado, use_container_width=True)
