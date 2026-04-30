import streamlit as st
import pandas as pd
from datetime import date
import io
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="App Seguimiento de Obra", layout="centered")

# 1. LOGO DE LA EMPRESA
# El archivo debe llamarse logo.png en tu GitHub
try:
    st.image("logo.png", width=250)
except:
    st.warning("⚠️ No se encontró el archivo logo.png. Súbelo a GitHub para verlo.")

st.title("Seguimiento de Obra")
st.markdown("---")

# --- CAMPOS DE INFORMACIÓN ---
col1, col2 = st.columns(2)
with col1:
    trabajador = st.text_input("Nombre del trabajador que realiza el informe:")
with col2:
    fecha_envio = st.date_input("Fecha de envío:", date.today())

# --- DESPLEGABLE DE TAREAS ---
tareas = [
    "Trazado y marcado de cajas, tubos y cuadros",
    "Ejecución rozas en paredes y techos",
    "Montaje de soportes",
    "Colocación tubos y conductos",
    "Tendido de cables",
    "Identificación y etiquetado",
    "Conexionado de cables en bornes o regletas",
    "Instalación y conexionado de mecanismos",
    "Fijación de carril DIN y mecanismos en cuadro eléctrico",
    "Cableado interno del cuadro eléctrico",
    "Configuración de equipos domóticos y/o automáticos",
    "Conexionado de sensores/actuadores de equipos domóticos/automáticos",
    "Pruebas de continuidad",
    "Pruebas de aislamiento",
    "Verificación de tierras",
    "Programación del automatismo",
    "Pruebas de funcionamiento"
]
tarea_seleccionada = st.selectbox("Selecciona la tarea de la obra:", tareas)

# --- DESPLEGABLE DE ESTADOS ---
estados = [
    "Avance de la tarea en torno al 25% aprox.",
    "Avance de la tarea en torno al 50% aprox.",
    "Avance de la tarea en torno al 75% aprox.",
    "OK, finalizado sin errores",
    "Finalizado, pero con errores pendientes de corregir",
    "Finalizado y corregidos los errores"
]
estado_seleccionado = st.selectbox("Estado de la tarea:", estados)

# --- GESTIÓN DE DATOS (SESIÓN) ---
if 'datos_obra' not in st.session_state:
    st.session_state.datos_obra = pd.DataFrame(columns=["Fecha", "Trabajador", "Tarea", "Estado"])

if st.button("➕ Registrar Tarea"):
    if trabajador:
        nuevo_registro = {
            "Fecha": str(fecha_envio),
            "Trabajador": trabajador,
            "Tarea": tarea_seleccionada,
            "Estado": estado_seleccionado
        }
        st.session_state.datos_obra = pd.concat([st.session_state.datos_obra, pd.DataFrame([nuevo_registro])], ignore_index=True)
        st.success("Tarea registrada en la lista.")
    else:
        st.error("Por favor, introduce el nombre del trabajador.")

# Mostrar tabla de registros actuales
st.write("### Vista previa de registros")
st.table(st.session_state.datos_obra)

# --- GENERACIÓN DE EXCEL Y ENVÍO ---
if not st.session_state.datos_obra.empty:
    # Crear el Excel en memoria
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        st.session_state.datos_obra.to_excel(writer, index=False, sheet_name='Hoja1')
    excel_data = output.getvalue()

    # Botón para descargar
    st.download_button(
        label="📥 Descargar Excel al móvil/PC",
        data=excel_data,
        file_name=f"Informe_Obra_{date.today()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.markdown("---")
    st.subheader("Envío por Correo Electrónico")
    
    if st.button("📧 Enviar Excel por Email"):
        try:
            # Obtener datos de Secrets de Streamlit
            usuario_mail = st.secrets["EMAIL_USER"]
            pass_mail = st.secrets["EMAIL_PASS"]
            # El mail de la profesora se define aquí
            mail_profe = "fmo@fundacionmasaveu.com" 

            # Crear el mensaje
            mensaje = MIMEMultipart()
            mensaje['From'] = usuario_mail
            mensaje['To'] = f"{mail_profe}, {usuario_mail}" # Se envía a ambos
            mensaje['Subject'] = f"Informe de Obra - {trabajador}"

            # Adjuntar el Excel
            adjunto = MIMEBase('application', 'octet-stream')
            adjunto.set_payload(excel_data)
            encoders.encode_base64(adjunto)
            adjunto.add_header('Content-Disposition', f'attachment; filename="Informe_{date.today()}.xlsx"')
            mensaje.attach(adjunto)

            # Conexión al servidor Gmail
            sesion_smtp = smtplib.SMTP('smtp.gmail.com', 587)
            sesion_smtp.starttls()
            sesion_smtp.login(usuario_mail, pass_mail)
            sesion_smtp.send_message(mensaje)
            sesion_smtp.quit()

            st.success("✅ Correo enviado correctamente a la profesora y al alumno.")
        except Exception as e:
            st.error(f"Error al enviar: {e}")
            st.info("Asegúrate de configurar los 'Secrets' en Streamlit Cloud con EMAIL_USER y EMAIL_PASS.")
