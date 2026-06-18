import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Sistema Gas", layout="wide")

st.title("📊 Sistema Integral de Balance de Gas")

archivo_hist = "historico_gas.xlsx"

uploaded_files = st.file_uploader("Sube reportes", type=["xlsx"], accept_multiple_files=True)

def detectar_tipo(df):
    texto = df.astype(str).to_string()
    if "POL-A" in texto:
        return "POL-A"
    elif "ABK" in texto:
        return "ABK-A"
    return "DESCONOCIDO"

def extraer(df, tipo):
    datos = {}

    if tipo == "POL-A":
        datos["Plataforma"] = "POL-A"
    else:
        datos["Plataforma"] = "ABK-A"

    df = df.astype(str)

    for i in range(len(df)):
        for j in range(len(df.columns)):
            valor = df.iloc[i, j]

            if "2026" in valor:
                datos["Fecha"] = valor

            if "Gas enviado" in valor or "ENVIADO" in valor:
                try:
                    datos["Gas Enviado"] = float(df.iloc[i+1, j])
                except:
                    pass

            if "Flujo Manejado" in valor or "MANEJADO" in valor:
                try:
                    datos["Flujo"] = float(df.iloc[i+1, j])
                except:
                    pass

    return datos

def guardar(nuevo):
    if os.path.exists(archivo_hist):
        hist = pd.read_excel(archivo_hist)
        hist = pd.concat([hist, nuevo], ignore_index=True)
    else:
        hist = nuevo
    hist.to_excel(archivo_hist, index=False)

if uploaded_files:
    resultados = []

    if st.button("Procesar archivos"):

        for file in uploaded_files:
            df = pd.read_excel(file, header=None)
            tipo = detectar_tipo(df)
            datos = extraer(df, tipo)
            resultados.append(datos)

        df_final = pd.DataFrame(resultados)

        guardar(df_final)

        st.success("✅ Procesado correctamente")
        st.dataframe(df_final)

# DASHBOARD
st.header("📊 Dashboard")

if os.path.exists(archivo_hist):
    hist = pd.read_excel(archivo_hist)

    st.dataframe(hist)

    st.subheader("Flujo por plataforma")
    st.bar_chart(hist.groupby("Plataforma")["Flujo"].sum())

    st.subheader("Tendencia")
    st.line_chart(hist["Flujo"])
else:
    st.info("Sin historial todavía")
