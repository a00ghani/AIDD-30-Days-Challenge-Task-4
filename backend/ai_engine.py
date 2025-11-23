# Responsible for communicating with Gemini (CLI or HTTP). Returns plain text or structured JSON.
import os
import subprocess
import json
import re
from typing import Dict, Any, Optional

GEMINI_CLI = os.getenv("GEMINI_CLI_PATH", "gemini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

### ---------- Gemini CLI wrapper ----------
def call_gemini_cli(prompt: str, timeout: int = 120) -> str:
    """
    Calls the Gemini CLI via subprocess. Adjust flags as per your installed CLI.
    Returns the raw text output.
    """
    try:
        # Example: 'gemini chat --model gemini-2.1' with input via stdin
        cmd = [GEMINI_CLI, "chat", "--model", "gpt-4o-mini", "--stdin"]
        proc = subprocess.run(cmd, input=prompt.encode('utf-8'),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.decode('utf-8') or "Unknown error from Gemini CLI")
        return proc.stdout.decode('utf-8')
    except FileNotFoundError:
        raise RuntimeError("Gemini CLI not found. Make sure GEMINI_CLI_PATH is correct and gemini is installed.")

### ---------- Gemini HTTP (alternative) ----------
def call_gemini_http(prompt: str, model: str = "gpt-4o-mini", max_tokens: int = 1024) -> str:
    """
    Minimal example using an HTTP API endpoint for Gemini.
    You must set GEMINI_API_KEY in env. This is an illustrative example.
    Replace endpoint and request format with actual Gemini REST API.
    """
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY not set. Set it in your environment or use Gemini CLI.")
    import requests
    url = "https://api.example.com/v1/generate"  # <-- REPLACE with actual Gemini endpoint
    headers = {
        "Authorization": f"Bearer {GEMINI_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "prompt": prompt,
        "max_tokens": max_tokens
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    # Adjust extraction based on actual API response shape:
    return data.get("text") or json.dumps(data)

### ---------- High-level generation helpers ----------
def generate_summary_text(full_text: str, use_cli: bool = True) -> str:
    """
    Ask Gemini to create:
      - 5 bullet points
      - 1 short paragraph
    If document is large, consider chunking externally and merging.
    """
    prompt = f"""
You are an assistant that creates a clean, student-friendly summary.
Instructions:
1) Provide 5 concise bullet points of key ideas (each 8-18 words).
2) Provide one short paragraph (2-4 sentences) that captures the main idea.
Respond only with the bullets followed by the paragraph.

Document:
{full_text}
"""
    if use_cli:
        raw = call_gemini_cli(prompt)
    else:
        raw = call_gemini_http(prompt)
    return raw

def generate_quiz_json(full_text: str, num_questions: int = 10, use_cli: bool = True) -> Dict[str, Any]:
    """
    Ask Gemini to return a strict JSON matching the schema:
    {
      "title": "...",
      "questions": [
         {"id": 1, "type":"mcq"/"tf"/"short", "question":"", "options":[], "answer_index": 0, "explanation":""},
         ...
      ]
    }
    We attempt to parse JSON from the model output.
    """
    prompt = f"""
You are an exam writer. Read the ORIGINAL DOCUMENT below and create {num_questions} questions.
Return ONLY valid JSON following this schema exactly:

{{
  "title": "Quiz based on document",
  "questions": [
    {{
      "id": 1,
      "type": "mcq", 
      "question": "question text",
      "options": ["opt A", "opt B", "opt C", "opt D"],
      "answer_index": 0,
      "explanation": "short explanation of the correct answer"
    }}
  ]
}}

Document:
{full_text}
"""
    if use_cli:
        raw = call_gemini_cli(prompt)
    else:
        raw = call_gemini_http(prompt, max_tokens=2048)

    # Try extracting JSON substring
    try:
        return json.loads(raw)
    except Exception:
        m = re.search(r'(\{.*\})', raw, re.DOTALL)
        if m:
            return json.loads(m.group(1))
        else:
            raise RuntimeError("Could not parse JSON from Gemini output. Raw output:\n" + raw)