from flask import Flask, request, render_template_string, send_file
import pandas as pd
import numpy as np
import os, re
import cv2
from PIL import Image
import pytesseract

app = Flask(__name__)

archivo = "datos.csv"
historial_file = "historial.csv"
banca_file = "banca.txt"

if not os.path.exists(archivo):
    pd.DataFrame(columns=["local","visitante","goles_local","goles_visitante"]).to_csv(archivo, index=False)

if not os.path.exists(historial_file):
    pd.DataFrame(columns=["local","visitante","prediccion","real","score","apuesta","resultado"]).to_csv(historial_file, index=False)

def cargar_banca():
    if os.path.exists(banca_file):
        with open(banca_file, "r") as f:
            return float(f.read())
    return 100

def guardar_banca(b):
    with open(banca_file, "w") as f:
        f.write(str(b))

banca = cargar_banca()

def calcular_pick(gL, gV):
    if gL > gV: return "1 (Local)"
    elif gL < gV: return "2 (Visitante)"
    else: return "X (Empate)"

def analizar(local, visitante):
    df = pd.read_csv(archivo)
    if len(df) < 5:
        return "⚠️ Pocos datos"

    lamL, lamV = 1.5, 1.2
    sims = [(np.random.poisson(lamL), np.random.poisson(lamV)) for _ in range(1000)]
    df_sim = pd.DataFrame(sims, columns=["L","V"])

    top = df_sim.value_counts().index[0]
    pick = calcular_pick(top[0], top[1])

    return f"🎯 {top[0]}-{top[1]} | 💡 {pick}"

HTML = """
<h2>💰 Banca: {{banca}}</h2>

<form method=post>
<input name=local placeholder=Local>
<input name=visitante placeholder=Visitante>
<button>Analizar</button>
</form>

<form method=post enctype=multipart/form-data>
<input type=file name=img>
<button name=accion value=ocr>OCR</button>
</form>

<pre>{{r}}</pre>
"""

@app.route("/", methods=["GET","POST"])
def home():
    r=""
    if request.method=="POST":
        if "img" in request.files:
            img = Image.open(request.files["img"])
            txt = pytesseract.image_to_string(img)
            r = txt[:500]
        else:
            r = analizar(request.form["local"], request.form["visitante"])

    return render_template_string(HTML, r=r, banca=banca)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
