from flask import Flask, render_template, request, jsonify
import random
import string

app = Flask("afkur")

players = {}
islands = {}


def yeni_kod():
    return "ADA-" + "".join(
        random.choices(string.digits, k=6)
    )
@app.route("/")
def ana_sayfa():
    return """
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>AFKUR WORLD</title>
    </head>

    <body style="
        margin:0;
        background:#111827;
        color:white;
        font-family:Arial;
        text-align:center;
        padding-top:100px;
    ">

        <h1 style="color:#55eaff;">
            🌍 AFKUR WORLD
        </h1>

        <p>2D Ada Şehir Oyunu</p>

        <a href="/oyun"
           style="
           display:inline-block;
           padding:15px 30px;
           background:#087ca8;
           color:white;
           text-decoration:none;
           border-radius:10px;
           font-weight:bold;
           ">
            🎮 OYUNA GİR
        </a>

    </body>
    </html>
    """


@app.route("/oyun")
def oyun():
    return render_template("online.html")
@app.route("/api/oyuncu", methods=["POST"])
def oyuncu_olustur():

    data = request.get_json() or {}

    isim = data.get("isim", "Oyuncu")

    oyuncu_id = "".join(
        random.choices(
            string.ascii_letters + string.digits,
            k=12
        )
    )

    ada_kodu = yeni_kod()

    islands[ada_kodu] = {
        "sahip": oyuncu_id,
        "oyuncular": [oyuncu_id],
        "bekleyenler": [],
        "boyut": 115,
        "buildings": [],
        "roads": [],
        "cars": [],
        "helicopters": []
    }

    players[oyuncu_id] = {
        "id": oyuncu_id,
        "isim": isim,
        "ada": ada_kodu,
        "kabul": True
    }

    return jsonify({
        "ok": True,
        "oyuncu_id": oyuncu_id,
        "ada_kodu": ada_kodu
    })
@app.route("/api/davet", methods=["POST"])
def davet():

    data = request.get_json() or {}

    ada_kodu = data.get("ada")
    arkadas_id = data.get("arkadas_id")

    if ada_kodu not in islands:
        return jsonify({
            "ok": False,
            "hata": "Ada bulunamadı."
        })

    if arkadas_id not in players:
        return jsonify({
            "ok": False,
            "hata": "Arkadaş bulunamadı."
        })

    ada = islands[ada_kodu]

    if arkadas_id not in ada["bekleyenler"]:
        ada["bekleyenler"].append(arkadas_id)

    return jsonify({
        "ok": True,
        "mesaj": "Davet gönderildi."
    })


@app.route("/api/davetler/<oyuncu_id>")
def davetler(oyuncu_id):

    sonuc = []

    for kod, ada in islands.items():

        if oyuncu_id in ada["bekleyenler"]:

            sahip = players.get(ada["sahip"])

            sonuc.append({
                "ada": kod,
                "sahip": sahip["isim"] if sahip else "Oyuncu"
            })

    return jsonify({
        "ok": True,
        "davetler": sonuc
    })
@app.route("/api/davet/kabul", methods=["POST"])
def davet_kabul():

    data = request.get_json() or {}

    oyuncu_id = data.get("oyuncu_id")
    ada_kodu = data.get("ada")

    if ada_kodu not in islands:
        return jsonify({
            "ok": False,
            "hata": "Ada bulunamadı."
        })

    if oyuncu_id not in players:
        return jsonify({
            "ok": False,
            "hata": "Oyuncu bulunamadı."
        })

    ada = islands[ada_kodu]

    if oyuncu_id in ada["bekleyenler"]:
        ada["bekleyenler"].remove(oyuncu_id)

    if oyuncu_id not in ada["oyuncular"]:
        ada["oyuncular"].append(oyuncu_id)

    players[oyuncu_id]["ada"] = ada_kodu
    players[oyuncu_id]["kabul"] = True

    return jsonify({
        "ok": True,
        "mesaj": "Ada ortaklığı kabul edildi.",
        "ada": ada_kodu
    })


@app.route("/api/davet/reddet", methods=["POST"])
def davet_reddet():

    data = request.get_json() or {}

    oyuncu_id = data.get("oyuncu_id")
    ada_kodu = data.get("ada")

    if ada_kodu in islands:

        ada = islands[ada_kodu]

        if oyuncu_id in ada["bekleyenler"]:
            ada["bekleyenler"].remove(oyuncu_id)

    return jsonify({
        "ok": True,
        "mesaj": "Davet reddedildi."
    })
@app.route("/api/ada/<ada_kodu>")
def ada_bilgisi(ada_kodu):

    if ada_kodu not in islands:
        return jsonify({
            "ok": False,
            "hata": "Ada bulunamadı."
        })

    ada = islands[ada_kodu]

    oyuncular = []

    for oyuncu_id in ada["oyuncular"]:

        if oyuncu_id in players:

            oyuncular.append({
                "id": oyuncu_id,
                "isim": players[oyuncu_id]["isim"]
            })

    return jsonify({
        "ok": True,
        "ada": {
            "kod": ada_kodu,
            "boyut": ada["boyut"],
            "oyuncular": oyuncular,
            "buildings": ada["buildings"],
            "roads": ada["roads"],
            "cars": ada["cars"],
            "helicopters": ada["helicopters"]
        }
    })


if __name__ == "__main__":

    print("==============================")
    print("🌍 AFKUR WORLD ONLINE")
    print("==============================")
    print("Site: http://127.0.0.1:5000")
    print("Oyun: http://127.0.0.1:5000/oyun")
    print("==============================")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
    