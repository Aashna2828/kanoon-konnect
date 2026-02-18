

Kanoon Konnect – Where Law Meets You

An AI-powered platform that recommends lawyers based on user requirements and provides legal guidance through an intelligent chatbot grounded in Indian law.

 Features
- Semantic lawyer recommendations based on legal issue, location, and budget
- Location-aware scoring using geodesic distance
- Legal advisory chatbot powered by RAG (Retrieval-Augmented Generation)
- Interactive questionnaire for vague or non-legal queries
- Appointment booking system with lawyer and user dashboards
- Lawyer profile creation with resume upload and auto data extraction

Technologies Used
- Python 3.x
- Flask (web framework)
- Google Gemini 2.0 Flash (LLM)
- FAISS (vector similarity search)
- Sentence Transformers (embeddings)
- LangChain (LLM orchestration)
- MySQL (database)
- HTML / CSS / JavaScript (frontend)

 Setup Instructions
1. Clone this repository
2. Install required packages:

pip install -r requirements.txt

3. Create a `secret_api.py` file with your API keys (not included in repo):
python
GEMINI_API_KEY = "your-gemini-api-key"
SECRET_KEY = "your-flask-secret-key"

4. Configure your MySQL credentials in `main.py`
5. Run the application:
python main.py


 Project Structure
- `main.py` - Main Flask application and all routes
- `functions.py` - Recommendation, scoring, and chatbot logic
- `questionaire.py` - Fallback questionnaire for vague queries
- `prompt_refine.py` - LLM-based query refinement
- `templates/` - Jinja2 HTML templates
- `static/` - CSS, JS, and static assets
- `final_lat_long.csv` - Precomputed lawyer location coordinates
- `encoded_vectors.pkl` - Precomputed lawyer profile embeddings
- `vector_index_combined.pkl` - Precomputed legal document embeddings

kanoon-konnect/
├── main.py                       # App entry point & all routes
├── functions.py                  # Recommendation, scoring & chatbot logic
├── questionaire.py               # Fallback questionnaire for vague queries
├── prompt_refine.py              # LLM query refinement
├── secret_api.py                 # API keys — gitignored
├── final_lat_long.csv            # Precomputed lawyer coordinates
├── encoded_vectors.pkl           # Lawyer profile embeddings — gitignored
├── vector_index_combined.pkl     # Legal document embeddings — gitignored
├── static/                       # CSS, JS, images
└── templates/                    # Jinja2 HTML templates

API keys and pickle files are not included in this repository. Create `secret_api.py` with your own credentials before running. 

