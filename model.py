from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()



class User(db.Model):
    UserID = db.Column(db.Integer, primary_key = True) 
    UserNM = db.Column(db.String, unique=True, nullable=False) #name
    UserPWD = db.Column(db.String, nullable=False) #password
    UserEML = db.Column (db.String,  unique=True, nullable=False) #email
    UserCLR= db.Column (db.String)
    Authors = db.relationship('Authors', backref='User', lazy=True)

class Post(db.Model):
    PostID = db.Column(db.Integer, primary_key = True) 
    PostTXT = db.Column(db.String, nullable=False)
    Authors = db.relationship('Authors', backref='Post', lazy=True)
    Comments = db.relationship('Comment', backref='Post', lazy=True)
    PostTTL = db.Column(db.String) #
    Votes = db.relationship('Vote', backref='Post', lazy=True)
    PostFlairs = db.relationship('PostFlair', backref='Post', lazy=True)

class Authors(db.Model): 
    AuthorsID = db.Column(db.Integer, primary_key = True) 
    PostID = db.Column(db.Integer, db.ForeignKey('post.PostID'), nullable=False) 
    UserID = db.Column(db.Integer, db.ForeignKey('user.UserID'))

class Comment(db.Model):
    CommentID = db.Column(db.Integer, primary_key = True)
    CommentTXT = db.Column(db.String, nullable=False)
    PostID = db.Column(db.Integer, db.ForeignKey('post.PostID'), nullable=False)
    UserID = db.Column(db.Integer, db.ForeignKey('user.UserID'), nullable=False)
    User = db.relationship('User')
    Votes = db.relationship('Vote', backref='Post', lazy=True)
    Votes = db.relationship('Vote', backref='Comment', lazy=True)

class Vote(db.Model):
    VoteID = db.Column(db.Integer, primary_key = True)
    UserID = db.Column(db.Integer, db.ForeignKey('user.UserID'), nullable=False)
    PostID = db.Column(db.Integer, db.ForeignKey('post.PostID')) #set for post votes
    CommentID = db.Column(db.Integer, db.ForeignKey('comment.CommentID')) #set for comment votes
    Value = db.Column(db.Integer, nullable=False)

class Flair(db.Model):
    FlairID = db.Column(db.Integer, primary_key = True)
    FlairNM = db.Column(db.String, unique=True, nullable=False)
    PostFlairs = db.relationship('PostFlair', backref='Flair', lazy=True)
    FlairCLR = db.Column(db.String)

class PostFlair(db.Model):
    PostFlairID = db.Column(db.Integer, primary_key = True)
    PostID = db.Column(db.Integer, db.ForeignKey('post.PostID'), nullable=False)
    FlairID = db.Column(db.Integer, db.ForeignKey('flair.FlairID'), nullable=False)