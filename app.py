from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

# ---------------- DASHBOARD ----------------

@app.route("/")
def dashboard():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Tarefas abertas
    cursor.execute(
        "SELECT id, nome FROM tarefas WHERE concluida = 0"
    )
    tarefas = cursor.fetchall()

    # Lembretes
    cursor.execute(
        "SELECT texto, horario FROM lembretes"
    )
    lembretes = cursor.fetchall()

    # Humor
    cursor.execute(
        "SELECT data, nivel FROM humor ORDER BY id DESC LIMIT 7"
    )
    humor = cursor.fetchall()

    conn.close()

    datas = [h[0] for h in humor]
    niveis = [h[1] for h in humor]

    return render_template(
        "dashboard.html",
        tarefas=tarefas,
        lembretes=lembretes,
        datas=datas[::-1],
        niveis=niveis[::-1]
    )


# ---------------- CONCLUIR TAREFA ----------------

@app.route("/concluir", methods=["POST"])
def concluir():

    tarefa_id = request.json["id"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tarefas SET concluida = 1 WHERE id = ?",
        (tarefa_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"status": "ok"})


# ---------------- RODAR APP ----------------

if __name__ == "__main__":
    app.run(debug=True)
