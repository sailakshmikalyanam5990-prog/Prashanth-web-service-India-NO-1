import json
import os
import random
from datetime import datetime
from flask import Flask, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "prashant_web_dev_secret_key_2026")

DATA_FILE = "prashant_bookings_data.json"
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "281604")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "prasanth281604")

WEBSITE_PACKAGES = {
    "Starter / Offer Website (1-2 Pages)": 799,
    "Business / Shop Website (3-5 Pages)": 1499,
    "Portfolio / Creator Website": 1199,
    "Custom Booking / Catalog Website": 2499,
}


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "offer_active": True,
        "offer_text": "Special Offer: Starter Website కేవలం ₹799 మాత్రమే!",
        "notification": "Welcome to ప్రశాంత్ వెబ్ డెవలపర్! OTP ద్వారా లాగిన్ అయి బుక్ చేసుకోండి.",
        "users": {},
        "bookings": [],
    }


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


HTML_PAGE = """
<!DOCTYPE html>
<html lang="te">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ప్రశాంత్ వెబ్ డెవలపర్</title>
<style>
body { margin:0; font-family:sans-serif; background:linear-gradient(135deg,#eff6ff,#fefce8,#ecfdf5); color:#0f172a; }
.top { background:linear-gradient(90deg,#1d4ed8,#0284c7,#0d9488); color:#fff; padding:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }
.top a { color:#fff; text-decoration:none; background:rgba(255,255,255,0.2); padding:7px 12px; border-radius:999px; font-size:13px; font-weight:700; }
.wrap { max-width:720px; margin:16px auto; padding:0 14px 40px; }
.offer { background:linear-gradient(90deg,#f59e0b,#ea580c); color:#fff; padding:12px 14px; border-radius:12px; font-weight:700; margin-bottom:12px; }
.offer-off { background:#e2e8f0; color:#334155; padding:12px 14px; border-radius:12px; font-weight:700; margin-bottom:12px; }
.notice { background:#e0f2fe; border-left:4px solid #0284c7; color:#0c4a6e; padding:12px 14px; border-radius:10px; margin-bottom:14px; font-size:14px; }
.card { background:#fff; border:2px solid #dbeafe; border-radius:16px; padding:18px; margin-bottom:14px; box-shadow:0 6px 18px rgba(15,23,42,0.05); }
h2,h3 { margin-top:0; color:#1d4ed8; }
label { display:block; font-weight:700; margin:10px 0 5px; font-size:14px; }
input,select,textarea { width:100%; padding:10px; border:2px solid #cbd5e1; border-radius:10px; font-size:15px; box-sizing:border-box; }
button { width:100%; margin-top:12px; padding:12px; border:none; border-radius:10px; background:linear-gradient(90deg,#2563eb,#0284c7); color:#fff; font-size:15px; font-weight:700; }
.green { background:linear-gradient(90deg,#16a34a,#059669); }
.price { display:inline-block; background:#dcfce7; color:#166534; padding:8px 12px; border-radius:10px; font-weight:800; margin-top:10px; }
.otpbox { background:#fef9c3; border:2px dashed #eab308; color:#713f12; padding:10px; border-radius:10px; margin-top:10px; font-size:14px; }
.msg { background:#dcfce7; color:#14532d; padding:10px 12px; border-radius:10px; margin-bottom:12px; font-weight:600; }
.err { background:#fee2e2; color:#7f1d1d; padding:10px 12px; border-radius:10px; margin-bottom:12px; font-weight:600; }
.grid { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin-bottom:14px; }
.stat { background:#eff6ff; border:2px solid #bfdbfe; border-radius:12px; padding:12px; text-align:center; }
.val { font-size:20px; font-weight:800; color:#1d4ed8; }
.item { border:1px solid #cbd5e1; background:#f8fafc; border-radius:10px; padding:10px; margin-bottom:8px; font-size:14px; }
</style>
</head>
<body>
<div class="top">
  <div><b>ప్రశాంత్ వెబ్ డెవలపర్</b><div style="font-size:12px;">Website Booking & Admin</div></div>
  <div><a href="/">Customer</a> <a href="/admin">Admin</a></div>
</div>
<div class="wrap">
  {% if data.offer_active %}<div class="offer">🔥 {{ data.offer_text }}</div>{% else %}<div class="offer-off">ℹ️ ఆఫర్ ప్రస్తుతం ముగిసింది.</div>{% endif %}
  <div class="notice">📢 {{ data.notification }}</div>
  {% if msg %}<div class="msg">{{ msg }}</div>{% endif %}
  {% if err %}<div class="err">{{ err }}</div>{% endif %}

  {% if mode == "customer" %}
    {% if not phone %}
      <div class="card">
        <h2>OTP Login</h2>
        <form method="POST" action="/send-otp">
          <label>Mobile Number</label>
          <input type="text" name="phone" placeholder="9876543210" value="{{ pending_phone or '' }}" required>
          <button type="submit">OTP పంపండి</button>
        </form>
        {% if pending_otp %}
          <div class="otpbox">OTP ({{ pending_phone }}): <b>{{ pending_otp }}</b></div>
          <form method="POST" action="/verify-otp">
            <label>Enter OTP</label>
            <input type="text" name="otp_input" maxlength="4" required>
            <button type="submit" class="green">Verify & Login</button>
          </form>
        {% endif %}
      </div>
    {% else %}
      <div class="card">
        <div style="display:flex;justify-content:space-between;"><h2>Website Booking</h2><a href="/logout" style="color:#dc2626;font-weight:700;text-decoration:none;">Logout</a></div>
        <div>Phone: <b>{{ phone }}</b></div>
        <form method="POST" action="/book">
          <label>మీ పేరు</label>
          <input type="text" name="customer_name" value="{{ name }}" required>
          <label>వెబ్‌సైట్ రకం</label>
          <select id="pkg" name="package_name" onchange="setPrice()">
            {% for k, v in packages.items() %}<option value="{{ k }}" data-p="{{ v }}">{{ k }} — ₹{{ v }}</option>{% endfor %}
          </select>
          <div class="price" id="pbox">Fixed Price: ₹{{ default_price }}</div>
          <label>వివరాలు (Optional)</label>
          <textarea name="notes" rows="2"></textarea>
          <button type="submit" class="green">Book Website</button>
        </form>
      </div>
      {% if bookings %}
        <div class="card"><h3>మీ బుకింగ్స్</h3>
          {% for b in bookings %}<div class="item"><b>{{ b.package_name }}</b> — ₹{{ b.amount }}<br><small>{{ b.customer_name }} | {{ b.created_at }}</small></div>{% endfor %}
        </div>
      {% endif %}
      <script>function setPrice(){var s=document.getElementById("pkg");document.getElementById("pbox").innerText="Fixed Price: ₹"+s.options[s.selectedIndex].getAttribute("data-p");}</script>
    {% endif %}
  {% elif mode == "admin_login" %}
    <div class="card">
      <h2>Admin Login</h2>
      <form method="POST" action="/admin">
        <label>Username</label><input type="text" name="username" required>
        <label>Password</label><input type="password" name="password" required>
        <button type="submit">Login</button>
      </form>
    </div>
  {% elif mode == "admin_dash" %}
    <div class="grid">
      <div class="stat"><div class="val">{{ data.bookings|length }}</div><div>Bookings</div></div>
      <div class="stat"><div class="val">₹{{ revenue }}</div><div>Revenue</div></div>
      <div class="stat"><div class="val">{{ "ON" if data.offer_active else "OFF" }}</div><div>Offer</div></div>
    </div>
    <div class="card">
      <div style="display:flex;justify-content:space-between;"><h2>Settings</h2><a href="/admin/logout" style="color:#dc2626;font-weight:700;text-decoration:none;">Logout</a></div>
      <form method="POST" action="/admin/settings">
        <label>Notification</label><textarea name="notification" rows="2" required>{{ data.notification }}</textarea>
        <label>Offer Text</label><input type="text" name="offer_text" value="{{ data.offer_text }}" required>
        <label>Offer Status</label>
        <select name="offer_active">
          <option value="yes" {% if data.offer_active %}selected{% endif %}>Offer ON</option>
          <option value="no" {% if not data.offer_active %}selected{% endif %}>Offer END</option>
        </select>
        <button type="submit">Save Changes</button>
      </form>
    </div>
    <div class="card">
      <h2>All Bookings</h2>
      {% for b in data.bookings|reverse %}
        <div class="item"><b>{{ b.customer_name }}</b> ({{ b.phone }}) — <b>₹{{ b.amount }}</b><br>{{ b.package_name }}<br><small>{{ b.created_at }}</small></div>
      {% else %}<div>ఇంకా బుకింగ్స్ లేవు.</div>{% endfor %}
    </div>
  {% endif %}
</div>
</body>
</html>
"""
@app.route("/")
def home():
    data = load_data()
    phone = session.get("phone")
    name = data["users"].get(phone, {}).get("name", "") if phone else ""
    bookings = [b for b in data["bookings"] if b.get("phone") == phone] if phone else []
    default_price = next(iter(WEBSITE_PACKAGES.values()))
    return render_template_string(
        HTML_PAGE,
        mode="customer",
        data=data,
        packages=WEBSITE_PACKAGES,
        default_price=default_price,
        phone=phone,
        name=name,
        bookings=bookings,
        pending_phone=session.get("pending_phone"),
        pending_otp=session.get("pending_otp"),
        msg=session.pop("msg", None),
        err=session.pop("err", None),
    )


@app.route("/send-otp", methods=["POST"])
def send_otp():
    phone = request.form.get("phone", "").strip()
    if len(phone) < 10:
        session["err"] = "సరైన మొబైల్ నెంబర్ ఎంటర్ చేయండి."
        return redirect(url_for("home"))
    session["pending_phone"] = phone
    session["pending_otp"] = str(random.randint(1000, 9999))
    session["msg"] = "OTP పంపబడింది."
    return redirect(url_for("home"))


@app.route("/verify-otp", methods=["POST"])
def verify_otp():
    if session.get("pending_phone") and request.form.get("otp_input", "").strip() == session.get("pending_otp"):
        phone = session["pending_phone"]
        data = load_data()
        if phone not in data["users"]:
            data["users"][phone] = {"phone": phone, "name": "", "at": datetime.now().strftime("%d-%m-%Y %I:%M %p")}
            save_data(data)
        session["phone"] = phone
        session.pop("pending_otp", None)
        session["msg"] = "లాగిన్ పూర్తయింది!"
    else:
        session["err"] = "OTP తప్పుగా ఉంది."
    return redirect(url_for("home"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/book", methods=["POST"])
def book():
    phone = session.get("phone")
    if not phone:
        return redirect(url_for("home"))
    name = request.form.get("customer_name", "").strip()
    pkg = request.form.get("package_name", "")
    notes = request.form.get("notes", "").strip()
    if not name or pkg not in WEBSITE_PACKAGES:
        session["err"] = "పేరు మరియు వెబ్‌సైట్ రకం ఎంచుకోండి."
        return redirect(url_for("home"))
    amt = WEBSITE_PACKAGES[pkg]
    data = load_data()
    data["users"][phone] = {"phone": phone, "name": name}
    data["bookings"].append({
        "customer_name": name,
        "phone": phone,
        "package_name": pkg,
        "amount": amt,
        "notes": notes,
        "created_at": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
    })
    save_data(data)
    session["msg"] = f"బుకింగ్ నమోదైంది! (₹{amt})"
    return redirect(url_for("home"))


@app.route("/admin", methods=["GET", "POST"])
def admin():
    data = load_data()
    if request.method == "POST":
        if request.form.get("username", "").strip() == ADMIN_USERNAME and request.form.get("password", "").strip() == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        return render_template_string(HTML_PAGE, mode="admin_login", data=data, err="Username లేదా Password తప్పు.", msg=None)
    if not session.get("admin"):
        return render_template_string(HTML_PAGE, mode="admin_login", data=data, err=None, msg=None)
    rev = sum(b.get("amount", 0) for b in data["bookings"])
    return render_template_string(HTML_PAGE, mode="admin_dash", data=data, revenue=rev, err=None, msg=session.pop("msg", None))


@app.route("/admin/settings", methods=["POST"])
def settings():
    if not session.get("admin"):
        return redirect(url_for("admin"))
    data = load_data()
    data["notification"] = request.form.get("notification", "").strip()
    data["offer_text"] = request.form.get("offer_text", "").strip()
    data["offer_active"] = request.form.get("offer_active") == "yes"
    save_data(data)
    session["msg"] = "సెట్టింగ్స్ అప్‌డేట్ అయ్యాయి!"
    return redirect(url_for("admin"))


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
  
