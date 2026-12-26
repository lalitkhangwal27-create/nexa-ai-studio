import os
import io
from flask import Flask, render_template, request, send_file
from dotenv import load_dotenv
from google import genai
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from pypdf import PdfReader

load_dotenv()

app = Flask(__name__)

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# TOOL 1: Home & Creator Studio
@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        platform = request.form.get("platform")
        topic = request.form.get("topic")
        
        prompt = f"""
        Tum ek expert social media content creator ho. 
        Mujhe '{platform}' ke liye is topic par ek zabardast content bana kar do: '{topic}'.
        Language: Aasaan Hinglish (Hindi + English mix).
        Ismein yeh 3 cheezein zaroor honi chahiye:
        1. Catchy Title / Hook (shuruat ke 3 second ke liye)
        2. Poori Script (aasaan aur engaging)
        3. 5 Trending Hashtags
        """
        
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            result = response.text
        except Exception as e:
            result = f"⚠️ Error aaya hai: {str(e)}"
            
    return render_template("index.html", result=result)

# TOOL 2: Instant Resume PDF Maker
@app.route("/resume", methods=["GET", "POST"])
def resume():
    if request.method == "POST":
        name = request.form.get("name")
        contact = request.form.get("contact")
        address = request.form.get("address")
        education = request.form.get("education")
        skills = request.form.get("skills")
        experience = request.form.get("experience") or "Fresher"

        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        p.setFont("Helvetica-Bold", 22)
        p.drawString(50, height - 60, name.upper())

        p.setFont("Helvetica", 11)
        p.drawString(50, height - 82, f"Contact: {contact}")
        p.drawString(50, height - 98, f"Address: {address}")
        p.line(50, height - 115, width - 50, height - 115)

        y = height - 150
        sections = [
            ("EDUCATION", education),
            ("SKILLS", skills),
            ("EXPERIENCE / PROJECTS", experience)
        ]

        for title, content in sections:
            p.setFont("Helvetica-Bold", 14)
            p.drawString(50, y, title)
            y -= 20
            p.setFont("Helvetica", 11)
            for line in content.split("\n"):
                p.drawString(60, y, line)
                y -= 16
            y -= 20

        p.showPage()
        p.save()
        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"{name.replace(' ', '_')}_Resume.pdf",
            mimetype="application/pdf"
        )

    return render_template("resume.html")

# TOOL 3: Business PDF & Data Analyzer
@app.route("/data-tool", methods=["GET", "POST"])
def data_tool():
    output = None
    if request.method == "POST":
        file = request.files.get("pdf_file")
        task = request.form.get("task")

        if file and file.filename.endswith(".pdf"):
            try:
                reader = PdfReader(file)
                extracted_text = ""
                for page in reader.pages:
                    extracted_text += page.extract_text() or ""

                if not extracted_text.strip():
                    output = "⚠️ Is PDF mein koi readable text nahi mila (yeh shayad scan ki hui photo PDF hai)."
                elif task == "text":
                    output = extracted_text
                else:
                    if task == "summary":
                        ai_prompt = f"Is PDF document ka aasaan Hinglish mein short summary aur 5 main points batao:\n\n{extracted_text[:6000]}"
                    else:
                        ai_prompt = f"Is PDF bill/document mein se saari zaroori details (Naam, Date, Items, Total Amount, GST, ya Important Numbers) saaf table/points mein nikal kar do:\n\n{extracted_text[:6000]}"

                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=ai_prompt
                    )
                    output = response.text
            except Exception as e:
                output = f"⚠️ Error aaya hai: {str(e)}"
        else:
            output = "⚠️ Kripya sirf .pdf file hi upload karein."

    return render_template("data_tool.html", output=output)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
