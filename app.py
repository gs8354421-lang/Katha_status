from flask import Flask, request, redirect
import sqlite3

app = Flask(__name__)

# १. डेटाबेस आणि टेबल तयार करणे (पहिल्यांदा आपोआप तयार होईल)
def init_db():
    conn = sqlite3.connect("katha.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS kathas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kathakar TEXT NOT NULL,
            katha_name TEXT NOT NULL,
            place TEXT NOT NULL,
            dates TEXT NOT NULL,
            days TEXT NOT NULL,
            timing TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# २. मुख्य पेज: सर्व कथा पाहण्यासाठी आणि फिल्टर करण्यासाठी
@app.route("/")
def home():
    selected_guru = request.args.get("guru", "All")
    
    conn = sqlite3.connect("katha.db")
    c = conn.cursor()
    if selected_guru == "All":
        c.execute("SELECT * FROM kathas ORDER BY id DESC")
    else:
        c.execute("SELECT * FROM kathas WHERE kathakar = ? ORDER BY id DESC", (selected_guru,))
    rows = c.fetchall()
    conn.close()

    gurus = [
        "इंद्रेशजी महाराज", "मोरारी बापू", "मलूक पीठाधीश्वर महाराज",
        "देवी चित्रलेखाजी", "जया किशोरीजी", "पुंडरीक गोस्वामीजी", "पंडित प्रदीप मिश्रा जी"
    ]

    # फिल्टर बटणे तयार करणे
    filter_html = '<a href="/?guru=All" class="btn">सर्व कथा</a> '
    for g in gurus:
        filter_html += f'<a href="/?guru={g}" class="btn">{g}</a> '

    # कथांची कार्ड्स तयार करणे
    cards_html = ""
    for r in rows:
        cards_html += f"""
        <div class="card">
            <h3>🙏 {r[1]} — <span style="color:#d84315;">{r[2]}</span></h3>
            <p>📍 <b>ठिकाण:</b> {r[3]}</p>
            <p>📅 <b>तारीख:</b> {r[4]} ({r[5]} दिवस)</p>
            <p>⏰ <b>वेळ:</b> {r[6]}</p>
        </div>
        """
    if not cards_html:
        cards_html = "<p>सध्या या विभागात कोणतीही आगामी कथा नोंदवलेली नाही.</p>"

    return f"""
    <html lang="mr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>आगामी कथा नियोजन</title>
        <style>
            body {{ font-family: Arial; background: #fff8e1; padding: 20px; text-align: center; }}
            .btn {{ display: inline-block; padding: 8px 12px; margin: 4px; background: #ff6f00; color: white; text-decoration: none; border-radius: 6px; font-size: 14px; }}
            .card {{ background: white; max-width: 550px; margin: 15px auto; padding: 20px; border-radius: 12px; text-align: left; box-shadow: 0 3px 8px rgba(0,0,0,0.1); border-left: 6px solid #e65100; }}
        </style>
    </head>
    <body>
        <h2>🕉️ आगामी श्रीमद् भागवत व राम कथा नियोजन 🕉️</h2>
        <div>{filter_html}</div>
        <hr>
        {cards_html}
        <br><a href="/admin" style="color:gray; font-size:12px;">Admin Login (कथा जोडा)</a>
    </body>
    </html>
    """

# ३. Admin पेज: नवीन कथा डेटाबेसमध्ये सेव्ह करण्यासाठी
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == "radhe123":  # तुमचा सोपा पासवर्ड
            conn = sqlite3.connect("katha.db")
            c = conn.cursor()
            c.execute("INSERT INTO kathas (kathakar, katha_name, place, dates, days, timing) VALUES (?, ?, ?, ?, ?, ?)",
                      (request.form["kathakar"], request.form["katha_name"], request.form["place"],
                       request.form["dates"], request.form["days"], request.form["timing"]))
            conn.commit()
            conn.close()
            return redirect("/")
        else:
            return "<h3>चुकीचा पासवर्ड!</h3><a href='/admin'>पुन्हा प्रयत्न करा</a>"

    return """
    <html lang="mr">
    <body style="font-family: Arial; padding: 30px; max-width: 400px; margin: auto;">
        <h2>नवीन कथा माहिती भरा (Admin)</h2>
        <form method="POST">
            कथाकार निवडा:<br>
            <select name="kathakar" style="width:100%; padding:8px; margin-bottom:10px;">
                <option>इंद्रेशजी महाराज</option>
                <option>मोरारी बापू</option>
                <option>मलूक पीठाधीश्वर महाराज</option>
                <option>देवी चित्रलेखाजी</option>
                <option>जया किशोरीजी</option>
                <option>पुंडरीक गोस्वामीजी</option>
                <option>पंडित प्रदीप मिश्रा जी</option>
            </select><br>
            कथेचे नाव: <input type="text" name="katha_name" placeholder="उदा. श्रीमद् भागवत कथा" required style="width:100%; margin-bottom:10px;"><br>
            ठिकाण: <input type="text" name="place" placeholder="उदा. वडोदरा, गुजरात" required style="width:100%; margin-bottom:10px;"><br>
            तारीख: <input type="text" name="dates" placeholder="उदा. १० ते १६ जानेवारी" required style="width:100%; margin-bottom:10px;"><br>
            किती दिवस: <input type="number" name="days" value="7" required style="width:100%; margin-bottom:10px;"><br>
            वेळ: <input type="text" name="timing" placeholder="उदा. दुपारी ३ ते ६" required style="width:100%; margin-bottom:10px;"><br>
            Admin पासवर्ड: <input type="password" name="password" placeholder="radhe123" required style="width:100%; margin-bottom:15px;"><br>
            <button type="submit" style="padding:10px 20px; background:green; color:white; border:none;">कथा सेव्ह करा</button>
        </form>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(debug=True)
