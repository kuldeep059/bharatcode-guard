import os
from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq

app = FastAPI()

# Read the key safely from Render's hidden environment variables
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# Initialize the Groq Client
client = Groq(api_key=GROQ_API_KEY)

# This defines the data format our API expects from the user
class CodeSubmission(BaseModel):
    code: str

@app.post("/audit")
def audit_code(submission: CodeSubmission):
    try:
        # System Prompt instructing the AI how to behave
        system_instruction = (
            "You are an expert Indian software security auditor integrated into the Redrob assessment ecosystem. "
            "Review the provided code for bugs, structural vulnerabilities, and specific violations against "
            "the Indian Digital Personal Data Protection (DPDP) Act. Keep your response highly structured, "
            "simple, and action-oriented for a developer."
        )
        
        # Call the fast, free Groq cloud model
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": f"Review this code:\n\n{submission.code}"}
            ],
            model="llama-3.1-8b-instant",
        )
        
        # Extract the AI's analysis text
        ai_analysis = response.choices[0].message.content
        return {"status": "success", "analysis": ai_analysis}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}