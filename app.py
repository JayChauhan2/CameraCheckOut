import os
import psycopg2
import secrets
from datetime import datetime
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

from dotenv import load_dotenv
from flask import Flask, render_template, request, url_for, redirect
# from forms import CourseForm

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your secret key blah blah'

secret_key = secrets.token_hex(16)


###### PASSWORD STUFF ######
##### HEAVY INSPIRATION FROM https://docs.google.com/presentation/d/1Ih1iEJ0yAKdpPSijecWL3xAy0hhsEOqYSAUIHNzldsE/edit?slide=id.p#slide=id.p ####
login_manager = LoginManager(app)
login_manager.login_view = 'login' #redirects to this function
                                   #if not logged in 
bcrypt = Bcrypt(app)

class User(UserMixin): # Creates a new class
 def __init__(self, id, username, firstname, lastname,
      email, password_hash):
   self.id = id
   self.username = username
   self.firstname = firstname
   self.lastname = lastname
   self.email = email
   self.password_hash = password_hash


def get_db_connection():
    conn = psycopg2.connect(
        host = "drhscit.org",
        database = os.getenv('DB'),
        user = os.getenv('DB_UN'),
        password = os.getenv('DB_PW'),
        port = 5434
    )
    return conn

@app.route('/', methods=['GET'])
def create():
    #doctors
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
    SELECT 
        *
    FROM doctors
    ''')
    rows = cur.fetchall()

    cur.execute('''
    SELECT * FROM patients
    ''')
    rowssecond = cur.fetchall()

    cur.execute('''
    SELECT * FROM departments
    ''')
    rowsthird = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('index.html', returned=rows, returnedsecond = rowssecond, returnedthird = rowsthird)


@login_manager.user_loader
def load_user(user_id):
   conn = get_db_connection()
   cur = conn.cursor()
   cur.execute('SELECT user_id, username, firstname, lastname, '
               'email, password_hash'
                 ' FROM users WHERE user_id = %s', (user_id,))
   user = cur.fetchone()
   cur.close()
   conn.close()
   if user:
     app.logger.debug(user[1])
     return User(id=user[0], username=user[1],
                 firstname=user[2],lastname=user[3],
                 email=user[4], password_hash=user[5]
                )
   return None

# Creates the route for the login page
@app.route('/login', methods=('GET', 'POST'))
def login():
   if request.method == 'POST':
     #get info from form
     username = request.form['username']
     password = request.form['password']
     
     #get info from database
     conn = get_db_connection()
     cur = conn.cursor()
     cur.execute('SELECT user_id, username, '
                ' firstname, lastname, '
                ' email, password_hash '
                 ' FROM users '
        ' WHERE username = %s', (username,))
     user = cur.fetchone()
     cur.close()
     conn.close()
#Check the username and password
     if user and bcrypt.check_password_hash(user[5], 
              password.encode('utf-8')):
       #We're good!
       user_obj = User(id=user[0], username=user[1],
                       firstname=user[2], lastname=user[3],
                       email=user[4], password_hash=user[5])
       login_user(user_obj)
       nxt= request.args.get('next')
       if nxt:
         return redirect(nxt or url_for('index'))  
       return redirect(url_for('create'))
    #  else:
    #    #Invalid username / password combo
    #    flash('Login Unsuccessful. '
    #       'Please check username and password', 'danger')
   return render_template('login.html')

# Creates a way for the user to logout
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))


# Creates a new user 
@app.route('/newUser/', methods = ("GET", "POST"))
def newUser():
   if request.method == "POST":
      username = request.form["username"]
      firstname = request.form["firstname"]
      lastname = request.form["lastname"]
      email = request.form["email"]
      password = request.form["password"]
      hash = bcrypt.generate_password_hash(password).decode('utf-8')
    #   hash = random.getrandbits(128) # Generates a random hash for the user
      # https://stackoverflow.com/questions/976577/random-hash-in-python 

      conn = get_db_connection()
      cur = conn.cursor()

      cur.execute('INSERT INTO users(username, firstname, lastname, email, password_hash)'
                  'VALUES (%s, %s, %s, %s, %s)',
                  (username, firstname, lastname, email, hash))
      
      conn.commit()
      cur.close()
      return redirect(url_for('login'))
   return render_template('addUser.html')

if __name__ == '__main__':
    app.run(debug=True)