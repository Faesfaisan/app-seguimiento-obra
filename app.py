import streamlit as st
import pandas as pd
from datetime import date
import io
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="App Seguimiento de Obra - FAES", layout="centered")

# 1. LOGO DE LA EMPRESA
try:
    st.image("logo.png", width=250)
except:
    st.warning("⚠️ No se encontró el archivo logo.png. Súbelo a GitHub para verlo.")

st.title("Seguimiento de Obra - Instalaciones FAES")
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
        st.success("Tarea registrada localmente.")
    else:
        st.error("Por favor, introduce el nombre del trabajador.")

# Mostrar tabla de registros actuales
st.write("### Vista previa del informe")
st.table(st.session_state.datos_obra)

# --- GENERACIÓN DE EXCEL Y ENVÍO ---
if not st.session_state.datos_obra.empty:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        st.session_state.datos_obra.to_excel(writer, index=False, sheet_name='Seguimiento')
    excel_data = output.getvalue()

    st.download_button(
        label="📥 Descargar Excel al móvil",
        data=excel_data,
        file_name=f"Informe_FAES_{date.today()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.markdown("---")
    st.subheader("Enviar informe por correo")
    
    # Destinatario configurado según tu petición
    destinatario_profesora = "ana@fundacionmasaveu.com"

    if st.button(f"📧 Enviar informe a {destinatario_profesora}"):
        try:
            # Estos datos se configuran en los 'Secrets' de Streamlit Cloud
            usuario_mail = st.secrets["EMAIL_USER"]
            pass_mail = st.secrets["EMAIL_PASS"]

            mensaje = MIMEMultipart()
            mensaje['From'] = usuario_mail
            # Se envía a Ana y se pone en copia al remitente (alumno)
            mensaje['To'] = destinatario_profesora
            mensaje['Cc'] = usuario_mail 
            mensaje['Subject'] = f"Seguimiento de Obra - {trabajador} - {date.today()}"

            adjunto = MIMEBase('application', 'octet-stream')
            adjunto.set_payload(excel_data)
            encoders.encode_base64(adjunto)
            adjunto.add_header('Content-Disposition', f'attachment; filename="Informe_{date.today()}.xlsx"')
            mensaje.attach(adjunto)

            # Envío a través de Gmail
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(usuario_mail, pass_mail)
                # Enviamos a la lista de todos los destinatarios (To + Cc)
                tos = [destinatario_profesora, usuario_mail]
                server.sendmail(usuario_mail, tos, mensaje.as_string())

            st.success(f"✅ ¡Éxito! Informe enviado a {destinatario_profesora}")
        except Exception as e:
            st.error(f"Error: {e}")
            st.info("Recuerda configurar los Secrets (EMAIL_USER y EMAIL_PASS) en el panel de Streamlit.")
