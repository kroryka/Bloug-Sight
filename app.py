from flask import Flask, render_template, url_for, render_template_string, request, flash, redirect, session
from flask_sqlalchemy import SQLAlchemy
from model import db, User, Post, Authors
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
    Posts = Post.query.all()
    return render_template('Homepage.html', posts=Posts)

@app.route("/newuser", methods=['GET', 'POST'])
def ProfileMaker(): 

    if request.method == 'POST':
        print("trying to make the post")
        try: 

            UserPWD = request.form['Password']
            UserNM = request.form['Username'].strip()
            UserEML = request.form['email'].strip().lower()
            print(f"tying to make Post for UserPED: {UserPWD}, UserNM: {UserNM},UserEML: {UserEML} ")


            #seeing of the User-name is like taken 
            if User.query.filter_by(UserNM=UserNM).first(): 
                error = "That username is already taken"
                return render_template('ProfileMaker.html', error=error)

            #seeing of the Email is like taken 
            if User.query.filter_by(UserEML=UserEML).first():
                error = "That e-mail has an account go to login page"
                return render_template('ProfileMaker.html', error=error)


            NewUser = User(
                UserPWD=UserPWD,
                UserNM=UserNM,
                UserEML=UserEML   
            )
            print(f"tying to make a new user for UserPED: {UserPWD}, UserNM: {UserNM},UserEML: {UserEML} ")

            db.session.add(NewUser)
            print("trying to commit")
            db.session.commit()
            print("commited")

            # flash(f'Added user: {UserNM}', 'success')
            
            return render_template('UserPage.html', User=NewUser)
            print("going to user page")
    
        except Exception as e:
            print("THERE WAS AN ERROR ROLLING BACK")
            db.session.rollback()
            flash('Error adding user!', 'danger')
            error = ("there was an error added a user")
            return render_template('ProfileMaker.html', error=error)

    return render_template('ProfileMaker.html')

@app.route("/newpost", methods=['GET', 'POST'])
def NewPost(): 
    # have to be logged in to post stuffs
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))
    
    #actily making the post
    if request.method == 'POST':
        try: 
            PostTXT = request.form['PostTXT'].strip()

            if not PostTXT:
                error = "Your post is nothing and thas not entertaing"
                return render_template('NewPost.html', error=error)
            print(f"the Text for the post is  {PostTXT}")
            #the post is like in memory still or it like in BATA 
            NewPostBETA = Post(PostTXT = PostTXT)
            db.session.add(NewPostBETA)
            db.session.flush()

            print(f"the user id is {user_id}")
            print(f"the post itd is {NewPostBETA.PostID}")
            NewAuthor = Authors(PostID=NewPostBETA.PostID, UserID=user_id)
            
            db.session.add(NewAuthor)

            db.session.commit()
            print("post commited")
            return redirect(url_for('home'))


        except Exception as e:
                print("THERE WAS AN ERROR MAKING THE POST")
                print(e)
                db.session.rollback()
                error = "there was an error making the post"
                return render_template('NewPost.html', error=error)


    return render_template('NewPost.html')


@app.route("/userpage",  methods=['GET', 'POST'])
def UserPage():
    try:
        user_id = session.get('user_id')
        if not user_id:
            return redirect(url_for('LoginPage'))

        
        user = db.session.get(User, user_id)
        if not user:
            session.pop('user_id', None)
            return redirect(url_for('LoginPage'))



        posts = Post.query.join(Authors).filter(Authors.UserID == user_id)


        return render_template('UserPage.html', User=user, posts=posts)
        
    except Exception as e:
        print("THERE WAS AN ERROR LOADING THE USER PAGE")
        print(e)
        error = "there was an error loading your Profile page"
        return render_template('Homepage.html', error=error)

@app.route("/login",  methods=['GET', 'POST'])
def LoginPage():
    if request.method == 'POST':
            print("trying to login")
            try: 
                Username = request.form['Username'].strip()
                Password = request.form['Password']
                print(f"tying to login with Username {Username} Password: {Password}")


                # this basickly make the username or Email work :)
                user = User.query.filter((User.UserNM == Username) | (User.UserEML == Username.lower())).first()
                print(f"tying to login with user: {user}")

                #seeing if the pwd is the pwd with the user
                if user and user.UserPWD == Password:
                    session['user_id'] = user.UserID
                    print("logged in")
                    return redirect(url_for('UserPage'))

                error = "Wrong username/e-mail or password"
                return render_template('LoginPage.html', error=error)

            except Exception as e:
                print("THERE WAS AN ERROR LOGGING IN")
                print(e)
                db.session.rollback()
                flash('Error logging in!', 'danger')
                error = "there was an error logging in"
                return render_template('LoginPage.html', error=error)
            
    return render_template ('LoginPage.html')

@app.route("/logout")
def Logout():
    session.pop('user_id', None)
    return redirect(url_for('home'))


@app.route("/editpost/<int:post_id>", methods=['POST'])
def EditPost(post_id):
        post = db.session.get(Post, post_id)
        post.PostTXT = request.form['PostTXT'].strip()
        db.session.commit()
        return redirect(url_for('UserPage'))


@app.route("/addauthor/<int:post_id>", methods=['POST'])
def AddAuthor(post_id):
    newauthor = User.query.filter_by(UserNM=request.form['Username'].strip()).first()
    if newauthor:
        db.session.add(Authors(PostID=post_id, UserID=newauthor.UserID))
        db.session.commit()
    return redirect(url_for('UserPage'))