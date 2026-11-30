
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

# Job Description 
class JobD(BaseModel):
    role : str
    required_skills:list[str]
    preffered_skills : list[str]
    minimum_experience : float | None
    education_requirment : list[str]
    responsibilities : list[str]

jobD_schema = JobD.model_json_schema()
response_format = {
    "type":"json_object"
}

system_prompt = f"""
You are an expert HR assistent .
Your job is to analyze  job description and extract 
structured information from them.

Return only valid JSON matching schema:
{jobD_schema}

IMPORTANT:
DO NOT return the schema itself .
DO NOT return fields like "properties" , "title" or "type".
Fill the schema wiht actual information extracted from th e job description .

if minimum experience is not mentioned , return null.
if information for a list is missing , return an empty list.
Do not invent information.
"""

user_prompt = f"""
Analyze the Job description :
{job_description}
"""

message_system = {
    "role" : "system",
    "content" : system_prompt
}
message_user = {

    "role" : "system",
    "content" : user_prompt
}

messages = [message_system , message_user]

response = client.chat.completions.create(
    model=model ,
    messages=messages,
    response_format=response_format
)
answer = response.choices[0].message.content
# print(answer)
raw_json =answer
job_data = json.loads(raw_json)
job = JobD(**job_data)


# Resume Class 

class MatchResult(BaseModel):
    score : float
    details : dict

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






def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text :
            text += page_text + "\n"

    return text

def read_resume(file_path):

    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    else:
        return None

def parse_resume(resume_text):
    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only based on exact section headings.

    Different resumes may use different headings.

    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships

    These may all contain relevant experience.

    Skills may also appear in the skills section, work experience,
    internships or projects.

    Return ONLY valid JSON matching this schema:

    {resume_Schema}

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
    message_system={
        "role" : "system",
        "content" : system_prompt
    }
    message_user={
        "role" : "user",
        "content" : user_prompt
    }
    messages=[message_system, message_user]
    response_format={
        "type": "json_object"
    }
    response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume

def final_score(job,resume):
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
    You are an HR recruiter.

    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}
    Return JSON matching this schema:

    {match_schema}

    Give me:

    1. Candidate name
    2. Matching skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overall match percentage from 0 to 100
    6. A short final verdict

    Keep the response concise and easy to read.
    """
    message={
        "role": "user",
        "content" : prompt
    }
    messages=[message]
    response_format={
        "type": "json_object"
    }
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)


resume_folder = Path("resumes")    
all_results = []

for file_path in resume_folder.iterdir():
    
    if file_path.suffix.lower() not in [".pdf"]:
        continue
    print("\nProcessing:", file_path.name)
    resume_text = read_resume(file_path)
    parsed_resume=parse_resume(resume_text) # llm call1
    time.sleep(5)
    result = final_score(job, parsed_resume) #llm caLL2
  
    time.sleep(5)
    print("Score:", result.score)
    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.details
    })
all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)
top_2 = all_results[:2]
worst_2 = all_results[-2:]


print("TOP 2 CANDIDATES")
for candidate in top_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

    print(candidate["details"])

print("LOWEST 2 CANDIDATES")
for candidate in worst_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )
    print(candidate["details"])


