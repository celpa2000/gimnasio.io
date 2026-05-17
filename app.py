import streamlit as st
import sqlite3
import datetime
import pandas as pd

# --- CONFIGURACIÓN Y BASE DE DATOS ---
st.set_page_config(page_title="GIMNASIO LOBOS", page_icon="💪", layout="wide")

# Función segura para conectar y ejecutar comandos
def ejecutar_consulta(query, params=(), leer_datos=False):
    conn = sqlite3.connect("gimnasio.db")
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        if leer_datos:
            datos = cursor.fetchall()
            return datos
        else:
            conn.commit()
    except sqlite3.Error as e:
        st.error(f"Error en la base de datos: {e}")
    finally:
        conn.close()

# Crear tabla si no existe 
ejecutar_consulta("""
    CREATE TABLE IF NOT EXISTS Clientes (
        Id INTEGER PRIMARY KEY AUTOINCREMENT, 
        nombre TEXT, 
        fecha_de_nacimiento TEXT, 
        telefono TEXT, 
        vencimiento_de_la_cuota TEXT
    )
""")

# --- FUNCIONES DE LÓGICA ---
def agregar_cliente(n, f, t, v):
    ejecutar_consulta(
        "INSERT INTO Clientes (nombre, fecha_de_nacimiento, telefono, vencimiento_de_la_cuota) VALUES (?, ?, ?, ?)", 
        (n, f, t, v)
    )
    st.success(f"¡{n} agregado con éxito!")

def eliminar_cliente(id_cliente):
    # Aseguramos que pasamos el ID como entero en una tupla
    ejecutar_consulta("DELETE FROM Clientes WHERE Id = ?", (int(id_cliente),))
    st.toast("Cliente eliminado correctamente", icon="🗑️")

# --- INTERFAZ DE USUARIO (UI) ---
st.title("🏋️‍♂️ Sistema de Gestión - Gimnasio")

# Sidebar para Alertas (Cumpleaños y Vencimientos)
with st.sidebar:
    st.header("Notificaciones")
    hoy = datetime.datetime.now().strftime("%d/%m")
    
    todos = ejecutar_consulta("SELECT nombre, fecha_de_nacimiento, telefono, vencimiento_de_la_cuota FROM Clientes", leer_datos=True)
    
    if todos:
        for c in todos:
            # Alerta Cumpleaños (verifica que tenga el formato DD/MM)
            if c[1] and c[1][:5] == hoy:
                st.balloons()
                st.info(f"🎂 ¡Hoy cumple: **{c[0]}**!")
            
            # Alerta Vencimiento (Día de pago - compara los primeros 2 caracteres DD)
            if c[3] and c[3][:2] == hoy[:2]:
                st.error(f"💸 Cobrar cuota a: **{c[0]}**")

# Pestañas para organizar la App
tab1, tab2 = st.tabs(["➕ Registro y Listado", "📝 Editar / Eliminar"])

with tab1:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Nuevo Cliente")
        nombre = st.text_input("Nombre completo", key="ins_nombre")
        fecha_nac = st.text_input("Fecha Nacimiento (DD/MM/YYYY)", key="ins_fecha")
        tel = st.text_input("Teléfono", key="ins_tel")
        venc = st.text_input("Día de Pago (DD/MM/YYYY)", key="ins_venc")
        
        if st.button("Guardar Cliente"):
            if nombre and fecha_nac and tel and venc:
                agregar_cliente(nombre, fecha_nac, tel, venc)
                st.rerun()
            else:
                st.error("Por favor, completa todos los campos.")

    with col2:
        st.subheader("Lista de Socios")
        # Conexión directa para Pandas
        conn_para_pandas = sqlite3.connect("gimnasio.db")
        df = pd.read_sql_query("SELECT Id, nombre AS Nombre, fecha_de_nacimiento AS [F. Nac], telefono AS [Teléfono], vencimiento_de_la_cuota AS [Vencimiento] FROM Clientes ORDER BY nombre", conn_para_pandas)
        conn_para_pandas.close()
        
        st.dataframe(df, use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Administrar Registros")
    
    conn_para_pandas = sqlite3.connect("gimnasio.db")
    df_admin = pd.read_sql_query("SELECT Id, nombre FROM Clientes", conn_para_pandas)
    conn_para_pandas.close()
    
    if not df_admin.empty:
        # Mostramos una combinación de Nombre e ID para evitar confusiones si hay nombres repetidos
        df_admin['seleccion'] = df_admin['nombre'] + " (ID: " + df_admin['Id'].astype(str) + ")"
        
        seleccion = st.selectbox("Selecciona un cliente para borrar", df_admin['seleccion'])
        
        # Extraemos el ID exacto de la fila seleccionada
        id_sel = df_admin[df_admin['seleccion'] == seleccion]['Id'].values[0]
        
        if st.button("🚨 Eliminar Cliente Seleccionado"):
            eliminar_cliente(id_sel)
            st.rerun()  # Forzamos el refresco inmediato de la UI
    else:
        st.write("No hay clientes registrados.")

