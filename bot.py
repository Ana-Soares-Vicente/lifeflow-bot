import requests
import sqlite3
from datetime import date
import time
import random

TOKEN = "8003090895:AAG_dy_RhYHgPUnOPoLRPhXPQLSDaZgcOV4"
URL = f"https://api.telegram.org/bot{TOKEN}"

offset = None

# ---------------- MOTIVACIONAL ----------------

def mensagem_motivacional(nivel):

    baixo = [
        "Dias difíceis existem, mas você já venceu muitos.",
        "Respira fundo. Um passo pequeno já é progresso.", 
        "Você não precisa ser perfeita hoje, só precisa continuar.", 
        "Tá tudo bem desacelerar. Você ainda está caminhando.", 
        "Nem todo dia precisa ser produtivo — sobreviver já é vitória.", 
        "Você é mais forte do que esse momento difícil.", 
        "Tudo bem pedir ajuda ou simplesmente descansar um pouco.", 
        "Mesmo devagar, você ainda está avançando.", 
        "Você já superou coisas que pareciam impossíveis antes.", 
        "Hoje pode ser difícil, mas não define quem você é."
    ]

    medio = [
        "Você está no caminho certo.", 
        "Continue indo — consistência vence motivação.", 
        "Pequenos esforços viram grandes resultados.", 
        "Cada dia que você tenta já conta muito.", 
        "Você está construindo algo importante, passo a passo.", 
        "Persistência costuma ganhar da perfeição.", 
        "Seu esforço silencioso também tem valor.", 
        "Você está evoluindo mesmo quando não percebe.", 
        "Continue cultivando esse progresso — ele cresce com o tempo.", 
        "Seu ritmo pode ser o ideal para você."
    ]

    alto = [
        "Energia boa! Aproveita esse momento.", 
        "Você está arrasando, continue assim!", 
        "Hoje parece um ótimo dia para conquistar algo novo.", 
        "Aproveita essa motivação para dar um passo que você vinha adiando.", 
        "Seu esforço está aparecendo — e isso é incrível.", 
        "Você merece sentir orgulho do que está construindo.", 
        "Essa energia pode te levar muito longe.", 
        "Continue espalhando essa vibe positiva.", 
        "Momentos assim mostram o quanto você é capaz.", 
        "Celebre suas conquistas, mesmo as pequenas."
    ]

    if nivel <= 3:
        return random.choice(baixo)
    elif nivel <= 7:
        return random.choice(medio)
    else:
        return random.choice(alto)

# ------ BANCO ----------------

def registrar_usuario(chat_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT OR IGNORE INTO usuarios (chat_id) VALUES (?)",
        (chat_id,)
    )

    conn.commit()
    conn.close()

# ---------- TAREFAS ----------

def adicionar_tarefa(chat_id, nome):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO tarefas (chat_id, nome, data) VALUES (?, ?, ?)",
        (chat_id, nome, str(date.today()))
    )

    conn.commit()
    conn.close()

def listar_tarefas(chat_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT nome FROM tarefas WHERE chat_id=? AND concluida=0",
        (chat_id,)
    )

    tarefas = cursor.fetchall()
    conn.close()

    return tarefas

# ---------- HUMOR ----------

def salvar_humor(chat_id, nivel):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO humor (chat_id, nivel, data) VALUES (?, ?, ?)",
        (chat_id, nivel, str(date.today()))
    )

    conn.commit()
    conn.close()

def listar_humor(chat_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT data, nivel FROM humor WHERE chat_id=? ORDER BY id DESC LIMIT 7",
        (chat_id,)
    )

    dados = cursor.fetchall()
    conn.close()

    return dados

# ---------- LEMBRETES ----------

def salvar_lembrete(chat_id, texto, horario):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO lembretes (chat_id, texto, horario) VALUES (?, ?, ?)",
        (chat_id, texto, horario)
    )

    conn.commit()
    conn.close()

def listar_lembretes(chat_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT texto, horario FROM lembretes WHERE chat_id=?",
        (chat_id,)
    )

    dados = cursor.fetchall()
    conn.close()

    return dados

def verificar_lembretes():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    agora = time.strftime("%H:%M")

    cursor.execute(
        "SELECT chat_id, texto FROM lembretes WHERE horario=?",
        (agora,)
    )

    lembretes = cursor.fetchall()

    conn.close()

    return lembretes

# ---------------- TELEGRAM -----------

def enviar(chat_id, texto):
    requests.post(
        f"{URL}/sendMessage",
        data={"chat_id": chat_id, "text": texto}
    )

# ---------------- LOOP ----------------

while True:

    params = {}
    if offset:
        params["offset"] = offset

    updates = requests.get(f"{URL}/getUpdates", params=params).json()

    for update in updates["result"]:

        offset = update["update_id"] + 1

        if "message" not in update:
            continue

        chat_id = update["message"]["chat"]["id"]
        texto = update["message"]["text"]

        registrar_usuario(chat_id)

        # ---------- TAREFAS ----------
        if texto.startswith("/add"):
            tarefa = texto.replace("/add ", "")
            adicionar_tarefa(chat_id, tarefa)
            enviar(chat_id, "✅ Tarefa adicionada!")

        elif texto == "/hoje":
            tarefas = listar_tarefas(chat_id)

            if tarefas:
                msg = "📋 Suas tarefas:\n"
                for t in tarefas:
                    msg += f"• {t[0]}\n"
            else:
                msg = "Sem tarefas hoje 😌"

            enviar(chat_id, msg)

        # ---------- HUMOR ----------
        elif texto.startswith("/humor"):
            try:
                nivel = int(texto.split()[1])

                if 0 <= nivel <= 10:
                    salvar_humor(chat_id, nivel)

                    msg = "😊 Humor registrado!\n"
                    msg += mensagem_motivacional(nivel)

                    enviar(chat_id, msg)
                else:
                    enviar(chat_id, "Use um número entre 0 e 10")

            except:
                enviar(chat_id, "Use assim: /humor 7")

        elif texto == "/meuhumor":
            dados = listar_humor(chat_id)

            if dados:
                msg = "📊 Últimos registros:\n"
                for d in dados:
                    msg += f"{d[0]} → {d[1]}/10\n"
            else:
                msg = "Nenhum humor registrado ainda"

            enviar(chat_id, msg)

        # ---------- LEMBRETES ----------
        elif texto.startswith("/lembrete"):
            try:
                partes = texto.split("|")

                horario = partes[0].split(" ")[1].strip()
                mensagem = partes[1].strip()

                salvar_lembrete(chat_id, mensagem, horario)

                enviar(chat_id, "⏰ Lembrete criado!")

            except:
                enviar(chat_id, "Use assim:\n/lembrete 21:00 | Perguntar humor")

        elif texto == "/meuslembretes":
            dados = listar_lembretes(chat_id)

            if dados:
                msg = "⏰ Seus lembretes:\n"
                for d in dados:
                    msg += f"{d[1]} → {d[0]}\n"
            else:
                msg = "Nenhum lembrete criado"

            enviar(chat_id, msg)

        elif texto == "/start":
            enviar(chat_id, "🌸 LifeFlow pronto pra te ajudar!")

    # VERIFICAR LEMBRETES AUTOMÁTICOS
    lembretes = verificar_lembretes()

    for l in lembretes:
        enviar(l[0], f"⏰ Lembrete:\n{l[1]}")

    time.sleep(2)
