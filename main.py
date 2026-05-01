from flask import Flask, render_template, request, redirect, url_for, session
from textblob import TextBlob
import os

app = Flask(__name__)
app.secret_key = "super_secret_key_for_session"

USER_DB = {"admin": "password123"}

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username in USER_DB:
            error = "Username already exists!"
        else:
            USER_DB[username] = password
            return redirect(url_for("login"))
    return render_template("signup.html", error=error)

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if USER_DB.get(username) == password:
            session["user"] = username
            if "history" not in session:
                session["history"] = []
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid Credentials."
    return render_template("login.html", error=error)

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    
    history = session.get("history", [])
    stats = {
        "total": len(history),
        "positive": len([x for x in history if "Positive" in x["classification"]]),
        "negative": len([x for x in history if "Negative" in x["classification"]]),
        "neutral": len([x for x in history if "Neutral" in x["classification"]])
    }
    return render_template("dashboard.html", user=session["user"], stats=stats, history=history[-5:])

@app.route("/analyzer", methods=["GET", "POST"])
def analyzer():
    if "user" not in session:
        return redirect(url_for("login"))
        
    sentiment_result = None
    if request.method == "POST":
        text = request.form.get("text_input")
        if text:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # SMART LOGIC:
            # 1. If it's a strong opinion (High Subjectivity), trust the polarity more.
            # 2. If it's a fact (Low Subjectivity), treat it as Neutral even if polarity is slightly negative (like "blue").
            
            if subjectivity < 0.3: # It's a factual statement
                classification = "Neutral 😐"
            elif polarity > 0.05:
                classification = "Positive 😊"
            elif polarity < -0.05:
                classification = "Negative 😠"
            else:
                classification = "Neutral 😐"
                
            sentiment_result = {
                "text": text,
                "polarity": round(polarity, 2),
                "subjectivity": round(subjectivity, 2),
                "classification": classification
            }
            
            history = session.get("history", [])
            history.append(sentiment_result)
            session["history"] = history
            
    return render_template("index.html", result=sentiment_result, user=session["user"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))

if __name__ == "__main__":
    app.run(debug=True)
