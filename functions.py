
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
import datetime
from nltk.sentiment import SentimentIntensityAnalyzer 
import json
import re
from pdfminer.high_level import extract_text
import google.generativeai as genai
from datetime import datetime , timedelta
import requests
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re
import random
import os
import pickle
from flask import Flask, render_template, request, jsonify, Response, session
from langchain_core.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.chains import LLMChain
from langchain_google_genai import ChatGoogleGenerativeAI
import markdown
from langchain.memory import ConversationBufferWindowMemory
import time
import asyncio



app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key in production

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'  # Enter your MySql password 
app.config['MYSQL_DB'] = 'world'

mysql = MySQL(app)

# Set up the Google AI API
GOOGLE_KEY_API ='AIzaSyBOCJMZhdZnD87jHqRtwTNnJktY08TbdjY'
genai.configure(api_key=GOOGLE_KEY_API)

# Initialize the GenerativeModel
model = genai.GenerativeModel('gemini-1.5-flash')
# Load the CSV data
df = pd.read_csv('final_lat_long.csv')
print(f"____________________________________________________************{len(df)}")
user_responses = []
# Initialize the SentenceTransformer
encoder = SentenceTransformer('all-mpnet-base-v2')
dim = 768  # Dimension for 'all-mpnet-base-v2'
 
# Set a filename for the pickle file
pickle_file = 'encoded_vectors.pkl'
 
# Check if the pickle file exists
if os.path.exists(pickle_file):
    # Load vectors from pickle file
    with open(pickle_file, 'rb') as f:
        vectors = pickle.load(f)
else:
    # Encode the bios and specializations
    vectors = encoder.encode(df['bio'] + " " + df['specialization'].tolist())
 
    # Save the vectors to a pickle file for future use
    with open(pickle_file, 'wb') as f:
        pickle.dump(vectors, f)
 
# Create a FAISS index
index_vec = faiss.IndexFlatL2(dim)
index_vec.add(vectors)
 
 
def fetch_lawyers_with_review_counts():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    query = '''
        SELECT l.name,l.bio,l.ratings,l.specialization,l.experience_years,l.phone_number,l.email,l.education_history,l.associations,l.languages,l.consultation_fee,l.gender,l.lawyer_id,l.pin_code,l.latitude,l.longitude,l.location, COUNT(r.review_id) AS review_count
        FROM lawyer l
        LEFT JOIN review r ON l.lawyer_id = r.lawyer_id
        GROUP BY l.name,l.bio,l.ratings,l.specialization,l.experience_years,l.phone_number,l.email,l.education_history,l.associations,l.languages,l.consultation_fee,l.gender,l.lawyer_id,l.pin_code,l.latitude,l.longitude,l.location
    '''
    cursor.execute(query)
    lawyers_with_reviews = cursor.fetchall()
    cursor.close()
    return pd.DataFrame(lawyers_with_reviews)


# def review_sentiment_score():
#     cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

#     # Query to fetch notes and lawyer ids
#     # query = "SELECT lawyer_id, review_text FROM review"
#     query= "SELECT l.*, GROUP_CONCAT(r.review_text SEPARATOR ' ') AS review_texts, COUNT(r.review_id) AS review_count FROM lawyers_data l LEFT JOIN review r ON l.lawyer_id = r.lawyer_id GROUP BY l.lawyer_id"
#     cursor.execute(query)
#     reviews_fetched = cursor.fetchall()
#     reviews_data_df= pd.DataFrame(reviews_fetched)
#     reviews_data_df['sentiment_score'] = reviews_data_df['review_text'].apply(
#     lambda text: sia.polarity_scores(text)['compound'] if isinstance(text, str) and text.strip() else 0
# )
#     mean_sentiment_scores = reviews_data_df.groupby('lawyer_id')['sentiment_score'].mean().reset_index()
#     mean_sentiment_scores.rename(columns={'sentiment_score': 'mean_sentiment_score'}, inplace=True)
#     print("with review----------")
#     cursor.close()


import pandas as pd
import MySQLdb
from nltk.sentiment import SentimentIntensityAnalyzer
from flask_mysqldb import MySQL

def review_sentiment_score():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    # Fetch concatenated review texts and lawyer ids
    query = """SELECT l.lawyer_id, GROUP_CONCAT(r.review_text SEPARATOR ' ') AS review_texts
               FROM lawyer l 
               LEFT JOIN review r ON l.lawyer_id = r.lawyer_id
               GROUP BY l.lawyer_id"""
    cursor.execute(query)
    reviews_fetched = cursor.fetchall()
    
    reviews_data_df = pd.DataFrame(reviews_fetched)
    
    # Calculate sentiment scores
    sia = SentimentIntensityAnalyzer()
    reviews_data_df['sentiment_score'] = reviews_data_df['review_texts'].apply(
        lambda text: sia.polarity_scores(text)['compound'] if isinstance(text, str) and text.strip() else 0
    )
    
    # Calculate mean sentiment score
    mean_sentiment_scores = reviews_data_df.groupby('lawyer_id')['sentiment_score'].mean().reset_index()
    mean_sentiment_scores.rename(columns={'sentiment_score': 'mean_sentiment_score'}, inplace=True)

    # Fetch average rating and count of ratings for each lawyer
    ratings_query = """SELECT lawyer_id, AVG(rating) AS avg_rating, COUNT(rating) AS rating_count
                       FROM review
                       GROUP BY lawyer_id"""
    cursor.execute(ratings_query)
    ratings_fetched = cursor.fetchall()
    
    ratings_data_df = pd.DataFrame(ratings_fetched)
    print(f'**********************Ratings DF*****************{ratings_data_df}')
    print(f'**********************Mean SENTIMENT DF*****************{mean_sentiment_scores}')

    # Merge mean sentiment scores with average rating and count of ratings
    overall_data_df = pd.merge(mean_sentiment_scores, ratings_data_df, on='lawyer_id', how='outer')
    overall_data_df['avg_rating'] = overall_data_df['avg_rating'].astype(float)
    overall_data_df['mean_sentiment_score'] = overall_data_df['mean_sentiment_score'].astype(float)
    # Calculate overall score
    overall_data_df['overall_score'] = overall_data_df['avg_rating'] + overall_data_df['mean_sentiment_score'] * 10 \
                                        + (overall_data_df['rating_count'] / 10)  # Adjusting weights as needed


    print(f'******************Overall DF SENTIMENT***************{overall_data_df}')
    cursor.close()
    
    return overall_data_df






def get_city_by_pincode(pincode):
    url = f"https://api.postalpincode.in/pincode/{pincode}"
    response = requests.get(url)
   
    if response.ok:
        data = response.json()
        if data and data[0]['Status'] == 'Success':
            district = data[0]['PostOffice'][0]['District']
            state = data[0]['PostOffice'][0]['State']
       
            city = normalize_city_name(district)
           
            return f"City: {city}, State: {state}"
        else:
            return "Invalid Pincode or No Data Found"
    else:
        return "Error Fetching Data"
 
def normalize_city_name(district):
    # Replace spaces and handle direction keywords
    direction_keywords = ['North', 'South', 'East', 'West', 'Central']  
    parts = district.split(' ')
    city_parts = [part for part in parts if part not in direction_keywords]
 
    # Join and remove spaces between parts
    city_name = ''.join(city_parts)
    return city_name
 
 
 
def on_submit(pincode, requirement_text):
    result = get_city_by_pincode(pincode).lower()
    print(result)
    if "error" in result or "invalid" in result:
        return result
        # return render_template('index.html', error_message="Please enter a valid  pincode.")
    else:
        print(result)
        # Process the requirement text
        lawyers_df = fetch_lawyers_with_review_counts()
        print("new counted df-------", lawyers_df)

        mean_sentiment_scores_df = review_sentiment_score()
        print("mean sentiment df ------------", mean_sentiment_scores_df)
        
        vec = encoder.encode(requirement_text)
        svec = np.array(vec).reshape(1, -1)
        distances, I = index_vec.search(svec, k=250)
        max_distance = 1
        valid_indices = np.where((distances[0] >= 0) & (distances[0] <= max_distance))[0]
 
        if valid_indices.size > 0:  # Check if there are valid indices
            input_text = generate_response(requirement_text, prompt_refine.prompt)
            print(input_text)
            vec = encoder.encode(input_text)
            svec = np.array(vec).reshape(1, -1)
            distances, I = index_vec.search(svec, k=250)
            valid_indices = np.where((distances[0] >= 0) & (distances[0] <= max_distance))[0]
 
        if valid_indices.size > 0:
            valid_distances = distances[0][valid_indices]
            valid_indices = I[0][valid_indices]
 
            I_list = valid_indices.tolist()
            valid_distances = valid_distances.tolist()
            distances = np.array(valid_distances)
            max_distance = max(valid_distances)
 
            def calculate_scores(distances, max_distance):
                scaled_scores = (max_distance - distances) / max_distance
                return scaled_scores
 
            scores = calculate_scores(distances, max_distance)
            sp_score_list = scores.tolist()
            # sp_dict = dict(zip(I_list, sp_score_list))
 
            input_string = result
            city_name, state_name = input_string.split(", ")
            city = city_name.split(": ")[1]
            state = state_name.split(": ")[1]
            print("City and State",city,state)
 
            def get_lat_lon(city, state):
                url = f"https://nominatim.openstreetmap.org/search?city={city}&state={state}&country=India&format=json&addressdetails=1"
                headers = {
                    'User-Agent': 'GeocodingScript/1.0 (no-website.com)'  # Placeholder User-Agent
                }
                response = requests.get(url, headers=headers)
 
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        latitude = data[0]['lat']
                        longitude = data[0]['lon']
                        return (latitude, longitude)
                    else:
                        return None
                else:
                    return None
 
            user_coordinates = get_lat_lon(city, state)
            user_lat, user_long = user_coordinates if user_coordinates else (None, None)
 
            lat_list = [df.loc[i]['latitude'] for i in I_list]
            long_list = [df.loc[i]['longitude'] for i in I_list]
 
            distances_from_user = []
            user_location = (user_lat, user_long)
 
            for i in range(len(lat_list)):
                lawyer_location = (lat_list[i], long_list[i])
                distances = distance(user_location, lawyer_location).km
                distances_from_user.append(distances)
 
            distances = np.array(distances_from_user)
            if len(distances) == 0:
                return None  # No lawyers found
 
            max_distance = max(distances)
            scores = calculate_scores(distances, max_distance)
 
            location_score_list = scores.tolist()
 
            final_normalised_list = [0.8 * location_score_list[i] + 0.4 * sp_score_list[i] for i in range(len(location_score_list))]
            score_normalised_dict = {I_list[i]: final_normalised_list[i] for i in range(len(I_list))}
 
            sorted_normalised_dict = dict(sorted(score_normalised_dict.items(), key=lambda item: item[1], reverse=True))
            print(f"---------------------------Length of sorted:{len(sorted_normalised_dict)}--------------------")
            recommended_df = df.iloc[list(sorted_normalised_dict.keys())]
            print(f"---------------------------Length of recommended:{len(sorted_normalised_dict)}--------------------")
            print(recommended_df)
             # Merging 'review_count' from lawyers_df to recommended_df based on 'lawyer_id'
            # recommended_df = recommended_df.merge(lawyers_df[['lawyer_id', 'review_count']], on='lawyer_id', how='left')
            # adding sentiment scores 
            recommended_df= recommended_df.merge(mean_sentiment_scores_df[['lawyer_id', 'avg_rating', 'rating_count', 'mean_sentiment_score', 'overall_score']], on='lawyer_id', how='left')
            recommended_df['overall_score'].fillna(0, inplace=True)
            # print(recommended_df)
            print("new merged Overall score DF---------", recommended_df.sort_values(by='overall_score'))
            
            return recommended_df
        else:
            return redirect(url_for('no_lawyers_found'))  # Use the redirect response
 
class Chain:
    def __init__(self, model, prompts):
        self.model = model
        self.prompts = prompts

    def run(self, input_text):
        response = input_text
        for prompt in self.prompts:
            response = self.generate_response(response, prompt)
        return response

    def generate_response(self, input_text, prompt):
        response = self.model.generate_content(f'{input_text} {prompt}')
        return response.text

def extract_text_from_pdf(pdf_path):
    return extract_text(pdf_path)

def calculate_total_experience(employment_details):
    total_years = 0
    current_year = datetime.now().year

    for job in employment_details:
        years = job['years']
        start_year, end_year = years.split(' - ')

        if end_year.strip() == 'current':
            end_year = current_year  
        else:
            end_year = int(end_year.strip())

        start_year = int(start_year.strip())

        total_years += (end_year - start_year)

    return total_years


def increment_lawyer_id(last_lawyer_id):
    # Extract the numeric part from the last lawyer ID
    numeric_part = re.search(r'\d+', last_lawyer_id).group()
    
    # Increment the numeric part by one
    incremented_numeric_part = str(int(numeric_part) + 1).zfill(len(numeric_part))
    
    # Extract the non-numeric part from the last lawyer ID
    non_numeric_part = re.sub(r'\d+', '', last_lawyer_id)
    
    # Concatenate the non-numeric part with the incremented numeric part
    new_lawyer_id = non_numeric_part + incremented_numeric_part
    print(f'***New lawyer id:{new_lawyer_id}***')
    return new_lawyer_id


def calculate_lawyer_id():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    query = '''
        SELECT lawyer_id FROM lawyer ORDER BY `index` DESC LIMIT 1;
    '''
    cursor.execute(query)
    last_lawyer_id = cursor.fetchall()
    cursor.close()
    print(f"Last Lawyer id: {last_lawyer_id}")

     # Extract the last lawyer ID from the query result
    last_lawyer_id = last_lawyer_id[0]['lawyer_id']
    
    # Increment the last lawyer ID by one
    new_lawyer_id = increment_lawyer_id(last_lawyer_id)
    # Return the updated data
    return new_lawyer_id

def extract_data_from_resume(resume_path):

    global bio,total_experience_years
    # Define the prompts
    prompt1 = '''
        You are an AI bot designed to act as a professional for parsing resumes. You are given with resume and your job is to extract the following information from the resume:
        1. full name
        2. email id
        3. linkedin id
        4. phone number
        5. specialization category : Only one
        6. employment details
        7. education history: Mention univeristies and the course they did.
        8. Bar Association: Mention the asssociaion in which they are part of.
        9. Languages: Languages spoken
        10. Consultation fees: if mentioned else null
        11. Gender
        12. Pincode
        13. Location
        Give the extracted information in json format only
    '''

    prompt2 = '''
        You are an AI bot designed to act as a professional for parsing resumes. You are given with resume and your job is to extract the information from the resume and make a two line bio that defines the lawyer overall and include their achievements if required.
        Do not include any nouns or pronouns to start the sentence.
        Mention more specialization categories and case history.
        Do not include any rating.
    '''

    # Extract text from PDF
    resume_data = extract_text_from_pdf(resume_path)

    # Define the Chain
    chain = Chain(model, [prompt1, prompt2])

    # Run the chain
    responses = []
    response = resume_data
    for prompt in [prompt1, prompt2]:
        response = chain.generate_response(response, prompt)
        responses.append(response)
    chain_list = responses

    # Extract the JSON from the first response
    json_string = re.search(r'```json\n(.*?)```', chain_list[0], re.DOTALL).group(1)

    # Load the JSON
    data = json.loads(json_string)

    # Extract education history
    education_history = []
    if 'education_history' in data:
        for item in data['education_history']:
            university = ''
            course = ''
            if isinstance(item, dict):
                if 'university' in item:
                    university = item['university']
                if 'course' in item or 'degree' in item:
                    if 'course' in item:
                        course = item['course']
                    else:
                        course = item['degree']
            elif isinstance(item, str):
                match = re.search(r'([A-Za-z\s]+), ([A-Za-z\s,\.]+)', item)
                if match:
                    university = match.group(1).strip()
                    course = match.group(2).strip()
            education_history.append(f'{university}: {course}')

    data['education_history'] = education_history

    # Calculate the total years of experience
    total_experience_years = calculate_total_experience(data['employment_details'])

    # Add the bio and total years of experience to the data
    data['bio'] = chain_list[1]
    bio = data['bio']
    data['total_experience_years'] = total_experience_years
    lawyer_id = calculate_lawyer_id()
    data['lawyer_id'] = lawyer_id
    print(f"*****************Data************{data}")
    return data



def get_city_by_pincode(pincode):
    url = f"https://api.postalpincode.in/pincode/{pincode}"
    response = requests.get(url)
   
    if response.ok:
        data = response.json()
        if data and data[0]['Status'] == 'Success':
            district = data[0]['PostOffice'][0]['District']
            state = data[0]['PostOffice'][0]['State']
       
            city = normalize_city_name(district)
           
            return f"City: {city}, State: {state}"
        else:
            return "Invalid Pincode or No Data Found"
    else:
        return "Error Fetching Data"
 
def normalize_city_name(district):
    # Replace spaces and handle direction keywords
    direction_keywords = ['North', 'South', 'East', 'West', 'Central']  
    parts = district.split(' ')
    city_parts = [part for part in parts if part not in direction_keywords]
 
    # Join and remove spaces between parts
    city_name = ''.join(city_parts)
    return city_name

def get_lat_lon(city, state):
    url = f"https://nominatim.openstreetmap.org/search?city={city}&state={state}&country=India&format=json&addressdetails=1"
    headers = {
        'User-Agent': 'GeocodingScript/1.0 (no-website.com)'  # Placeholder User-Agent
    }
    response = requests.get(url, headers=headers)
 
    if response.status_code == 200:
        data = response.json()
        if data:
            latitude = data[0]['lat']
            longitude = data[0]['lon']
            return (latitude, longitude)
        else:
            return None
    else:
        return None

def get_latitude_longitude(pincode):
    city_state = get_city_by_pincode(pincode)
    if "Invalid Pincode" in city_state or "Error Fetching Data" in city_state:
        return None
    city_state_parts = city_state.split(", ")
    city = city_state_parts[0].split(": ")[1]
    state = city_state_parts[1].split(": ")[1]
    return get_lat_lon(city, state)



# Set API key
os.environ["GOOGLE_API_KEY"] = "AIzaSyBOCJMZhdZnD87jHqRtwTNnJktY08TbdjY"
 
# Initialize the LLM model
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
 

 
# Initialize message history

 
# Define the LLM prompt template
prompt_template = PromptTemplate(
    input_variables=['history', 'context_question'],
    template="""You are a friendly and knowledgeable legal assistant that answers questions using the legal knowledge. Answer the question directly without introductory phrases.Greet only when the user says hello or greets you do not do it on your own .
    If the query is not related to any legal context, Then answer it by giving this response: "I'm sorry, but I cannot provide assistance with that question as it falls outside my scope of legal queries."
    If the query has relation with legal matter, First answer it in one line according to your own knolwgde and then use the Bharatiya Nyaya Sanhita (BNS), Indian Penal Code (IPC) and other legal documents such as labour acts, constituition of india, Companies act, Copyright rules, criminal law act, custom act from the reference details provided below in a pointwise manner only.
    Provide case studies from India  only wherever asked from your own knowledge just make sure they are real and not made up .
    If the query contains two or more different questions, answer them individually.
    Make sure to respond in clear, complete sentences.
    Since you're talking to a non-technical audience, break down complex concepts
    and keep the tone approachable and easy to understand.
    If the passage doesn't relate to the question, feel free to ignore it. Answer only the necessary details.
    **At Start, Mention the relevant Sections , the document and page number  they are from (source and page). Mention page number with each resource. **Always** Provide sources hyperlinks as provided below along with the response  **
    **Give basic advice on what to do next in terms of legal approach.**
    {history}
{context_question}
Answer: """
)
 
# Create the LLM chain with memory
chain = LLMChain(
    llm=llm,
    prompt=prompt_template,
    memory=ConversationBufferWindowMemory(k=5)
)
 
import time
def query_llm(history, question):
    context_question = f"History: {history}\nQuestion: {question}"
    response = chain.run(context_question)
    formatted_response = markdown.markdown(response)  # Convert Markdown to HTML
    # for word in formatted_response.split():
    #     yield word + " "
    #     time.sleep(0.05)
    # # print(type(response))
   
    # return formatted_response
 
    # response =  chain.run(context_question)  # Ensure this method is async
    # Assuming response can be divided into chunks
    # for chunk in response.split(". "):
    #     yield markdown.markdown(chunk.strip()) + "<br />"
    return formatted_response
 
source_links = {
    "bns.pdf": "https://www.indiacode.nic.in/bitstream/123456789/20062/1/a2023-45.pdf",  
    "ipc.pdf": "https://ia800805.us.archive.org/35/items/THEINDIANPENALCODE1860/THE%20INDIAN%20PENAL%20CODE,%201860.pdf",
    "COI.pdf": "https://munshipremchandm.ac.in/wp-content/uploads/2025/01/Ambedkar-THE-CONSTITUTION-OF-INDIA-2021.pdf",
    "Companies Act": "https://www.mca.gov.in/content/dam/mca/pdf/CompaniesAct2013.pdf",
    "Custom Act": "https://www.indiacode.nic.in/bitstream/123456789/15359/1/the_customs_act%2C_1962.pdf",
    "Criminal Law": "https://www.mha.gov.in/sites/default/files/CSdivTheCriminalLawAct_14082018_0.pdf",
    "Copyright Law": "https://copyright.gov.in/documents/copyrightrules1957.pdf",
    "Labour Law": "https://www.ncib.in/pdf/ncib_pdf/Labour%20Act.pdf",
}
 
def docs2str(docs):
    return "\n\n".join(
        f"<a href='{source_links.get(doc.metadata.get('source', 'Unknown'), '#')}' target='_blank'>Source: {doc.metadata.get('source', 'Unknown')}</a>, Page: {doc.metadata.get('page', 'Unknown')}\n{doc.page_content}"
        for doc in docs
    )
 
def similarity_search_data(data, query, k=3):
    return data.similarity_search(query, k=k)