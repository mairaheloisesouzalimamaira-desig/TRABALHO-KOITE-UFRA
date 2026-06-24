from flask import Flask, request, redirect, url_for, render_template_string, send_file
import sqlite3
import time
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)
DB_NAME = "saude.db"

# =========================
# BANCO
# =========================
def conectar():
    return sqlite3.connect(DB_NAME)

def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pacientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        idade INTEGER,
        telefone TEXT,
        endereco TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS triagem (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paciente_id INTEGER,
        sintomas TEXT,
        laudo TEXT,
        prioridade TEXT
    )
    """)

    conn.commit()
    conn.close()

criar_tabelas()

# =========================
# ESTILO PROFISSIONAL
# =========================
STYLE = """
<style>
    body {
        margin: 0;
        font-family: 'Segoe UI', Arial;
        background: #eaf6ff;
    }

    .topbar {
        background: #1b4f72;
        color: white;
        padding: 15px;
        text-align: center;
        font-size: 20px;
        font-weight: bold;
    }

    .container {
        max-width: 900px;
        margin: 30px auto;
        background: white;
        padding: 30px;
        border-radius: 15px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.1);
    }

    h1, h2 {
        text-align: center;
        color: #1b4f72;
    }

    input, textarea, select {
        width: 100%;
        padding: 12px;
        margin: 8px 0;
        border-radius: 10px;
        border: 1px solid #ccc;
        font-size: 15px;
    }

    button {
        background: #2e86c1;
        color: white;
        border: none;
        padding: 12px;
        border-radius: 10px;
        width: 100%;
        cursor: pointer;
        font-size: 16px;
        transition: 0.2s;
    }

    button:hover {
        background: #1b4f72;
        transform: scale(1.02);
    }

    .menu {
        display: flex;
        gap: 12px;
        justify-content: center;
        flex-wrap: wrap;
        margin-top: 20px;
    }

    .menu a button {
        width: auto;
        padding: 10px 18px;
    }

    ul {
        list-style: none;
        padding: 0;
    }

    li {
        background: #f4f9ff;
        margin: 8px 0;
        padding: 10px;
        border-radius: 8px;
        border-left: 5px solid #2e86c1;
    }

    .card {
        background: #f9fcff;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border: 1px solid #e1ecf4;
    }

    .red {
        background: #e74c3c;
        color: white;
        padding: 5px 10px;
        border-radius: 8px;
    }

    .yellow {
        background: #f1c40f;
        color: black;
        padding: 5px 10px;
        border-radius: 8px;
    }

    .green {
        background: #2ecc71;
        color: white;
        padding: 5px 10px;
        border-radius: 8px;
    }
</style>
"""

# =========================
# PDF
# =========================
def gerar_pdf(nome_paciente, sintomas, laudo, prioridade, medico="Dr. João Silva"):
    nome_arquivo = f"laudo_{nome_paciente}_{int(time.time())}.pdf"

    c = canvas.Canvas(nome_arquivo, pagesize=A4)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, 800, "SISTEMA DE SAÚDE")

    c.setFont("Helvetica", 12)
    c.drawString(50, 750, f"Paciente: {nome_paciente}")
    c.drawString(50, 730, f"Sintomas: {sintomas}")
    c.drawString(50, 710, f"Laudo: {laudo}")
    c.drawString(50, 690, f"Prioridade: {prioridade}")
    c.drawString(50, 660, f"Médico: {medico}")

    # carimbo
    c.circle(300, 600, 50)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(300, 600, medico)
    c.drawCentredString(300, 585, "CRM 000000")

    c.save()
    return nome_arquivo

# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template_string(STYLE + """
    <div class="topbar">SISTEMA DE SAÚDE - HOSPITAL DIGITAL</div>

    <div class="container">
        <h1>Dashboard Médico</h1>

        <div class="menu">
            <a href="/cadastro"><button>➕ Pacientes</button></a>
            <a href="/pacientes"><button>📋 Lista</button></a>
            <a href="/triagem"><button>🩺 Triagem</button></a>
        </div>
    </div>
    """)

# =========================
# CADASTRO
# =========================
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form["nome"]
        idade = request.form["idade"]
        telefone = request.form["telefone"]
        endereco = request.form["endereco"]

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO pacientes VALUES (NULL,?,?,?,?)
        """, (nome, idade, telefone, endereco))
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template_string(STYLE + """
    <div class="topbar">SISTEMA DE SAÚDE</div>

    <div class="container">
        <h2>Cadastro de Paciente</h2>

        <form method="POST">
            <input name="nome" placeholder="Nome">
            <input name="idade" placeholder="Idade">
            <input name="telefone" placeholder="Telefone">
            <input name="endereco" placeholder="Endereço">
            <button>Salvar</button>
        </form>
    </div>
    """)

# =========================
# PACIENTES
# =========================
@app.route("/pacientes")
def pacientes():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pacientes")
    dados = cursor.fetchall()
    conn.close()

    lista = ""
    for p in dados:
        lista += f"<li><b>{p[1]}</b> - {p[2]} anos | {p[3]} | {p[4]}</li>"

    return render_template_string(STYLE + f"""
    <div class="topbar">SISTEMA DE SAÚDE</div>

    <div class="container">
        <h2>Lista de Pacientes</h2>
        <ul>{lista}</ul>
    </div>
    """)

# =========================
# TRIAGEM
# =========================
@app.route("/triagem", methods=["GET", "POST"])
def triagem():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT id, nome FROM pacientes")
    pacientes = cursor.fetchall()

    if request.method == "POST":
        paciente_id = request.form["paciente"]
        sintomas = request.form["sintomas"]

        cursor.execute("SELECT nome FROM pacientes WHERE id=?", (paciente_id,))
        nome = cursor.fetchone()[0]

        s = sintomas.lower()

        if "falta de ar" in s:
            laudo = "URGENTE: Encaminhar emergência."
            prioridade = "VERMELHO"
        elif "febre" in s:
            laudo = "Avaliação médica recomendada."
            prioridade = "AMARELO"
        else:
            laudo = "Quadro leve."
            prioridade = "VERDE"

        cursor.execute("""
        INSERT INTO triagem VALUES (NULL,?,?,?)
        """, (paciente_id, sintomas, prioridade))

        conn.commit()
        conn.close()

        pdf = gerar_pdf(nome, sintomas, laudo, prioridade)

        cor = "red" if prioridade == "VERMELHO" else "yellow" if prioridade == "AMARELO" else "green"

        return render_template_string(STYLE + f"""
        <div class="topbar">SISTEMA DE SAÚDE</div>

        <div class="container">
            <h2>Laudo Gerado</h2>

            <div class="card">
                <p><b>Paciente:</b> {nome}</p>
                <p><b>Laudo:</b> {laudo}</p>
                <p><b>Prioridade:</b> <span class="{cor}">{prioridade}</span></p>
            </div>

            <a href="/baixar/{pdf}">
                <button>📄 Baixar PDF</button>
            </a>
        </div>
        """)

    options = ""
    for p in pacientes:
        options += f"<option value='{p[0]}'>{p[1]}</option>"

    return render_template_string(STYLE + f"""
    <div class="topbar">SISTEMA DE SAÚDE</div>

    <div class="container">
        <h2>Triagem Médica</h2>

        <form method="POST">
            <select name="paciente">
                {options}
            </select>

            <textarea name="sintomas" placeholder="Sintomas..."></textarea>

            <button>Gerar Laudo</button>
        </form>
    </div>
    """)

# =========================
# DOWNLOAD PDF
# =========================
@app.route("/baixar/<arquivo>")
def baixar(arquivo):
    return send_file(arquivo, as_attachment=True)

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)