from flask import Flask, render_template, url_for, render_template_string, request, flash, redirect
from flask_sqlalchemy import SQLAlchemy
from model import db, User
import os

# Create our Flask app object
app = Flask(__name__)

# Configure the flask app instance
CONFIG_TYPE = os.getenv('CONFIG_TYPE', default='config.DevelopmentConfig')
app.config.from_object(CONFIG_TYPE)

# Create an instance of SQLAlchemy as our db object
db.init_app(app)

# Create DB and tables if they don't exist
with app.app_context():
    db.create_all()



# Create DB and tables if they don't exist
with app.app_context():
    db.create_all()

#home page
@app.route("/")
def home(): 
    return render_template('Homepage.html')

@app.route("/newuser", methods=['GET', 'POST'])
def ProfileMaker(): 

    if request.method == 'POST':
        try: 

            UserPWD = request.form['Password']
            UserNM = request.form['Username']
            UserEML = request.form['email']

            NewUser = User(
                UserPWD=UserPWD,
                UserNM=UserNM,
                UserEM=UserEML
            )

            db.session.add(NewUser)
            db.session.commit()

            flash(f'Added user: {UserNM}', 'success')
            
            return redirect(url_for('UserPage.'))
    
        except Exception as e:
            db.session.rollback()
            flash('Error adding user!', 'danger')
            error= ("there was an error added a user")
            return render_template('ProfileMaker.html', error=error)

    return render_template('ProfileMaker.html')

@app.route("/newpost")
def NewPost(): 
    return render_template('NewPost.html')

