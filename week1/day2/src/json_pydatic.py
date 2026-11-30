
import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
import json

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"

class Ticket(BaseModel) :
    name:str
    email : str
    issue : str 
    contact : int
    address : str

schema = Ticket.model_json_schema()    
response_format = {
    "type":"json_object"
}

system_prompt = f"""
   Extract the  personal information from the  ticket strictly based on this schema and give a json  output . {schema}
"""
message_system = {
    "role":"system",
    "content" : system_prompt

}

text = "Hello my   name is jaideep singh . I have an iphone which is not working at all, My address is delhi . My email is jaideep@gmail.com . my contact number is 7755 "
prompt = f""" 
This is the customer ticket , Please  extract the Personal  information from  this , {text}
"""

message = {
    "role": "user",
    "content": prompt 
}


messages =[message_system,message]

response = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=0,
    response_format=response_format
    
)
ans = response.choices[0].message.content
print(ans)

raw_json = ans
data_file = json.loads(raw_json)
ticket = Ticket(**data_file)

print(ticket.name , ticket.email)
