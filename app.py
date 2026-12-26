import os
from flask import Flask, render_template, request
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

# Gemini Client Setup
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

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

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

