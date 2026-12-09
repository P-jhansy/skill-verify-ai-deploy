# Skill Verify AI — deployment-ready portfolio demo

This package is based on the uploaded Flask project, with deployment and correctness fixes:
- Adds the expected `templates/` and `static/` structure.
- Adds `requirements.txt`, `Procfile`, Render blueprint, and `/health`.
- Keeps the original project's transparent resume-skill matching and GitHub profile/repository lookup.
- Removes the dummy Random Forest authenticity prediction and randomized plagiarism score from the public demo. Those outputs were not reliable evidence.
- Restricts resume uploads to `.txt` and does not persist uploaded resumes.

## Deploy on Render
1. Push this folder to a new GitHub repository.
2. In Render, create a new Web Service from that repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Health check path: `/health`

The service checks plain-text resume contents only. It is a demonstration/screening aid, not a credential verification system.
