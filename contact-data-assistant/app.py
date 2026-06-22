# ============================================================
# المتطلبات - install once:
# pip install -r requirements.txt
# ============================================================
#
# IMPORTANT: Run build_index.py first (once, or whenever your data changes).
# This app just loads what build_index.py already created.
#
# Config comes from .env — copy .env.example to .env and fill it in.

import os
from dotenv import load_dotenv

load_dotenv()

os.environ["USE_TF"] = "0"
os.environ["USE_FLAX"] = "0"

import pandas as pd
import gradio as gr
from llama_index.core import StorageContext, load_index_from_storage, Settings
from llama_index.llms.anthropic import Anthropic
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# ============================================================
# CONFIG
# ============================================================
DATA_PATH = os.getenv("DATA_PATH", "data/contacts.csv")
TOP_K_DEFAULT = int(os.getenv("TOP_K", "1000"))
PERSIST_DIR = "citizen_index"

COL_NAME = "Name"
COL_BUSINESS = "Business Name"
COL_PHONE = "Phone Number"
COL_ADDRESS = "Address"
COL_CITY = "City"
COL_STATE = "State"
COL_ZIP = "Zip Code"

if not os.getenv("ANTHROPIC_API_KEY"):
    raise RuntimeError(
        "ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your real key."
    )

Settings.llm = Anthropic(model="claude-sonnet-4-6")
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

print("Loading saved index...")
storage_context = StorageContext.from_defaults(persist_dir=PERSIST_DIR)
index = load_index_from_storage(storage_context)

print(f"Loading data from {DATA_PATH} ...")
df = pd.read_csv(DATA_PATH)
df = df.fillna("")
TOTAL = len(df)
print(f"✅ Loaded {TOTAL:,} records. Ready.")

TOP_K_DEFAULT = min(TOP_K_DEFAULT, TOTAL)


def make_query_engine(top_k):
    k = max(1, min(int(top_k), TOTAL))
    return index.as_query_engine(similarity_top_k=k)


# ============================================================
# FEATURE A — Exact lookup (pandas, instant, no LLM)
# ============================================================
def lookup_fn(search_term):
    if not search_term.strip():
        return "Type a name, business, phone, or city to search."
    mask = (
        df[COL_NAME].astype(str).str.contains(search_term, case=False, na=False)
        | df[COL_BUSINESS].astype(str).str.contains(search_term, case=False, na=False)
        | df[COL_PHONE].astype(str).str.contains(search_term, case=False, na=False)
        | df[COL_CITY].astype(str).str.contains(search_term, case=False, na=False)
    )
    results = df[mask]
    if results.empty:
        return "No match found."
    if len(results) > 50:
        return f"{len(results)} matches found — narrow your search to see results."
    return results[[COL_NAME, COL_BUSINESS, COL_PHONE, COL_ADDRESS, COL_CITY, COL_STATE, COL_ZIP]].to_string(index=False)


# ============================================================
# FEATURE B — Natural language search, with adjustable scope
# ============================================================
def ask_fn(question, scope):
    if not question.strip():
        return "Type a question to search across the data."
    qe = make_query_engine(scope)
    response = qe.query(question)
    return str(response)


# ============================================================
# FEATURE C — Generate a personalized call script
# ============================================================
def call_script_fn(search_term, purpose):
    if not search_term.strip():
        return "Type a name or phone number first."
    mask = (
        df[COL_NAME].astype(str).str.contains(search_term, case=False, na=False)
        | df[COL_PHONE].astype(str).str.contains(search_term, case=False, na=False)
    )
    results = df[mask]
    if results.empty:
        return "No match found for that person."

    row = results.iloc[0]
    prompt = f"""Write a short, polite, professional phone call script for {purpose or "a routine check-in call"}.

Contact details:
Name: {row[COL_NAME]}
Business Name: {row[COL_BUSINESS]}
Phone: {row[COL_PHONE]}
Address: {row[COL_ADDRESS]}, {row[COL_CITY]}, {row[COL_STATE]} {row[COL_ZIP]}

The script should:
- Open with a greeting using their name
- State the purpose clearly and briefly
- Be warm but professional
- End with a clear next step
"""
    response = Settings.llm.complete(prompt)
    return str(response)


# ============================================================
# Web UI
# ============================================================
with gr.Blocks(title="Contact Data Assistant") as demo:
    gr.Markdown("# 📋 Contact Data Assistant")
    gr.Markdown(f"Searching across **{TOTAL:,}** business contacts.")

    with gr.Tab("🔍 Lookup a Contact"):
        lookup_input = gr.Textbox(label="Search by name, business, phone, or city")
        lookup_output = gr.Textbox(label="Result", lines=8)
        lookup_btn = gr.Button("Search")
        lookup_btn.click(lookup_fn, inputs=lookup_input, outputs=lookup_output)

    with gr.Tab("💬 Ask a Question"):
        ask_input = gr.Textbox(
            label="Ask anything about the dataset",
            placeholder="e.g. Which businesses are in Texas?",
        )
        scope_slider = gr.Slider(
            minimum=10,
            maximum=TOTAL,
            value=TOP_K_DEFAULT,
            step=10,
            label="How many leads to consider for this question",
            info="Higher = more thorough but slower and costs more per question",
        )
        ask_output = gr.Textbox(label="Answer", lines=8)
        ask_btn = gr.Button("Ask")
        ask_btn.click(ask_fn, inputs=[ask_input, scope_slider], outputs=ask_output)

    with gr.Tab("📞 Generate Call Script"):
        cs_name = gr.Textbox(label="Person's name or phone number")
        cs_purpose = gr.Textbox(
            label="Purpose of the call",
            placeholder="e.g. confirming their appointment",
        )
        cs_output = gr.Textbox(label="Generated Script", lines=10)
        cs_btn = gr.Button("Generate")
        cs_btn.click(call_script_fn, inputs=[cs_name, cs_purpose], outputs=cs_output)

demo.launch()
