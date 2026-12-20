
import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
import json
import re
from time import sleep

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"

#tools

def get_product_price(product):
    if product == "Iphone 17":
        return 1000 
    elif product == "Iphone 15":
        return 500
    else:
        return  0 

def calculator(expression):
    try:
        return eval(expression)   
    except:
        return "Calci Error!"

tools = {
    "get_product_price" : get_product_price,
    "calculator" : calculator
}

system_Prompt = """
You are a shopping assistent.
You have these tools:
get_product_price(product)
calculator(expression)
IMPORTANT:
Call tools exactly like these examples:
Action : get_product_price("Iphone 17")
Action : calculator("5000-1000")

Never write :
get_product_price(product = "Iphone 17)

Never write :
calculator(expression = "5000-1000")

Follow These Rules:
1. Decide what you need tool at a time.
2. Call Only one tool at a time .
3. After writing an Action , STOP result .
4. Never guess or invert a tool result .
5. Wait until you receive an Observation .
6. Then decide your next action . 
7. When the task is complete , give the Final Ansewr.

Format :

Thought : what you need to do 
Action  : tool_name(argument)

When finished :
Final Answer : your answer

"""

def run_agent(question):

    messages = [
        {
            "role": "system",
            "content": system_Prompt
        },
        {
            "role": "user",
            "content": question
        }
    ] 

    for step in range(5):

        print("\n------------------")
        print("STEP", step + 1)
        print("------------------")

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0
        )

        answer = response.choices[0].message.content

        print(answer)

        # Agent has finished
        if "Final Answer:" in answer:
            break


        # Find the Action
        match = re.search(
            r"Action:\s*(\w+)\((.*?)\)",
            answer
        )


        if match:

            tool_name = match.group(1)

            tool_input = match.group(2)

            tool_input = tool_input.strip()

            tool_input = tool_input.strip('"')


            # Run the tool
            if tool_name in tools:

                tool = tools[tool_name]

                observation = tool(tool_input)

            else:

                observation = "Tool not found"


            print(
                "Observation:",
                observation
            )


            # Add LLM response to memory
            messages.append({
                "role": "assistant",
                "content": answer
            })


            # Give tool result back to LLM
            messages.append({
                "role": "user",
                "content":
                    "Observation: "
                    + str(observation)
            })
            sleep(5)



prompt="""
I have 5000 rupees. What is the price of an iphone 17?
and how much money will I have left?
"""
run_agent(prompt)


