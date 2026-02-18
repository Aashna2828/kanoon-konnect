from pydoc import text
from flask import Flask, render_template, request, redirect, url_for, jsonify, session, make_response, flash
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re
import numpy as np
import pickle
import os
from geopy.distance import distance
import requests
from prompt_refine import generate_response
import prompt_refine
from questionaire import get_questionnaire_structure
from flask import Response
from flask import session
from werkzeug.security import generate_password_hash, check_password_hash  # Import necessary functions
import datetime, random, json
from nltk.sentiment import SentimentIntensityAnalyzer 
from functions import on_submit,extract_data_from_resume,calculate_lawyer_id, get_latitude_longitude,calculate_total_experience
from functions import docs2str,query_llm,similarity_search_data
from datetime import timedelta
app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key in production

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'  # Enter your MySql password 
app.config['MYSQL_DB'] = 'world'

mysql = MySQL(app)

# Load the CSV data
# df = pd.read_csv('final_lat_long.csv')
# print(f"____________________________________________________************{len(df)}")
user_responses = []
# # Initialize the SentenceTransformer
# encoder = SentenceTransformer('all-mpnet-base-v2')
# dim = 768  # Dimension for 'all-mpnet-base-v2'
 
# # Set a filename for the pickle file
# pickle_file = 'encoded_vectors.pkl'
 
# # Check if the pickle file exists
# if os.path.exists(pickle_file):
#     # Load vectors from pickle file
#     with open(pickle_file, 'rb') as f:
#         vectors = pickle.load(f)
# else:
#     # Encode the bios and specializations
#     vectors = encoder.encode(df['bio'] + " " + df['specialization'].tolist())
 
#     # Save the vectors to a pickle file for future use
#     with open(pickle_file, 'wb') as f:
#         pickle.dump(vectors, f)
 
# # Create a FAISS index
# index_vec = faiss.IndexFlatL2(dim)
# index_vec.add(vectors)
 

@app.route('/no_lawyers_found')
def no_lawyers_found():
    return render_template('no_lawyers_found.html')
 
 
@app.route('/questionnaire', methods=['GET', 'POST'])
def questionnaire():
    global user_responses  # Access the global responses list
 
    # Load questionnaire structure
    questionnaire = get_questionnaire_structure()
 
    current_question_key = request.args.get('question', 'start')
 
    if current_question_key not in questionnaire:
        return redirect(url_for('thank_you'))
 
    current_question = questionnaire[current_question_key]
 
    if current_question is None:  # Handling invalid question key
        return redirect(url_for('questionnaire', question='start'))
 
    if request.method == 'POST':
        selected_option = request.form.get('option')
 
        if selected_option:
            # Save the user's response to the global list
            user_responses.append(selected_option)
 
            # Find the next question based on the selected option
            answer_key = next((option[1] for option in current_question.options if option[0] == selected_option), None)
 
            # Redirect to the next question based on the answer selected
            if answer_key is not None:
                return redirect(url_for('questionnaire', question=answer_key))
            else:
                # If there is no valid follow-up, redirect to a thank you page or a summary
                return redirect(url_for('thank_you'))
 
    return render_template('questionnaire.html', question=current_question)
 
@app.route('/')
def index():
    lawyer_username = request.cookies.get('lawyer_username')
    user_username = request.cookies.get('username')

    # Check for the presence of cookies
    if lawyer_username:
        # Redirect to the dashboard if lawyer_username cookie is set
        return redirect(url_for('dashboard'))

    # if user_username:
    #     # Redirect to index if user_username cookie is set
    #     return redirect(url_for('index'))
    return render_template('index.html')
 
 
recommended_df_global = None
 
 
@app.route('/submit', methods=['GET', 'POST'])
def submit():
    global pincode, recommended_df_global
   
    if request.method == 'POST':
        # Retrieve form data
        pincode = request.form['pincode']
        requirement_text = request.form['requirement_text']
        gender_filter = request.form['gender_filter']
        fee_filter = request.form['fee_filter']
 
        # Save form data to session
        session['pincode'] = pincode
        session['requirement_text'] = requirement_text
        session['gender_filter'] = gender_filter
        session['fee_filter'] = fee_filter
 
        # Call the on_submit function with pincode and requirement text
        recommended_df = on_submit(pincode, requirement_text)
        # print(f"---------------------------Length of on submit recommended:{len(recommended_df)}--------------------")
 
        # Check if the returned DataFrame is valid
        if isinstance(recommended_df, str) and ("error" in recommended_df.lower() or "invalid" in recommended_df.lower()):
            return render_template('index.html', error_message="Please enter a valid 6 digit pincode.")
 
        if isinstance(recommended_df, pd.DataFrame) and recommended_df.empty:
            return render_template('results.html', message="No lawyers found.")
       
        if isinstance(recommended_df, Response):
        # return redirect(url_for('no_lawyers_found'))
        # return "Response"
            return recommended_df  
       
        recommended_df_global = recommended_df
    else:
        # Handle GET request (sorting)
        if recommended_df_global is None:
            return render_template('index.html', error_message="Please submit the form first.")
   
 
        # Retrieve filtering options from session
        gender_filter = session.get('gender_filter', 'Any')
        fee_filter = session.get('fee_filter', 'No selection')
        sort_by = request.args.get('sort_by', 'No selection')
 
        recommended_df = recommended_df_global.copy()
    # Apply Filters
    if gender_filter != "Any":
        recommended_df = recommended_df[recommended_df['gender'].str.lower() == gender_filter.lower()]
        print(f'Number of rows: {len(recommended_df)}')
    if fee_filter == "Less than 2000":
        recommended_df = recommended_df[recommended_df['consultation_fee'] < 2000]
        print(f'Number of rows: {len(recommended_df)}')
    elif fee_filter == "2000-10000":
        recommended_df = recommended_df[(recommended_df['consultation_fee'] >= 2000) & (recommended_df['consultation_fee'] <= 10000)]
    elif fee_filter == "10000-20000":
        recommended_df = recommended_df[(recommended_df['consultation_fee'] > 10000) & (recommended_df['consultation_fee'] <= 20000)]
    elif fee_filter == "greater than 20000":
        recommended_df = recommended_df[recommended_df['consultation_fee'] > 20000]
 
    # Handle sorting
    sort_by = request.args.get('sort_by', 'No selection')
    if sort_by == "No selection":
        # No need to sort, use current DataFrame
        pass
    elif sort_by == "consultation_fee_asc":
        recommended_df = recommended_df.sort_values(by='consultation_fee', ascending=True)
        print(f'Number of rows: {len(recommended_df)}')
    elif sort_by == "consultation_fee_desc":
        recommended_df = recommended_df.sort_values(by='consultation_fee', ascending=False)
        print(f'Number of rows: {len(recommended_df)}')
    elif sort_by == "ratings_asc":
        recommended_df = recommended_df.sort_values(by='ratings', ascending=True)
        print(f'Number of rows: {len(recommended_df)}')
    elif sort_by == "ratings_desc":
        recommended_df = recommended_df.sort_values(by='ratings', ascending=False)
        print(f'Number of rows: {len(recommended_df)}')
    elif sort_by == "experience_years_asc":
        recommended_df = recommended_df.sort_values(by='experience_years', ascending=True)
        print(f'Number of rows: {len(recommended_df)}')
    elif sort_by == "experience_years_desc":
        recommended_df = recommended_df.sort_values(by='experience_years', ascending=False)
        print(f'Number of rows: {len(recommended_df)}')
    elif sort_by == "reviews_desc":
        recommended_df = recommended_df.sort_values(by='rating_count', ascending=False)
    elif sort_by =="best_reviewed_desc":
        recommended_df = recommended_df.sort_values(by='overall_score', ascending=False)

 
    return render_template('results.html', lawyers=recommended_df, sort_by=sort_by, gender_filter=gender_filter, fee_filter=fee_filter)

@app.route('/results')
def results():
    # Check if the user is logged in through session or cookie
    if 'loggedin' in session or 'username' in request.cookies:
        # Render results here based on stored session or fetched data
        return render_template('results.html', lawyers=recommended_df_global)  # Example
    else:
        # Redirect to login or index if not logged in
        return redirect(url_for('login'))
 
@app.route('/thank_you')
def thank_you():
    global user_responses  # Access the global responses list
    global pincode
 
    gender_filter = session.get('gender_filter', 'Any')
    fee_filter = session.get('fee_filter', 'No selection')
 
    #   # Retrieve filters from the form submission
    # gender_filter = request.form.get('gender_filter', 'Any')
    # fee_filter = request.form.get('fee_filter', 'No selection')
    # print("Gender", gender_filter)
    # print("Fee", fee_filter)
    # Get the last two responses
    last_two_answers = user_responses[-2:] if len(user_responses) >= 2 else user_responses
    last_two_answers.reverse()
    # user_responses.clear()
    # Join last two values into a string
    joined_answers = ' for '.join(last_two_answers) if len(last_two_answers) > 1 else ''.join(last_two_answers)
    new_text = generate_response(joined_answers, prompt_refine.prompt)
    # on_submit(pincode, joined_answers)
 
   
 
    return render_template('thank_you.html', joined_answers=new_text, pincode = pincode, responses = user_responses, gender_filter= gender_filter, fee_filter= fee_filter)


@app.route('/login', methods=['GET', 'POST'])
@app.route('/login/<string:lawyer_id>', methods=['GET', 'POST'])
def login(lawyer_id = None):
    # Check for cookie first
    next_url = request.args.get('next_url')
    # current_url = request.url
    print(f"-----CURRENT URL--------{next_url}")

    if 'username' in request.cookies:
        session['selected_lawyer_id'] = lawyer_id
        print("Session set lawyer id ------------------------", session['selected_lawyer_id'] )
        return redirect(url_for('book_appointment'))

    msg = ''
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
        username = request.form['username']
        password = request.form['password']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM accounts WHERE username = %s', (username,))
        account = cursor.fetchone()
        if lawyer_id is not None and account and check_password_hash(account['password'], password):  # Check hashed password
            session['loggedin'] = True
            session['id'] = account['id']
            session['username'] = account['username']

            # Set a cookie that lasts for 7 days
            resp = make_response(redirect(url_for('book_appointment')))
            expires = datetime.datetime.now() + datetime.timedelta(days=7)  # Cookie expiration
            resp.set_cookie('username', username, expires=expires)  # Store username in cookie
            resp.set_cookie('id', str(account['id']), expires=expires)
            print(f"***********************************id stored{account['id']}")
            return resp
        
        elif lawyer_id is None:
            # next_url = '/results'
            print(f'next_url---------------------------{next_url}------------------')
            if next_url:
                session['loggedin'] = True
                session['id'] = account['id']
                session['username'] = account['username']

                # Set a cookie that lasts for 7 days
                resp = make_response(redirect(next_url))
                expires = datetime.datetime.now() + datetime.timedelta(days=7)  # Cookie expiration
                resp.set_cookie('username', username, expires=expires)  # Store username in cookie
                resp.set_cookie('id', str(account['id']), expires=expires)
                print(f"***********************************id stored{account['id']}")
                return resp
            else:
                # If next_url is not provided, redirect to the default page
                session['loggedin'] = True
                session['id'] = account['id']
                session['username'] = account['username']
                print("-----------INSIDE ELSE______________________________")
                # Set a cookie that lasts for 7 days
                resp = make_response(redirect(url_for('index')))
                expires = datetime.datetime.now() + datetime.timedelta(days=7)  # Cookie expiration
                resp.set_cookie('username', username, expires=expires)  # Store username in cookie
                resp.set_cookie('id', str(account['id']), expires=expires)
                print(f"***********************************id stored{account['id']}")
                return resp

            # session['loggedin'] = True
            # session['id'] = account['id']
            # session['username'] = account['username']

            # # Set a cookie that lasts for 7 days
            # resp = make_response(redirect(url_for('index')))
            # expires = datetime.datetime.now() + datetime.timedelta(days=7)  # Cookie expiration
            # resp.set_cookie('username', username, expires=expires)  # Store username in cookie
            # resp.set_cookie('id', str(account['id']), expires=expires)
            # print(f"***********************************id stored{account['id']}")
            # return resp
            
        else:
            msg = 'Incorrect username/password!'
    return render_template('login.html',lawyer_id = lawyer_id, msg=msg)

@app.route('/logout')
def logout():
    session.pop('loggedin', None)
    session.pop('id', None)
    session.pop('username', None)
    session.pop('lawyer_id',None)

    # Remove the cookie
    resp = make_response(redirect(url_for('index')))
    resp.set_cookie('username', '', expires=0)  # Clear the cookie
    resp.set_cookie('id', '', expires=0)
    return resp

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    # lawyer_id = request.args.get('lawyer_id')
    # print("Lawyer id retrieved in register--------", lawyer_id)
    if request.method == 'GET':
        lawyer_id = request.args.get('lawyer_id')
        session['lawyer_id'] = lawyer_id  # Store in session
        print("Lawyer id stored in session--------", lawyer_id)
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form and 'email' in request.form:
        # lawyer_id = request.args.get('lawyer_id')
        # # session['lawyer_id'] = lawyer_id  
        lawyer_id = session.get('lawyer_id')
        print("Lawyer id stored in session  POST!!!!!!--------", lawyer_id)
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM accounts WHERE username = %s OR email = %s', (username, email))
        account = cursor.fetchone()
        if account:
            msg = 'Account already exists!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
        elif not re.match(r'[A-Za-z0-9]+', username):
            msg = 'Username must contain only letters and numbers!'
        elif not username or not password or not email:
            msg = 'Please fill out the form!'
        else:
            print("inside else of register ----------")
            hashed_password = generate_password_hash(password)  # Hash the password
            cursor.execute('INSERT INTO accounts (username, password, email) VALUES (%s, %s, %s)', (username, hashed_password, email))  # Ensure correct syntax
            mysql.connection.commit()
            msg = 'You have successfully registered!'
            # flash('You have successfully registered! You can now log in.')
            # return redirect(url_for('login', lawyer_id= lawyer_id, msg = msg))
            return render_template('login.html',lawyer_id = lawyer_id, msg=msg)
    return render_template('register.html', msg=msg)

@app.route('/book_appointment')
def book_appointment():
    lawyer_id = session.get('selected_lawyer_id')
    print(f'***************************Lawyer ID: {lawyer_id} ***************************')
    # Check if user is logged in, or check the cookie
    if 'loggedin' in session or 'username' in request.cookies:
        username = request.cookies.get('username')
        user_id = request.cookies.get('id')
        print(f'***************************Lawyer ID 2: {lawyer_id} ***************************')
        # Alternatively, you can just access user info from the cookie directly if necessary
        return render_template('book_apoint.html', lawyer_id= lawyer_id, username = username ,id= user_id)
    else:
        return redirect(url_for('login', lawyer_id=lawyer_id))
    
    
@app.route('/submit_appointment', methods=['POST'])
def submit_appointment():
    lawyer_id = request.form['lawyer_id']
    user_id = request.form['user_id']
    date = request.form['date']
    time = request.form['time']
    name = request.form['name']
    contact = request.form['contact']
    description = request.form['description']

    username = request.cookies.get('username')
    user_id = request.cookies.get('id')
    
    print(date)
    print(time)

    dt = datetime.datetime.strptime(time, "%I:%M %p")
    sql_time = dt.strftime("%H:%M:%S")

    print(sql_time) 

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    try:
        print(f"*****************Trying to insert into SQL***********************")
        cursor.execute(
            'INSERT INTO appointments (lawyer_id, user_id, appointment_date, appointment_time, name, contact, description) VALUES (%s, %s, %s, %s, %s, %s, %s)',
            (lawyer_id, user_id, date, sql_time, name, contact, description)
        )
        mysql.connection.commit()
        print(f"*****************Trying to insert into SQL 2***********************")
        cursor.close()
        print(f"*****************Trying to insert into SQL 3***********************")
        return render_template('book_apoint.html', success_message = "Your consultation appointment is sent for approval! Get back in few hours to check the status under the profiles tab.",lawyer_id = lawyer_id, id = user_id, username=username )  # Redirect or show success message
    except Exception as e:
        print(f"Error occurred: {e}")
        return render_template('index.html', error_message="An error occurred while submitting your appointment.")

############# LAWYER SIDE #####################

# Render the index page
@app.route('/index_lawyer', methods=['GET'])
def index_lawyer():
    return render_template('index_lawyer.html')

# Render the form page
@app.route('/form', methods=['GET'])
def form():
    data = {}
    return render_template('lawyer_form.html', data=data)

# Render the upload page
@app.route('/upload', methods=['GET'])
def upload():
    return render_template('upload.html')

# Handle the upload form submission
@app.route('/upload-resume', methods=['POST'])
def upload_resume():
    resume_file = request.files['resume']
    resume_file.save('resume.pdf')
    data = extract_data_from_resume('resume.pdf')
    return render_template('lawyer_form.html', data=data)

# Handle the form submission
@app.route('/submit_lawyer', methods=['POST'])
def submit_lawyer():
    data = request.form
    pincode = data['pincode']
    lat_lon = get_latitude_longitude(pincode)
 
    if lat_lon:
        latitude, longitude = lat_lon
    else:
        latitude = None
        longitude = None
 
    data_dict = dict(data)
    print(f'****************Data Dict 1************************{data_dict}')
    data_dict['latitude'] = latitude
    data_dict['longitude'] = longitude
 
    # Generate a random rating between 2 and 5 (1 decimal)
    rating = round(random.uniform(2, 5), 1)
    data_dict['rating'] = rating
 
    # Generate a new lawyer ID
    lawyer_id = calculate_lawyer_id()
    data_dict['lawyer_id'] = lawyer_id
 
    # Calculate the total years of experience
    # employment_details = extract_data_from_resume('resume.pdf')
    # total_experience_years = calculate_total_experience(employment_details['employment_details'])
    total_experience_years = calculate_total_experience(data['employment_details'])
    data_dict['total_experience_years'] = total_experience_years
    print(f'******************************Total Exp Years:{total_experience_years}*************************')
    # Generate a bio
    # data = extract_data_from_resume('resume.pdf')
    bio = data['bio']
    data_dict['bio'] = bio
    print(f'****************Data Dict 2************************{data_dict}')
 
    print(f"*******************************************{data_dict['education_history']}*****************************************************")
    education_history = data_dict['education_history']
    # Remove \r and \n
    education_history = ", ".join(line.strip().lstrip("- ") for line in education_history.splitlines() if line.strip())
 
    print(f"*******************************************{education_history}*****************************************************")
    data_dict['education_history'] = education_history
 
 
 
 
    phone_number = data_dict.get('phone_number', '')
    phone_number = ''.join(char for char in phone_number if char.isdigit())
    data_dict['phone_number'] = phone_number
 
    # Remove comma from consultation fees
    # consultation_fees = data_dict.get('consultation_fees', '')
    # consultation_fees = consultation_fees.replace(',', '')
    # data_dict['consultation_fees'] = consultation_fees
 
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
   
    # Insert the data into the table
    cursor.execute('''
        INSERT INTO lawyer (
            name,
            email,
            phone_number,
            specialization,
            education_history,
            associations,
            languages,
            consultation_fee,
            gender,
            pin_code,
            location,
            latitude,
            longitude,
            ratings,
            lawyer_id,
            experience_years,
            bio
        ) VALUES (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s
        )
    ''', (
        data_dict.get('full_name', ''),
        data_dict.get('email_id', ''),
        data_dict.get('phone_number', ''),
        data_dict.get('specialization_category', ''),
        data_dict.get('education_history', ''),
        data_dict.get('bar_association', ''),
        data_dict.get('languages', ''),
        data_dict.get('consultation_fees', '').replace(',', ''), # Convert to float
        data_dict.get('gender', ''),
        int(data_dict.get('pincode', 0)), # Convert to int
        data_dict.get('location', ''),
        float(data_dict.get('latitude', 0.0)), # Convert to float
        float(data_dict.get('longitude', 0.0)), # Convert to float
        float(data_dict.get('rating', 0.0)), # Convert to float
        data_dict.get('lawyer_id', ''),
        float(data_dict.get('total_experience_years', 0.0)), # Convert to float
        data_dict.get('bio', '')
    ))
 
    # Commit the changes and close the connection
    mysql.connection.commit()
    cursor.close()
 
 
    # Store the data in a JSON file
    with open('output.json', 'w') as f:
        json.dump(data_dict, f)

    return redirect(url_for('lawyer_details'))
    # return jsonify({'message': 'Lawyer details submitted successfully', 'latitude': latitude, 'longitude': longitude, 'lawyer_id': lawyer_id, 'rating': rating, 'total_experience_years': total_experience_years, 'bio': bio}), 200

@app.route('/lawyer_details/')
def lawyer_details():
    # Assuming you will fetch these details from session or previous API call
    # Mockup data, you should replace it with actual logic to fetch the real data
    # Store the data in a JSON file
    with open('output.json', 'r') as f:
        info = json.load(f)
    lawyer_data = {
        'latitude': info.get('latitude', None),
        'longitude': info.get('longitude', None),
        'lawyer_id': info.get('lawyer_id', None),
        'rating': info.get('rating', None), 
        'total_experience_years': info.get('total_experience_years', None),
        'bio': info.get('bio', None)
    }
    
    return render_template('lawyer_details.html', lawyer=lawyer_data)

@app.route('/register_lawyer', methods=['GET', 'POST'])
def register_lawyer():
    msg = ''
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form and 'email' in request.form:
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Check if the username or email already exists
        cursor.execute('SELECT * FROM accounts_lawyer WHERE username = %s OR email = %s', (username, email))
        account = cursor.fetchone()
        
        if account:
            msg = 'Account already exists!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):  # Validate email
            msg = 'Invalid email address!'
        elif not re.match(r'[A-Za-z0-9]+', username):  # Validate username
            msg = 'Username must contain only letters and numbers!'
        elif not username or not password or not email:  # Ensure fields are filled
            msg = 'Please fill out the form!'
        else:
            # Hash the password and insert new user into the database
            hashed_password = generate_password_hash(password)  
            cursor.execute('INSERT INTO accounts_lawyer (username, password, email) VALUES (%s, %s, %s)', (username, hashed_password, email)) 
            mysql.connection.commit()
            success_msg = 'You have successfully registered!'
            return render_template('login_lawyer.html', success_msg=success_msg)  # Redirect to login
        
    return render_template('register_lawyer.html', msg=msg)

# Login Route
@app.route('/login_lawyer', methods=['GET', 'POST'])
def login_lawyer():

    if 'lawyer_username' in request.cookies:
        username = request.cookies.get('lawyer_username')
        
        # session['username'] = username
        print("Session set username------------------------", username)
        return redirect(url_for('dashboard'))
 
    msg = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Check if the username exists in the accounts table
        cursor.execute('SELECT * FROM accounts_lawyer WHERE username = %s', (username,))
        account = cursor.fetchone()
        
        if account and check_password_hash(account['password'], password):  # Check hashed password
            # Get email from the lawyer table using the account ID
            cursor.execute('SELECT * FROM lawyer WHERE email = %s', (account['email'],))
            lawyer = cursor.fetchone()
            if lawyer:
                # Set session variables
                session['loggedin'] = True
                session['lawyer_id'] = lawyer['lawyer_id']
                session['email'] = lawyer['email']

                
                # Set a cookie that lasts for 7 days
                resp = make_response(redirect(url_for('dashboard')))  # Redirect to dashboard
                expires = datetime.datetime.now() + timedelta(days=7)
                resp.set_cookie('lawyer_username', username, expires=expires)  # Store username in cookie
                # resp.set_cookie('email', email, expires=expires)
                return resp
            else:
                resp = make_response(redirect(url_for('index_lawyer')))
                expires = datetime.datetime.now()+ timedelta(days=7)
                resp.set_cookie('lawyer_username', username, expires=expires) 
                return resp
        else:
            msg = 'Incorrect username/password!'

    return render_template('login_lawyer.html', msg=msg)

# Dashboard Route
# Dashboard Route
@app.route('/dashboard/', methods=['GET'])
def dashboard():
    if 'loggedin' in session or 'lawyer_username' in request.cookies:
        username = request.cookies.get('lawyer_username')
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT email FROM accounts_lawyer WHERE username = %s', (username,))
        email = cursor.fetchone()['email']
        print("email-----------------", email)
        session['email'] = email 
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        # Fetch lawyer details corresponding to the email
        cursor.execute('SELECT * FROM lawyer WHERE email = %s', (email,))
        lawyer = cursor.fetchone()
        print("lawyer details----------", lawyer)
        print("lawyer id************************************", lawyer['lawyer_id'])
        lawyer_id = lawyer['lawyer_id']

        cursor.execute('SELECT * FROM appointments WHERE lawyer_id = %s', (lawyer_id,))
        appointments = cursor.fetchall()
        print(f"lawyer appointment for{lawyer_id}----------{appointments}")
        cursor.close()

        return render_template('dashboard.html', lawyer=lawyer, appointments=appointments)
    else:
        return redirect(url_for('login_lawyer'))

# Function to log out
@app.route('/logout_lawyer/')
def logout_lawyer():
    session.pop('loggedin', None)
    session.pop('email', None)
    session.pop('lawyer_username', None)
 
    # Remove the cookie
    resp = make_response(redirect(url_for('index')))
    resp.set_cookie('lawyer_username', '', expires=0)  # Clear the cookie
    resp.set_cookie('email', '', expires=0)
    return resp

# Function to log out
@app.route('/accept_appointment/<string:id>', methods=['GET','POST'])
def accept_appointment(id):
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('UPDATE appointments SET approved = 1 WHERE id = %s', (id,))
    mysql.connection.commit()
    print(f"Appointment with id {id} has been approved")
    cursor.close()
    return redirect(url_for('dashboard'))

@app.route('/reject_appointment/<string:id>', methods=['GET','POST'])
def reject_appointment(id):
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('UPDATE appointments SET rejected = 1 WHERE id = %s', (id,))
    mysql.connection.commit()
    print(f"Appointment with id {id} has been rejected")
    cursor.close()
    return redirect(url_for('dashboard'))   


@app.route('/cancel_appointment/<string:id>', methods=['GET','POST'])
def cancel_appointment(id):
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('UPDATE appointments SET cancelled = 1 WHERE id = %s', (id,))
    mysql.connection.commit()
    print(f"Appointment with id {id} has been cancelled")
    cursor.close()
    return redirect(url_for('user_dashboard'))  

@app.route('/fetch_approved_time_slots', methods=['POST'])
def fetch_approved_time_slots():
    lawyer_id = session.get('selected_lawyer_id')
    data = request.get_json()
    year = data['year']
    month = data['month']
    date = data['date']
    selected_date = f"{year}-{month:02d}-{date:02d}"
    print(f"Selected date: {selected_date}")

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT appointment_time FROM appointments WHERE appointment_date = %s AND approved = 1 AND lawyer_id = %s', (selected_date,lawyer_id,))
    booked_appointments = cursor.fetchall()
    print(f"Booked appointments: {booked_appointments}")
    print(f"Number of booked appointments: {len(booked_appointments)}")

    approved_time_slots_list = [row['appointment_time'] for row in booked_appointments]
    print(f"Approved time slots: {approved_time_slots_list}")
    # Calculate hours and minutes
    list_time = []
    for slot in approved_time_slots_list:
        hours = slot.seconds // 3600
        minutes = (slot.seconds // 60) % 60

        # Format as HH:MM
        time_string = f"{hours:02d}:{minutes:02d}"
        list_time.append(time_string)
        print(time_string)
    cursor.close()

    return jsonify({'approvedTimeSlots': list_time})


@app.route('/user_dashboard/', methods = ['GET','POST'])
def user_dashboard():
    if 'loggedin' in session or 'username' in request.cookies:
        username = request.cookies.get('username')
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM accounts WHERE username = %s', (username,))
        user_data = cursor.fetchone()
        print("USER DATA-----------------", user_data)
        
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        # Fetch lawyer details corresponding to the email
        cursor.execute('SELECT * FROM appointments WHERE user_id = %s', (user_data['id'],))
        user_appointments = cursor.fetchall()
        print(f"user appointments details{user_data['id']}----------user_appointments")
        print("user id************************************", user_data['id'])

        cursor.close()

        return render_template('user_dashboard.html', user_data = user_data, appointments=user_appointments)
    else:
        return redirect(url_for('login'))
    
message_history = []
# Load vector stores from file
file_path = 'vector_index_combined.pkl'
if os.path.exists(file_path):
    with open(file_path, 'rb') as f:
        vector_combined = pickle.load(f)
        
@app.route('/chatbot_index')
def chatbot_index():
    return render_template('chatbot_index.html', messages=message_history)
 
import concurrent.futures
@app.route('/ask', methods=['POST'])
def ask():
   
 
    user_message = request.json.get('message')
    if 'message_history' not in session:
        session['message_history'] = []
 
    # Use ThreadPoolExecutor to run similarity searches
    query = user_message
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future_bns = executor.submit(similarity_search_data, vector_combined['bns'], query)
        future_ipc = executor.submit(similarity_search_data, vector_combined['ipc'], query)
        future_coi = executor.submit(similarity_search_data, vector_combined['coi'], query)
        future_company = executor.submit(similarity_search_data, vector_combined['company'], query)
        future_custom = executor.submit(similarity_search_data, vector_combined['custom'], query)
        future_criminal = executor.submit(similarity_search_data, vector_combined['criminal'], query)
        future_copyright = executor.submit(similarity_search_data, vector_combined['copyright'], query)
        future_labour = executor.submit(similarity_search_data, vector_combined['labour'], query)
 
        results_bns = future_bns.result()
        results_ipc = future_ipc.result()
        results_coi = future_coi.result()
        results_company = future_company.result()
        results_custom = future_custom.result()
        results_criminal = future_criminal.result()
        results_copyright = future_copyright.result()
        results_labour = future_labour.result()
 
    # Prepare context for LLM query
    context_bns = docs2str(results_bns)
    context_ipc = docs2str(results_ipc)
    context_coi = docs2str(results_coi)
    context_company = docs2str(results_company)
    context_custom = docs2str(results_custom)
    context_criminal = docs2str(results_criminal)
    context_copyright = docs2str(results_copyright)
    context_labour = docs2str(results_labour)
 
    # Combine contexts for LLM query
    combined_context = (
        f"BNS Context:\n{context_bns}\n\n"
        f"IPC Context:\n{context_ipc}\n\n"
        f"Constitution of India Context:\n{context_coi}\n\n"
        f"Companies Act Context:\n{context_company}\n\n"
        f"Custom Act Context:\n{context_custom}\n\n"
        f"Criminal Law Context:\n{context_criminal}\n\n"
        f"Copyright Law Context:\n{context_copyright}\n\n"
        f"Labour Law Context:\n{context_labour}\n\n"
    )
 
    # Add to message history, using the combined context
    session['message_history'].append({"role": "user", "content": user_message})
    session['message_history'].append({"role": "assistant", "content": combined_context})
   
    # IMPORTANT:  Construct the history for the LLM
    history = "\n".join(f"{msg['role'].capitalize()}: {msg['content']}" for msg in session['message_history'])
 
   
    try:
        # Update history with LLM response
        final_answer = query_llm(history, user_message)
        session['message_history'].append({"role": "assistant", "content": final_answer})
        return jsonify({'response': final_answer})
    except Exception as e:
        return jsonify({'error': f"Error: {e}"}), 500

if __name__ == '__main__':
    app.run(debug=False)