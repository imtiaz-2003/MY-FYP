from groq import Groq
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config import GROQ_API_KEY, GROQ_MODEL

# ─────────────────────────────────────────
# SETUP GROQ CLIENT
# ─────────────────────────────────────────
client = Groq(api_key=GROQ_API_KEY)

# ─────────────────────────────────────────
# EVALUATE ANSWER USING AI
# ─────────────────────────────────────────
def evaluate_answer(question, user_answer, job_title):
    print(f"\n📝 Evaluating answer...")
    print("=" * 40)

    prompt = f"""
You are a professional interview evaluator.

Job Title: {job_title}
Interview Question: {question}
Candidate's Answer: {user_answer}

Evaluate the answer and return ONLY a JSON object like this:
{{
    "score": 75,
    "relevance": "Good",
    "feedback": "Your answer was clear but missing specific examples.",
    "missing_points": ["Add real examples", "Mention specific tools"],
    "strengths": ["Clear communication", "Good structure"]
}}

Rules:
- score must be a number between 0 and 100
- relevance must be one of: "Excellent", "Good", "Average", "Poor"
- feedback must be one helpful sentence
- missing_points must be a list of 2 things to improve
- strengths must be a list of 2 positive things
- Return ONLY the JSON object, nothing else
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=300
        )

        content = response.choices[0].message.content.strip()

        # Clean response if needed
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        import json
        result = json.loads(content)

        # ── Print Results ──
        print(f"\n🎯 Question  : {question}")
        print(f"💬 Your Answer: {user_answer[:100]}...")
        print(f"\n📊 EVALUATION RESULT:")
        print(f"   ⭐ Score      : {result['score']}/100")
        print(f"   📈 Relevance  : {result['relevance']}")
        print(f"   💡 Feedback   : {result['feedback']}")
        print(f"\n   ✅ Strengths:")
        for s in result['strengths']:
            print(f"      • {s}")
        print(f"\n   ⚠️  Improve:")
        for m in result['missing_points']:
            print(f"      • {m}")
        print("=" * 40)

        return result

    except Exception as e:
        print(f"❌ Error: {e}")
        return {
            "score": 0,
            "relevance": "Poor",
            "feedback": "Could not evaluate answer.",
            "missing_points": [],
            "strengths": []
        }

# ─────────────────────────────────────────
# RUN TEST
# ─────────────────────────────────────────
if __name__ == "__main__":
    # Sample test
    question    = "What is the difference between supervised and unsupervised learning?"
    user_answer = "Supervised learning uses labeled data to train models while unsupervised learning finds patterns in unlabeled data."
    job_title   = "AI Developer"

    evaluate_answer(question, user_answer, job_title)