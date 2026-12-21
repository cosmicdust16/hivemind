from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()
#create the model
def get_llm():
    return ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

def generate_answer(question, chunks):
    llm = get_llm()
    context = ""
    for chunk in chunks:
        context += (
            f"\n[Page {chunk['page_number']}]\n"
            f"{chunk['content']}\n"
        )
    #prepare the prompt
    prompt = f"""
    You are an AI document assistant.
    Answer the user's question using ONLY the information
    provided in the document context below.
    Instructions:
    1. Do not make up information.
    2. If the answer is not present in the context,
       clearly say that the document does not provide enough information.
    3. Include page references in your answer using [Page X].
    4. Explain the answer clearly and naturally.
    DOCUMENT CONTEXT:
    {context}
    USER QUESTION:
    {question}
    ANSWER:
    """
    #send the prompt to Gemini
    response = llm.invoke(prompt)
    return response.content
