import os
import psycopg2
import secrets
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, render_template, request, url_for, redirect
# from forms import CourseForm

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your secret key blah blah'

secret_key = secrets.token_hex(16)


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

@app.route('/history/', methods=['GET', 'POST'])
def history():
    if request.method == 'POST':
        print("POST METHOD!")
        student_id = request.form['hStudentId']
        equipment_id = request.form['hEquipmentId']
        equipment = request.form['equipment']

        first_name = request.form['firstName']
        last_name = request.form['lastName']

        checked_out_date = request.form['checkedOutDate']
        checked_out_time = request.form['checkedOutTime']

        now = datetime.now()
        date = now.date()
        time = now.strftime("%H:%M:%S")
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('DELETE FROM currently_checked_out WHERE student_id = %s AND equipment_id = %s', (student_id, equipment_id))
        cur.execute('INSERT INTO history (first_name, last_name, equipment, date, time, checked_out_date, checked_out_time)'
                    'VALUES (%s, %s, %s, %s, %s, %s, %s)',
                    (first_name, last_name, equipment, date, time, checked_out_date, checked_out_time))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('create'))
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM history WHERE date < CURRENT_DATE - INTERVAL '12 months'")
    conn.commit()
    cur.execute('''
    SELECT * FROM history
    ORDER BY date desc, time desc
    ''')
    data = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('history.html', returned=data)

if __name__ == '__main__':
    app.run(debug=True)