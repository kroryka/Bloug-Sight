from flask import Flask, render_template, url_for, render_template_string, request, flash, redirect, session
from flask_sqlalchemy import SQLAlchemy
from model import db, User, Post, Authors, Comment, Vote, Flair, PostFlair
import os, random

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
            UserCLR=f"hsl({random.randint(0, 359)}, 70%, 50%)"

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

    flairs = Flair.query.order_by(Flair.FlairNM).all()

    #actily making the post
    if request.method == 'POST':
        try: 
            PostTXT = request.form['PostTXT'].strip()
            PostTTL = request.form['PostTTL'].strip()

            if not PostTXT:
                error = "Your post is nothing and thas not entertaing"
                return render_template('NewPost.html', error=error, flairs=flairs)
            print(f"the Text for the post is  {PostTXT}")
            #the post is like in memory still or it like in BATA 
            NewPostBETA = Post(PostTXT = PostTXT, PostTTL = PostTTL)
            db.session.add(NewPostBETA)
            db.session.flush()

            print(f"the user id is {user_id}")
            print(f"the post itd is {NewPostBETA.PostID}")
            NewAuthor = Authors(PostID=NewPostBETA.PostID, UserID=user_id)
            
            db.session.add(NewAuthor)
            db.session.flush()

        
            FlairNM = request.form.get('FlairNM', '').strip()[:20]
            if FlairNM:
                flair = Flair.query.filter(db.func.lower(Flair.FlairNM) == FlairNM.lower()).first()
                if not flair:
                    flair = Flair(FlairNM=FlairNM, FlairCLR=f"hsl({random.randint(0, 359)}, 70%, 40%)")
                    db.session.add(flair)
                    db.session.flush()
                db.session.add(PostFlair(PostID=NewPostBETA.PostID, FlairID=flair.FlairID))

            db.session.commit()
            print("post commited")
            return redirect(url_for('home'))


        except Exception as e:
                print("THERE WAS AN ERROR MAKING THE POST")
                print(e)
                db.session.rollback()
                error = "there was an error making the post"
                return render_template('NewPost.html', error=error, flairs=flairs)


    return render_template('NewPost.html', flairs=flairs)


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

        posts = Post.query.join(Authors).filter(Authors.UserID == user_id).order_by(Post.PostID.desc()).all()
        users = User.query.all()
        flairs = Flair.query.order_by(Flair.FlairNM).all()
        return render_template('UserPage.html', User=user, posts=posts, users=users)

    except Exception as e:
        print("THERE WAS AN ERROR LOADING THE USER PAGE")
        print(e)
        error = "there was an error loading your page"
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

                if not user.UserCLR:
                        user.UserCLR = f"hsl({random.randint(0, 359)}, 70%, 50%)"
                        db.session.commit()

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

@app.route("/addauthor/<int:post_id>", methods=['POST'])
def AddAuthor(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        newauthor = User.query.filter_by(UserNM=request.form['Username'].strip()).first()
        print(f"typed: {request.form['Username']!r}, found: {newauthor}")
        print(f"you are an author: {Authors.query.filter_by(PostID=post_id, UserID=user_id).first()}")

        if (Authors.query.filter_by(PostID=post_id, UserID=user_id).first()
                and newauthor
                and not Authors.query.filter_by(PostID=post_id, UserID=newauthor.UserID).first()):
            db.session.add(Authors(PostID=post_id, UserID=newauthor.UserID))
            db.session.commit()
            print("author added")

    except Exception as e:
        print("THERE WAS AN ERROR ADDING AN AUTHOR")
        print(e)
        db.session.rollback()

    return redirect(url_for('UserPage'))


@app.route("/deletepost/<int:post_id>", methods=['POST'])
def DeletePost(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        if Authors.query.filter_by(PostID=post_id, UserID=user_id).first():
            Authors.query.filter_by(PostID=post_id).delete()
            comment_ids = [c.CommentID for c in Comment.query.filter_by(PostID=post_id)]
            Vote.query.filter(Vote.CommentID.in_(comment_ids)).delete()
            Vote.query.filter_by(PostID=post_id).delete()
            PostFlair.query.filter_by(PostID=post_id).delete()
            Comment.query.filter_by(PostID=post_id).delete()
            Post.query.filter_by(PostID=post_id).delete()
            
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR DELETING THE POST")
        print(e)
        db.session.rollback()

    return redirect(url_for('UserPage'))


@app.route("/editpost/<int:post_id>", methods=['POST'])
def EditPost(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        if Authors.query.filter_by(PostID=post_id, UserID=user_id).first():
            post = db.session.get(Post, post_id)
            post.PostTXT = request.form['PostTXT'].strip()
            post.PostTTL = request.form['PostTTL'].strip()
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR EDITING THE POST")
        print(e)
        db.session.rollback()

    return redirect(url_for('UserPage'))

@app.route("/removeauthor/<int:post_id>", methods=['POST'])
def RemoveAuthor(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        if Authors.query.filter_by(PostID=post_id, UserID=user_id).first():
            Authors.query.filter_by(PostID=post_id, UserID=request.form['AuthorID']).delete()
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR REMOVING AN AUTHOR")
        print(e)
        db.session.rollback()

    return redirect(url_for('UserPage'))

@app.route("/addcomment/<int:post_id>", methods=['POST'])
def AddComment(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        CommentTXT = request.form['CommentTXT'].strip()

        if CommentTXT:
            db.session.add(Comment(CommentTXT=CommentTXT, PostID=post_id, UserID=user_id))
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR ADDING A COMMENT")
        print(e)
        db.session.rollback()

    return redirect(request.referrer or url_for('home'))


@app.route("/editcomment/<int:comment_id>", methods=['POST'])
def EditComment(comment_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        comment = db.session.get(Comment, comment_id)
        if comment and comment.UserID == user_id:
            comment.CommentTXT = request.form['CommentTXT'].strip()
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR EDITING A COMMENT")
        print(e)
        db.session.rollback()

    return redirect(request.referrer or url_for('home'))

@app.route("/deletecomment/<int:comment_id>", methods=['POST'])
def DeleteComment(comment_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        comment = db.session.get(Comment, comment_id)
        if comment and comment.UserID == user_id:
            Vote.query.filter_by(CommentID=comment_id).delete()
            db.session.delete(comment)
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR DELETING A COMMENT")
        print(e)
        db.session.rollback()

    return redirect(request.referrer or url_for('home'))

@app.route("/search")
def Search():
    q = request.args.get('q', '').strip()
    posts = []

    if q:
        try:
            posts = (Post.query
                .join(Authors, Authors.PostID == Post.PostID)
                .join(User, Authors.UserID == User.UserID)
                .filter(Post.PostTXT.ilike(f"%{q}%")
                        | Post.PostTTL.ilike(f"%{q}%")
                        | Flair.FlairNM.ilike(f"%{q}%")
                        | User.UserNM.ilike(f"%{q}%"))
                .distinct()
                .order_by(Post.PostID.desc())
                .all())

        except Exception as e:
            print("THERE WAS AN ERROR SEARCHING")
            print(e)

    return render_template('Search.html', posts=posts, q=q)

@app.route("/votepost/<int:post_id>", methods=['POST'])
def VotePost(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        value = int(request.form['Value'])
        vote = Vote.query.filter_by(UserID=user_id, PostID=post_id).first()

        if value in (1, -1):
            if vote and vote.Value == value:
                db.session.delete(vote)      
            elif vote:
                vote.Value = value           
            else:
                db.session.add(Vote(UserID=user_id, PostID=post_id, Value=value))
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR VOTING ON A POST")
        print(e)
        db.session.rollback()

    return redirect(request.referrer or url_for('home'))


@app.route("/votecomment/<int:comment_id>", methods=['POST'])
def VoteComment(comment_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        value = int(request.form['Value'])
        vote = Vote.query.filter_by(UserID=user_id, CommentID=comment_id).first()

        if value in (1, -1):
            if vote and vote.Value == value:
                db.session.delete(vote)
            elif vote:
                vote.Value = value
            else:
                db.session.add(Vote(UserID=user_id, CommentID=comment_id, Value=value))
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR VOTING ON A COMMENT")
        print(e)
        db.session.rollback()

    return redirect(request.referrer or url_for('home'))


@app.route("/addflair/<int:post_id>", methods=['POST'])
def AddFlair(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        FlairNM = request.form['FlairNM'].strip()[:20]
        flair = Flair.query.filter(db.func.lower(Flair.FlairNM) == FlairNM.lower()).first()

        if Authors.query.filter_by(PostID=post_id, UserID=user_id).first() and FlairNM:
            # make the flair if nobody has used it yet
            if not flair:
                flair = Flair(FlairNM=FlairNM, FlairCLR=f"hsl({random.randint(0, 359)}, 70%, 40%)")
                db.session.add(flair)
                db.session.flush()

            # only add if the post doesn't already have it
            if not PostFlair.query.filter_by(PostID=post_id, FlairID=flair.FlairID).first():
                db.session.add(PostFlair(PostID=post_id, FlairID=flair.FlairID))
                db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR ADDING A FLAIR")
        print(e)
        db.session.rollback()

    return redirect(url_for('UserPage'))


@app.route("/removeflair/<int:post_id>", methods=['POST'])
def RemoveFlair(post_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('LoginPage'))

    try:
        if Authors.query.filter_by(PostID=post_id, UserID=user_id).first():
            FlairID = request.form['FlairID']
            PostFlair.query.filter_by(PostID=post_id, FlairID=FlairID).delete()

            # if no post uses the flair anymore, delete it so the suggestions stay clean
            if not PostFlair.query.filter_by(FlairID=FlairID).first():
                Flair.query.filter_by(FlairID=FlairID).delete()
            db.session.commit()

    except Exception as e:
        print("THERE WAS AN ERROR REMOVING A FLAIR")
        print(e)
        db.session.rollback()

    return redirect(url_for('UserPage'))