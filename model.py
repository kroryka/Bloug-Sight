from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()



class User(db.Model):
    UserID = db.Column(db.Integer, primary_key = True) 
    UserNM = db.Column(db.String, unique=True, nullable=False) #name
    UserPWD = db.Column(db.String, nullable=False) #password
    UserEML = db.Column (db.String,  unique=True, nullable=False) #email
    UserCLR= db.Column (db.String)


