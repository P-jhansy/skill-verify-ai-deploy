import os
import re
import requests
from flask import Flask, request, render_template
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB
ALLOWED_EXTENSIONS = {"txt"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_skills(text, required_skills):
    text_lower = text.lower()
    return [skill for skill in required_skills if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", text_lower)]

def analyze_github_profile(github_url):
    match = re.fullmatch(r"https?://github\.com/([A-Za-z0-9-]+)/?", github_url.strip())
    if not match:
        return False, "Please enter a valid public GitHub profile URL."
    username = match.group(1)
    try:
        response = requests.get(
            f"https://api.github.com/users/{username}",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "SkillVerifyAI-Portfolio-Demo"},
            timeout=8,
        )
        if response.status_code == 404:
            return False, "GitHub user was not found."
        response.raise_for_status()
        user = response.json()
        repos_response = requests.get(
            f"https://api.github.com/users/{username}/repos?per_page=100",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "SkillVerifyAI-Portfolio-Demo"},
            timeout=8,
        )
        repos_response.raise_for_status()
        repos = repos_response.json()
        languages = sorted({repo.get("language") for repo in repos if repo.get("language")})
        return True, {
            "username": username,
            "public_repos": user.get("public_repos", 0),
            "followers": user.get("followers", 0),
            "languages": languages,
        }
    except requests.RequestException:
        return None, "GitHub could not be reached right now. Please try again later."

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/verify", methods=["POST"])
def verify():
    file = request.files.get("resume")
    github_url = request.form.get("github", "").strip()
    skills_input = request.form.get("skills", "")
    required_skills = list(dict.fromkeys(s.strip().lower() for s in skills_input.split(",") if s.strip()))

    if not file or not file.filename:
        return render_template("index.html", error="Please upload a .txt resume.")
    if not allowed_file(file.filename):
        return render_template("index.html", error="For this demo, upload a plain-text .txt resume.")
    if not github_url or not required_skills:
        return render_template("index.html", error="GitHub profile and required skills are required.")

    resume_text = file.read().decode("utf-8", errors="replace")
    matched = extract_skills(resume_text, required_skills)
    unmatched = [skill for skill in required_skills if skill not in matched]
    match_percent = round((len(matched) / len(required_skills)) * 100) if required_skills else 0

    github_ok, github_info = analyze_github_profile(github_url)
    return render_template(
        "result.html",
        matched_skills=matched,
        unmatched_skills=unmatched,
        match_percent=match_percent,
        github_ok=github_ok,
        github_info=github_info,
        total_skills=len(required_skills),
    )

@app.route("/health")
def health():
    return {"status": "ok", "service": "Skill Verify AI"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
