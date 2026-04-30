import streamlit as st
import pandas as pd
from datetime import date

st.title("🏗️ Seguimiento de Obra - Fundación Masaveu")

# Formulario
nombre = st.text_input("Nombre del trabajador")
fecha = st.date_input("Fecha", date.today())

tarea = st.selectbox("Tarea", [
    "Trazado y marcado", "Montaje de soportes", "Tendido de cables", "Pruebas"
])

estado = st.selectbox("Estado", [
    "25% aprox.", "50% aprox.", "75% aprox.", "Finalizado OK"
])

if st.button("Guardar Registro"):
    st.success(f"Registro de {nombre} guardado con éxito.")
    # Aquí irá la lógica del Excel más adelante
