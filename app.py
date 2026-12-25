import os
import psycopg2
from flask import Flask, request, redirect, jsonify
from ai_helper import ask_katha_ai

app = Flask(__name__)

# Render च्या Environment मधून सुरक्षित Database URL घेणे
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

# १. Supabase मध्ये टेबल तयार करणे
def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS kathas (
            id SERIAL PRIMARY KEY,
            kathakar TEXT NOT NULL,
            katha_name TEXT NOT NULL,
            place TEXT NOT NULL,
            dates TEXT NOT NULL,
            days TEXT NOT NULL,
            timing TEXT NOT NULL
        )
    """)
    conn.commit()
    c.close()
    conn.close()

if DATABASE_URL:
    init_db()

# २. मुख्य पेज: Supabase मधून कथा वाचणे आणि AI चॅटबॉक्स दाखवणे
@app.route("/")
def home():
    selected_guru = request.args.get("guru", "All")
    
    conn = get_db_connection()
    c = conn.cursor()
    if selected_guru == "All":
        c.execute("SELECT * FROM kathas ORDER BY id DESC")
    else:
        c.execute("SELECT * FROM kathas WHERE kathakar = %s ORDER BY id DESC", (selected_guru,))
    rows = c.fetchall()
    c.close()
    conn.close()

    gurus = [
        "इंद्रेश उपाध्याय जी", "मोरारी बापू जी", "मलूक पीठाधीश्वर महाराज",
        "देवी चित्रलेखाजी", "जया किशोरीजी", "पुंडरीक गोस्वामीजी", "पंडित प्रदीप मिश्रा जी"
    ]

    filter_html = '<a href="/?guru=All" class="btn">सर्व <span class="notranslate">कथा</span></a> '
    for g in gurus:
        filter_html += f'<a href="/?guru={g}" class="btn notranslate">{g}</a> '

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
        <!-- भाषा निवडण्यासाठी बटणे (Translation Widget) -->
        <div style="text-align: right; max-width: 550px; margin: 0 auto 10px auto;">
            <div id="google_translate_element"></div>
        </div>

        <script type="text/javascript">
            function googleTranslateElementInit() {{
                new google.translate.TranslateElement({{
                    pageLanguage: 'mr',
                    includedLanguages: 'mr,hi,en',
                    layout: google.translate.TranslateElement.InlineLayout.SIMPLE
                }}, 'google_translate_element');
            }}
        </script>
        <script type="text/javascript" src="https://google.com"></script>

        <h2>🕉️ आगामी श्रीमद् भागवत व राम कथा नियोजन 🕉️</h2>
        <div>{filter_html}</div>

        <!-- AI प्रश्नोत्तर बॉक्स -->
        <div style="background: #fff3e0; max-width: 550px; margin: 15px auto; padding: 15px; border-radius: 10px; border: 1px solid #ffb74d;">
            <b>🤖 कथा सहाय्यक AI ला विचारा:</b><br>
            <small style="color: #6d4c41;">(उदा. मोरारी बापूंची पुढची कथा कुठे आहे? किंवा मे महिन्यात कोणती कथा आहे?)</small><br><br>
            <input type="text" id="aiQuestion" placeholder="तुमचा प्रश्न येथे लिहा..." style="width: 70%; padding: 8px; border-radius: 5px; border: 1px solid #ccc;">
            <button onclick="askAI()" style="padding: 8px 15px; background: #2e7d32; color: white; border: none; border-radius: 5px; cursor: pointer;">विचारा</button>
            <p id="aiAnswer" style="text-align: left; background: white; padding: 10px; border-radius: 6px; margin-top: 10px; display: none; line-height: 1.6;"></p>
        </div>

        <script>
            async function askAI() {{
                let q = document.getElementById("aiQuestion").value;
                let ansBox = document.getElementById("aiAnswer");
                if (!q) return;

                ansBox.style.display = "block";
                ansBox.innerText = "माहिती शोधत आहे... ⏳";

                let res = await fetch("/ask-ai", {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{ question: q }})
                }});
                let data = await res.json();
                ansBox.innerText = data.answer;
            }}
        </script>

        <hr>
        {cards_html}
        <br><a href="/admin" style="color:gray; font-size:12px;">Admin Login (कथा जोडा)</a>
    </body>
    </html>
    """

# ३. Admin पेज: Supabase मध्ये कायमस्वरूपी कथा सेव्ह करणे
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == "radhe123":
            conn = get_db_connection()
            c = conn.cursor()
            c.execute(
                "INSERT INTO kathas (kathakar, katha_name, place, dates, days, timing) VALUES (%s, %s, %s, %s, %s, %s)",
                (request.form["kathakar"], request.form["katha_name"], request.form["place"],
                 request.form["dates"], request.form["days"], request.form["timing"])
            )
            conn.commit()
            c.close()
            conn.close()
            return redirect("/")
        else:
            return "<h3>चुकीचा पासवर्ड!</h3><a href='/admin'>पुन्हा प्रयत्न करा</a>"

    return """
    <html lang="mr">
    <body style="font-family: Arial; padding: 30px; max-width: 400px; margin: auto;">
        <h2>नवीन कथा माहिती भरा (Cloud Admin)</h2>
        <form method="POST">
            कथाकार निवडा:<br>
            <select name="kathakar" style="width:100%; padding:8px; margin-bottom:10px;">
                <option>इंद्रेश उपाध्याय जी</option>
                <option>मोरारी बापू जी</option>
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

# ४. AI Chatbot साठी API Route
@app.route("/ask-ai", methods=["POST"])
def ask_ai():
    data = request.get_json()
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"answer": "कृपया तुमचा प्रश्न लिहा."})

    # Supabase मधून ताजा डेटा घेणे
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM kathas ORDER BY id DESC")
    rows = c.fetchall()
    c.close()
    conn.close()

    # ai_helper.py मधील फंक्शनला कॉल करणे
    answer = ask_katha_ai(question, rows)
    return jsonify({"answer": answer})

if __name__ == "__main__":
    app.run(debug=True)
