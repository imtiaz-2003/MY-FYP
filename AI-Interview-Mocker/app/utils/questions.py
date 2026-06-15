from groq import Groq
import json
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config import GROQ_API_KEY, GROQ_MODEL

# ─────────────────────────────────────────
# SETUP GROQ CLIENT
# ─────────────────────────────────────────
client = Groq(api_key=GROQ_API_KEY)

# ─────────────────────────────────────────
# GENERATE QUESTIONS USING AI
# ─────────────────────────────────────────
def generate_questions(job_title, job_description, num_questions=5):
    print(f"\n🤖 Generating questions for: {job_title}")
    print("=" * 40)

    prompt = f"""
You are a professional interviewer.

Generate exactly {num_questions} interview questions for the following job:

Job Title: {job_title}
Job Description: {job_description}

Rules:
- Questions must be relevant to the job title and description
- Mix technical and HR questions
- Keep questions clear and professional
- Return ONLY a JSON array of questions like this:
["Question 1", "Question 2", "Question 3", "Question 4", "Question 5"]
- No extra text, no numbering, just the JSON array
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )

        # Get response text
        content = response.choices[0].message.content.strip()

        # Parse JSON
        questions = json.loads(content)

        print(f"✅ {len(questions)} questions generated!\n")
        for i, q in enumerate(questions, 1):
            print(f"   {i}. {q}")
        print("=" * 40)

        return questions

    except json.JSONDecodeError:
        print("⚠️  Could not parse questions. Using backup questions.")
        return get_backup_questions(job_title)

    except Exception as e:
        print(f"❌ API Error: {e}")
        return get_backup_questions(job_title)

# ─────────────────────────────────────────
# BACKUP QUESTIONS (if API fails)
# ─────────────────────────────────────────
def get_backup_questions(job_title):
    return [
        f"Tell me about yourself and why you applied for {job_title}?",
        "What are your strongest technical skills?",
        "Describe a challenging project you worked on.",
        "Where do you see yourself in 5 years?",
        "Do you have any questions for us?"
    ]

# ─────────────────────────────────────────
# RUN TEST
# ─────────────────────────────────────────
if __name__ == "__main__":
    # Test with sample job
    job_title = "Python AI Developer"
    job_description = """
    We are looking for a Python developer with knowledge of 
    machine learning, REST APIs, and data processing. 
    The candidate should have experience with NumPy, Pandas, 
    and basic deep learning frameworks.
    """

    questions = generate_questions(job_title, job_description)