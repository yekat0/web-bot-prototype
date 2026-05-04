from flask import Flask, render_template, redirect, url_for

app = Flask(__name__)

state = {
    "transportation": {
        "id": 1,
        "date": "13.04.2026",
        "sender": 'ООО "ЭВЕРЕСТ"',
        "receiver": "Строительная база А",
        "route": "Карьер Ключевое - Строительная база А",
        "material": "Щебень",
        "planned_volume": 20,
        "remaining_volume": 20,
        "status": "Назначена"
    },
    "trip": {
        "id": 1,
        "vehicle": "А 123 ВС",
        "driver": "Иванов И.И.",
        "status": "Назначен"
    },
    "flow": {
        "started": False,
        "finish_requested": False,
        "amount_entered": False,
        "ttn_sent": False,
        "weight_sent": False,
        "next_photo_type": None
    },
    "messages": [
        {
            "sender": "bot",
            "text": "Здравствуйте! Нажмите «Мои перевозки», чтобы просмотреть назначенную перевозку."
        }
    ]
}


def add_bot(text: str):
    state["messages"].append({"sender": "bot", "text": text})


def add_user(text: str):
    state["messages"].append({"sender": "user", "text": text})


@app.route("/")
def index():
    return render_template("index.html", state=state)


@app.route("/my")
def my():
    add_user("Мои перевозки")

    t = state["transportation"]
    trip = state["trip"]

    add_bot(
        "На сегодня Вам назначена перевозка:\n\n"
        f"Отправитель - {t['sender']}\n"
        f"Получатель - {t['receiver']}\n"
        f"Маршрут - {t['route']}\n"
        f"Материал - {t['material']}\n"
        f"Рейс №{trip['id']}, автомобиль - {trip['vehicle']}"
    )
    return redirect(url_for("index"))


@app.route("/start")
def start():
    add_user("Приступить к перевозке")

    if not state["flow"]["started"]:
        state["flow"]["started"] = True
        state["transportation"]["status"] = "Выполняется"
        state["trip"]["status"] = "Выполняется"

        add_bot(
            "Начат рейс по перевозке.\n"
            "Статус перевозки изменен на «Выполняется».\n"
            "По завершении рейса нажмите «Завершить рейс»."
        )
    else:
        add_bot("Перевозка уже выполняется или завершена.")

    return redirect(url_for("index"))


@app.route("/finish")
def finish():
    add_user("Завершить рейс")

    if not state["flow"]["started"]:
        add_bot("Сначала необходимо приступить к перевозке.")
    elif state["transportation"]["status"] == "Завершена":
        add_bot("Перевозка уже завершена.")
    else:
        state["flow"]["finish_requested"] = True
        add_bot("Введите количество перевезенного материала в тоннах.")
    return redirect(url_for("index"))


@app.route("/amount_20")
def amount_20():
    add_user("20")

    if not state["flow"]["finish_requested"]:
        add_bot("Сначала нажмите «Завершить рейс».")
    else:
        state["flow"]["amount_entered"] = True
        state["transportation"]["remaining_volume"] = 0
        state["flow"]["next_photo_type"] = "ttn"

        add_bot("Количество перевезенного материала: 20 тонн.")
        add_bot("Прикрепите фото ТТН.")
    return redirect(url_for("index"))


@app.route("/attach_photo")
def attach_photo():
    add_user("Прикрепить фото")

    if not state["flow"]["amount_entered"]:
        add_bot("Сначала необходимо завершить рейс и ввести количество перевезенного материала.")
        return redirect(url_for("index"))

    if state["flow"]["next_photo_type"] == "ttn":
        state["flow"]["ttn_sent"] = True
        state["flow"]["next_photo_type"] = "weight"
        add_bot("Фото ТТН отправлено.")
        add_bot("Прикрепите фото весовой справки.")
        return redirect(url_for("index"))

    if state["flow"]["next_photo_type"] == "weight":
        state["flow"]["weight_sent"] = True
        state["flow"]["next_photo_type"] = None

        add_bot("Фото весовой справки отправлено.")

        state["transportation"]["status"] = "Завершена"
        state["trip"]["status"] = "Завершен"

        add_bot(
            "Условие завершения перевозки выполнено.\n"
            "Статус рейса изменен на «Завершен».\n"
            "Статус перевозки изменен на «Завершена»."
        )
        return redirect(url_for("index"))

    add_bot("На текущем этапе прикрепление фото не требуется.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)