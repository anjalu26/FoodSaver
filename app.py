from flask import Flask
from flask import render_template

app=Flask(__name__)

@app.route("/")
def pocetna():
    return render_template(
        "pocetna.html",
        naslov="Food Saver"
    )