import os
import json
import re
from dotenv import load_dotenv
from groq import Groq
from resume_parser import extract_resume_text
from utils import clean_text

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

client = Groq(api_key=api_key)


def _extract_json(text: str) -> dict:
    text = text.strip()

    try:
        return json.loads(text)
    except Exception:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass

    raise ValueError("Could not parse JSON from Groq response")


def _fallback_response(jd_text: str) -> dict:
    return {
        "match_score": 0,
        "matched_skills": [],
        "missing_skills": [],
        "summary": "Groq could not analyze this resume right now.",
        "suggestions": [
            "Check whether GROQ_API_KEY is set correctly.",
            "Try again after verifying your internet/API access.",
            "Make sure the resume and job description contain readable text."
        ]
    }


def match_resume_to_jd(file_path: str, jd_text: str) -> dict:
    resume_text = clean_text(extract_resume_text(file_path))
    jd_text = clean_text(jd_text)

    if not resume_text or not jd_text:
        return _fallback_response(jd_text)

    prompt = f'''
You are an expert ATS resume evaluator.

Compare the RESUME with the JOB DESCRIPTION and return ONLY valid JSON.

Required format:
{{
  "match_score": 0,
  "matched_skills": ["skill 1", "skill 2"],
  "missing_skills": ["skill 1", "skill 2"],
  "summary": "2 to 4 lines summary",
  "suggestions": ["suggestion 1", "suggestion 2", "suggestion 3"]
}}

Rules:
- match_score must be an integer from 0 to 100.
- matched_skills must include only skills clearly present in both the resume and job description.
- missing_skills must include important skills required in the job description but not clearly present in the resume.
- suggestions must be practical resume improvement tips based on the missing skills and overall match.
- Keep lists concise and relevant.
- Do not include markdown.
- Do not include code fences.
- Do not include any extra text before or after JSON.

JOB DESCRIPTION:
"""
{jd_text}
"""

RESUME:
"""
{resume_text}
"""
'''

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": "You evaluate resumes against job descriptions and return strict JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        raw_text = response.choices[0].message.content.strip()
        result = _extract_json(raw_text)

        return {
            "match_score": int(result.get("match_score", 0)),
            "matched_skills": result.get("matched_skills", []),
            "missing_skills": result.get("missing_skills", []),
            "summary": result.get("summary", "No summary available."),
            "suggestions": result.get("suggestions", [])
        }
    except Exception:
        return _fallback_response(jd_text)
