from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()
#create the model
def get_llm():
    return ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")