
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"

#Step1
knowlegeBase = {
    "age" : "The age of jaideep singh is 22",
    "networth" : "Then net worth of jaideep is 5577"
}

#Step2 is Retrival
def retriveInfo(question):
    question = question.lower()
    if "age" in question:
        return knowlegeBase["age"]
    elif "net worth" in question:
        return knowlegeBase["networth"]
    else:
        return None

def askLLm(question):
    context = retriveInfo(question)  
    system_prompt = f"""
    answer in one line only .Answer only based on this Context . do not hallucinate . Context : {context}
    """ 
    sys_msg = {
        "role" : "system",
        "content" : system_prompt
    } 

    message = {
        "role" : "user",
        "content":question
    }

    messages = [sys_msg,message]
    response = client.chat.completions.create(model=model , messages=messages)
    answer = response.choices[0].message.content
    return answer

ans = askLLm("what is net worth of jaideep")
print(ans)