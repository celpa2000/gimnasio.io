import streamlit as st
import sqlite3
import datetime
import pandas as pd

# --- CONFIGURACIÓN Y BASE DE DATOS ---
st.set_page_config(page_title="GIMNASIO LOBOS", page_icon="💪", layout="wide")

def conectar_db():
    conn = sqlite3.connect("gimnasio.db")
    return conn

# Crear tabla si no existe
conn = conectar_db()
cursor = conn.cursor()
cursor.execute(
    "CREATE TABLE IF NOT EXISTS Clientes (Id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, fecha_de_nacimiento TEXT, telefono TEXT, vencimiento_de_la_cuota TEXT UNIQUE)"
)
conn.commit()

# --- FUNCIONES DE LÓGICA ---
def agregar_cliente(n, f, t, v):
    try:
        cursor.execute("INSERT INTO Clientes VALUES(NULL,?,?,?,?)", (n, f, t, v))
        conn.commit()
        st.success(f"¡{n} agregado con éxito!")
    except sqlite3.IntegrityError:
        st.error("Error: Ya existe un registro con ese vencimiento o datos duplicados.")

def eliminar_cliente(id_cliente):
    cursor.execute("DELETE FROM Clientes WHERE Id = ?", (id_cliente,))
    conn.commit()
    st.warning("Cliente eliminado.")

# --- INTERFAZ DE USUARIO (UI) ---
st.title("🏋️‍♂️ Sistema de Gestión - Gimnasio")

# Sidebar para Alertas (Cumpleaños y Vencimientos)
with st.sidebar:
    st.header("Notificaciones")
    hoy = datetime.datetime.now().strftime("%d/%m")
    
    cursor.execute("SELECT nombre, fecha_de_nacimiento, telefono, vencimiento_de_la_cuota FROM Clientes")
    todos = cursor.fetchall()
    
    for c in todos:
        # Alerta Cumpleaños
        if c[1][:5] == hoy:
            st.balloons()
            st.info(f"🎂 ¡Hoy cumple: **{c[0]}**!")
        
        # Alerta Vencimiento (Día de pago)
        if c[3][:2] == hoy[:2]:
            st.error(f"💸 Cobrar cuota a: **{c[0]}**")

# Pestañas para organizar la App
tab1, tab2 = st.tabs(["➕ Registro y Listado", "📝 Editar / Eliminar"])

with tab1:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Nuevo Cliente")
        nombre = st.text_input("Nombre completo")
        fecha_nac = st.text_input("Fecha Nacimiento (DD/MM/YYYY)")
        tel = st.text_input("Teléfono")
        venc = st.text_input("Día de Pago (DD/MM/YYYY)")
        
        if st.button("Guardar Cliente"):
            if nombre and fecha_nac and tel and venc:
                agregar_cliente(nombre, fecha_nac, tel, venc)
            else:
                st.error("Por favor, completa todos los campos.")

    with col2:
        st.subheader("Lista de Socios")
        df = pd.read_sql_query("SELECT * FROM Clientes ORDER BY nombre", conn)
        st.dataframe(df, use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Administrar Registros")
    df_admin = pd.read_sql_query("SELECT * FROM Clientes", conn)
    
    if not df_admin.empty:
        seleccion = st.selectbox("Selecciona un cliente para borrar", df_admin['nombre'])
        id_sel = df_admin[df_admin['nombre'] == seleccion]['Id'].values[0]
        
        if st.button("Eliminar Cliente Seleccionado"):
            eliminar_cliente(id_sel)
            st.rerun() # Recarga la app para actualizar la lista
    else:
        st.write("No hay clientes registrados.")