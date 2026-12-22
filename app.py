import json
import os
from datetime import datetime
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from models import get_db, get_settings, init_db

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

if not app.secret_key or not ADMIN_PASSWORD:
    raise RuntimeError(".env faylda SECRET_KEY va ADMIN_PASSWORD ko'rsatilmagan!")

# Baza avtomatik ishga tushadi
with app.app_context():
    init_db()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)

    return decorated


# ===================== ASOSIY SAHIFA =====================

@app.route("/")
def index():
    conn = get_db()
    stars = conn.execute(
        "SELECT id, title, icon, order_num, pos_x, pos_y FROM stars ORDER BY order_num ASC, id ASC"
    ).fetchall()
    conn.close()
    settings = get_settings()
    return render_template("index.html", stars=stars, settings=settings)


@app.route("/api/visit", methods=["POST"])
def record_visit():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO visits (visited_at, user_agent, opened_stars) VALUES (?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), request.user_agent.string[:200], "[]"),
    )
    visit_id = cur.lastrowid
    conn.commit()
    conn.close()
    return jsonify({"visit_id": visit_id})


@app.route("/api/star/<int:star_id>/open", methods=["POST"])
def open_star(star_id):
    data = request.get_json(silent=True) or {}
    visit_id = data.get("visit_id")

    conn = get_db()
    star = conn.execute("SELECT * FROM stars WHERE id = ?", (star_id,)).fetchone()
    if not star:
        conn.close()
        return jsonify({"error": "Topilmadi"}), 404

    if visit_id:
        visit = conn.execute(
            "SELECT opened_stars FROM visits WHERE id = ?", (visit_id,)
        ).fetchone()
        if visit:
            opened = json.loads(visit["opened_stars"] or "[]")
            if star_id not in opened:
                opened.append(star_id)
                conn.execute(
                    "UPDATE visits SET opened_stars = ? WHERE id = ?",
                    (json.dumps(opened), visit_id),
                )
                conn.commit()

    conn.close()
    return jsonify(
        {
            "id": star["id"],
            "title": star["title"],
            "message": star["message"],
            "icon": star["icon"],
        }
    )


@app.route("/api/reaction", methods=["POST"])
def save_reaction():
    data = request.get_json(silent=True) or {}
    visit_id = data.get("visit_id")
    reaction = (data.get("reaction") or "").strip()[:100]

    if visit_id and reaction:
        conn = get_db()
        conn.execute(
            "UPDATE visits SET final_reaction = ? WHERE id = ?", (reaction, visit_id)
        )
        conn.commit()
        conn.close()

    return jsonify({"status": "ok"})


# ===================== ADMIN PANEL =====================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if password == ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Parol noto‘g‘ri!", "error")
    return render_template("admin/login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin_login"))


@app.route("/admin")
@login_required
def admin_dashboard():
    conn = get_db()
    stars = conn.execute("SELECT * FROM stars ORDER BY order_num ASC, id ASC").fetchall()
    visits = conn.execute(
        "SELECT * FROM visits ORDER BY id DESC LIMIT 20"
    ).fetchall()
    total_visits = conn.execute("SELECT COUNT(*) FROM visits").fetchone()[0]
    conn.close()

    settings = get_settings()
    parsed_visits = []
    for v in visits:
        parsed_visits.append(
            {
                "id": v["id"],
                "visited_at": v["visited_at"],
                "opened_count": len(json.loads(v["opened_stars"] or "[]")),
                "final_reaction": v["final_reaction"] or "—",
            }
        )

    return render_template(
        "admin/dashboard.html",
        stars=stars,
        visits=parsed_visits,
        total_visits=total_visits,
        settings=settings,
    )


@app.route("/admin/stars/add", methods=["POST"])
@login_required
def add_star():
    title = request.form.get("title", "").strip()
    message = request.form.get("message", "").strip()
    icon = request.form.get("icon", "✨").strip() or "✨"
    order_num = int(request.form.get("order_num") or 0)
    pos_x = max(10, min(90, int(request.form.get("pos_x") or 50)))
    pos_y = max(15, min(85, int(request.form.get("pos_y") or 50)))

    if title and message:
        conn = get_db()
        conn.execute(
            "INSERT INTO stars (title, message, icon, order_num, pos_x, pos_y) VALUES (?, ?, ?, ?, ?, ?)",
            (title, message, icon, order_num, pos_x, pos_y),
        )
        conn.commit()
        conn.close()
        flash("Yangi yulduzcha qo‘shildi!", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/stars/<int:star_id>/edit", methods=["POST"])
@login_required
def edit_star(star_id):
    title = request.form.get("title", "").strip()
    message = request.form.get("message", "").strip()
    icon = request.form.get("icon", "✨").strip() or "✨"
    pos_x = max(10, min(90, int(request.form.get("pos_x") or 50)))
    pos_y = max(15, min(85, int(request.form.get("pos_y") or 50)))

    if title and message:
        conn = get_db()
        conn.execute(
            """
            UPDATE stars
            SET title = ?, message = ?, icon = ?, pos_x = ?, pos_y = ?
            WHERE id = ?
            """,
            (title, message, icon, pos_x, pos_y, star_id),
        )
        conn.commit()
        conn.close()
        flash("Yulduzcha yangilandi!", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/stars/<int:star_id>/delete", methods=["POST"])
@login_required
def delete_star(star_id):
    conn = get_db()
    conn.execute("DELETE FROM stars WHERE id = ?", (star_id,))
    conn.commit()
    conn.close()
    flash("Yulduzcha o‘chirildi.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/settings", methods=["POST"])
@login_required
def update_settings():
    allowed_keys = [
        "site_title",
        "intro_heading",
        "intro_subtitle",
        "final_title",
        "final_message",
        "reaction_question",
        "music_url",
    ]
    conn = get_db()
    for key in allowed_keys:
        if key in request.form:
            conn.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, request.form[key].strip()),
            )
    conn.commit()
    conn.close()
    flash("Sozlamalar yangilandi!", "success")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
