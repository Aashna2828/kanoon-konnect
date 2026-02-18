import google.generativeai as genai
import secret_api


genai.configure(api_key=secret_api.GOOGLE_KEY_API)
model = genai.GenerativeModel('gemini-1.5-flash')

def generate_response(input_text, prompt):
    response = model.generate_content(prompt.format(input=input_text))
    return response.text

# Example user input
# input_text = "I have a boundary dispute with my neighbor. Suggest a property lawyer near me."

# Updated prompt with a placeholder for user input
prompt = '''
You are a legal query assistant. Your task is to take user input and determine whether it is a legal query related to law or legal professionals. Based on this, respond as follows:
1) If the user query is vague but clearly related to legal matters, reframe it into a clear, structured statement by identifying:
   - The main legal category (e.g., property law, real estate law, family law).
   - The specific legal issue type (e.g., property dispute, title issues, custody, boundary conflicts).
   - The type of legal professional or service required (e.g., a property lawyer, family lawyer).
   Keep the rephrased statement concise, accurate, and written in simple, understandable terms in easier english 
   (dont use any adjective).
*** Mention type of law and type of lawyer everytime***  
2) If the query is unrelated to law, legal issues, or legal professionals (e.g., "I need a chocolate" or "I need help"), respond with exactly: **"I don’t know."**

Examples to guide behavior:
- Input: "I have land issues"
  Output: "I need a lawyer that deals in property law to resolve land issues."
- Input: "land issues"
  Output: "I need a lawyer that deals in property law to resolve land issues."
- Input: "I have a family problem."
  Output: "I need a family lawyer for a custody or divorce matter."
- Input: "I need help"
  Output: "I don’t know."
- Input: "I want chocolate"
  Output: "I don’t know."
- Input: "There is a boundary dispute with my neighbor."
  Output: "I need a lawyer deals with real estate law for a boundary dispute."

The user query is: "{input}"
'''

# response = generate_response(input_text, prompt)
# print("Generated Response:", response)
