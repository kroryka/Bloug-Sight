from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()



class User(db.Model):
    UserID = db.Column(db.Integer, primary_key = True) 
    UserNM = db.Column(db.String) #name
    UserPWD = db.Column(db.String) #password
    UserEML = db.Column (db.String) #email