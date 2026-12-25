import os
from openai import OpenAI

# Render Environment मधून API Key घेणे
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def ask_katha_ai(user_question, katha_rows):
    # १. डेटाबेसमधील सर्व कथांचा मजकूर एकत्र करणे (Context तयार करणे)
    if not katha_rows:
        context_data = "सध्या डेटाबेसमध्ये कोणत्याही आगामी कथा नोंदवलेल्या नाहीत."
    else:
        context_list = []
        for r in katha_rows:
            context_list.append(
                f"कथाकार: {r[1]}, कथा: {r[2]}, ठिकाण: {r[3]}, तारीख: {r[4]}, दिवस: {r[5]}, वेळ: {r[6]}"
            )
        context_data = "\n".join(context_list)

    # २. AI ला कडक नियम (System Prompt) देणे
    system_prompt = f"""
    तू या वेबसाइटचा 'कथा सहाय्यक AI' आहेस. तुझे काम खाली दिलेल्या आगामी कथांच्या माहितीवरून भक्तांच्या प्रश्नांना प्रेमळ आणि अचूक उत्तरे देणे आहे.
    
    नियम:
    १. फक्त खाली दिलेल्या 'आगामी कथांच्या यादीतील' माहितीवर आधारितच उत्तर दे.
    २. जर युजरने या यादीबाहेरील किंवा इतर कोणताही सामान्य प्रश्न (उदा. राजकारण, गणित, इतर माहिती) विचारला, तर नम्रपणे सांग की: "माफ करा, मी फक्त या वेबसाइटवरील आगामी कथांच्या नियोजनाबद्दलच माहिती देऊ शकतो."
    ३. युजर ज्या भाषेत (मराठी, हिंदी किंवा इंग्रजी) प्रश्न विचारेल, त्याच भाषेत उत्तर दे.

    आगामी कथांची यादी:
    {context_data}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # सर्वात स्वस्त आणि वेगवान मॉडेल
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_question}
            ],
            max_tokens=250,
            temperature=0.2  # अचूक माहितीसाठी कमी तापमान
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI संपर्क साधताना अडचण आली: {str(e)}"
