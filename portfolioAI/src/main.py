
import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
import json
from pypdf import PdfReader

from pathlib import Path
import time

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"
job_description = """
Job Title: Software Development Engineer (SDE)
Experience: Fresher / 0–2 Years
Employment Type: Full-Time
Job Summary
We are looking for a motivated and passionate Software Development Engineer to join our development team. The candidate will be responsible for designing, developing, testing, and maintaining scalable software applications. The ideal candidate should have strong programming fundamentals, problem-solving skills, and an understanding of modern web development technologies.
Key Responsibilities
1. Design, develop, test, and maintain software applications.
2. Write clean, efficient, reusable, and well-documented code.
3. Develop responsive and user-friendly web applications.
4. Work with frontend and backend technologies to build full-stack applications.
5. Design and integrate RESTful APIs.
6. Work with databases to store, retrieve, and manage application data.
7. Debug issues, troubleshoot errors, and improve application performance.
8. Collaborate with team members, designers, and other developers.
9. Participate in code reviews and follow software development best practices.
10. Learn and implement new technologies as required.
Required Technical Skills
- Programming Languages: C++, Java, JavaScript or Python.
- Frontend: HTML, CSS, JavaScript, React.js.
- Backend: Node.js, Express.js.
- Database: MongoDB, MySQL or PostgreSQL.
- Core Concepts: Data Structures and Algorithms, OOPs, DBMS, Operating Systems, Computer Networks.
- Tools: Git, GitHub, VS Code, Postman.
- Understanding of REST APIs and software development life cycle (SDLC).
Required Qualifications
- Bachelor's degree in Computer Science, Information Technology, or a related field.
- Strong problem-solving and analytical skills.
- Good understanding of programming fundamentals.
- Ability to work independently and in a team.
- Willingness to learn new technologies and adapt to changing requirements.
- Good communication and collaboration skills.
Preferred Skills
- Experience developing full-stack web applications.
- Knowledge of authentication and authorization (JWT).
- Familiarity with cloud platforms and deployment.
- Understanding of Agile development methodologies.
- Experience with projects, internships, or open-source contributions.
What We Expect
- Strong logical thinking and coding abilities.
- Passion for software development.
- Ability to write maintainable and scalable code.
- A proactive attitude toward learning and problem-solving.
""" 



# RESUME SCHEMA

class Experience(BaseModel):
    company : str | None=None
    role : str | None=None
    duration : str | None=None
    description : str |None=None
    skills_used : list[str]=[]

class Resume(BaseModel):
    name:str | None=None
    email : str | None = None
    phone : str | None=None
    total_experience_years : float | None=None
    skills : list[str] = []
    experiences : list[Experience]=[]
    education : list[str] = []
    projects : list[str]=[]
    certification : list[str]=[]

resume_Schema = Resume.model_json_schema()

# Resume READ
def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text :
            text += page_text + "\n"

    return text

resume_text = read_pdf(Path("jaideep_1223624_IT.pdf"))

# Resume PARSER

def parse_resume(resume_text):
    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only based on exact section headings.

    Return ONLY valid JSON matching this schema:

    {json.dumps(resume_Schema, indent=2)}

    Important rules:
    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """

    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"}
    )

    raw_output = response.choices[0].message.content

    data = json.loads(raw_output)

    resume = Resume(**data)

    return resume


parsedData = parse_resume(resume_text)

# print(parsedData.model_dump_json(indent=2))


class ChatRequest(BaseModel):
    question: str

def ask_candidate(question: str, resume: Resume):

    system_prompt = f"""
    You are an AI assistant representing a job candidate.

    Below is everything you know about the candidate.

    {resume.model_dump_json(indent=2)}

    Rules:

    1. Answer only using this information.

    2. Never hallucinate.

    3. If information is unavailable,
    say

    "I don't have enough information to answer that."

    4. Be professional.

    5. Answer as if HR is interviewing this candidate.
    """

    response = client.chat.completions.create(

        model=model,

        messages=[

            {
                "role":"system",
                "content":system_prompt
            },

            {
                "role":"user",
                "content":question
            }

        ]

    )

    return response.choices[0].message.content


chatAns = ask_candidate("what is skills",parsedData)
print(chatAns)