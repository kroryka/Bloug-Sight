from flask import Flask, render_template, url_for
app = Flask(__name__)

#home page
@app.route("/")
def home(): 
    return render_template('Homepage.html')