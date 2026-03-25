import os
import psycopg2
from flask import Flask
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
bcrypt = Bcrypt(app)

# Creates a connection the website
conn = psycopg2.connect(
        host='drhscit.org',
        database=os.environ['DB'],
        user=os.environ['DB_UN'],
        password=os.environ['DB_PW'],
        port=5434)

# Open a cursor to perform database operations
cur = conn.cursor()

# Insert data into the table
un='admin'           #username
fn='Test'            #First Name
ln='Admin'           #Last Name
em='admin@here.com'  #Email
pw='hello'           #Plain text password

cur.execute('DELETE FROM users WHERE username = %s;', (un,)  )

# Creates a hash for the password
hashed_password = bcrypt.generate_password_hash(pw).decode('utf-8')

# Adds changes to the database
cur.execute('INSERT INTO users (username, firstname, lastname, email,  password_hash)'
            'VALUES (%s, %s, %s, %s, %s)',
            (un, fn,ln, em,hashed_password)
            )
conn.commit()


cur.execute('SELECT * FROM users WHERE username = %s',(un,))
data = cur.fetchone()
print(data)
if data and bcrypt.check_password_hash(data[5], pw):
    print ('Password hashes match!')
else:
    print('Wrong password')

cur.close()
conn.close()