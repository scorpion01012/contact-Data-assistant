# Contact Data Assistant — Setup Guide

A web tool to look up contacts, ask questions about your contact list, and
generate call scripts — powered by Claude.

## Folder structure

```
project/
├── .env                  <- you create this (real API key) — NEVER share/commit
├── .env.example           <- safe template, no real key
├── requirements.txt
├── build_index.py
├── app.py
├── citizen_index/         <- generated automatically by build_index.py
└── data/
    └── contacts.csv       <- your contact list goes here
```

## First-time setup (Windows, Mac, or Linux — same steps everywhere)

1. **Install Python** (3.10–3.13) if you don't have it: https://www.python.org/downloads/

2. **Open a terminal inside this project folder** and create a virtual environment:

   Windows:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```

   Mac/Linux:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Set up your API key:**
   - Copy `.env.example` to a new file named `.env`
   - Open `.env` and replace the placeholder with your real Anthropic key
     (get one at https://console.anthropic.com/settings/keys)

5. **Add your data:**
   - Put your CSV file in the `data/` folder, named `contacts.csv`
   - (Or point `DATA_PATH` in `.env` to wherever it actually is)

6. **Build the search index** (only needed once, or whenever your data changes):
   ```
   python build_index.py
   ```
   This can take a few minutes for thousands of records — it's a one-time cost.

7. **Launch the app:**
   ```
   python app.py
   ```
   Open the URL it prints (usually `http://127.0.0.1:7860`) in your browser.

## Moving to a different computer

Copy the **whole project folder** — including `citizen_index/` and `data/` —
to the new computer (zip it, USB drive, cloud storage, whatever's easiest).

On the new computer, you only need to:
1. Install Python
2. `python -m venv venv` + activate it + `pip install -r requirements.txt`
3. Re-create `.env` with your API key (don't copy the file as-is over insecure
   channels — treat the key like a password and re-enter it on the new machine)
4. Run `python app.py` directly — **no need to re-run `build_index.py`**,
   since the index is already built and travels with the folder.

You only need to re-run `build_index.py` if your contact list data changes.

## Notes

- First run downloads a small (~130MB) embedding model automatically —
  needs internet once, then it's cached locally for offline use afterward.
- The "Ask a Question" tab has a slider controlling how many leads Claude
  considers per question. Higher = more thorough, but slower and more
  expensive per question (more tokens sent to Claude).
- If you ever hit dependency version conflicts on a new machine, regenerate
  `requirements.txt` from a known-working setup with: `pip freeze > requirements.txt`
