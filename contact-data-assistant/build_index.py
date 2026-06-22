# ============================================================
# المتطلبات - install once:
# pip install -r requirements.txt
# ============================================================
#
# Run this ONCE (or whenever your data changes). It builds the search
# index and saves it to disk, so the web app doesn't re-embed thousands
# of rows every time it starts.
#
# Config comes from .env — copy .env.example to .env first and edit it.

import os
from dotenv import load_dotenv

load_dotenv()

os.environ["USE_TF"] = "0"
os.environ["USE_FLAX"] = "0"

import pandas as pd
from llama_index.core import Document, VectorStoreIndex, Settings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# ============================================================
# CONFIG — column names match this dataset's schema.
# DATA_PATH comes from .env so it works on any computer without edits.
# ============================================================
DATA_PATH = os.getenv("DATA_PATH", "data/contacts.csv")

COL_NAME = "Name"
COL_BUSINESS = "Business Name"
COL_PHONE = "Phone Number"
COL_ADDRESS = "Address"
COL_CITY = "City"
COL_STATE = "State"
COL_ZIP = "Zip Code"

PERSIST_DIR = "citizen_index"

# ============================================================
# Embeddings only needed here — no Anthropic key required for indexing
# ============================================================
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

print(f"Loading data from {DATA_PATH} ...")
if not os.path.isfile(DATA_PATH):
    raise FileNotFoundError(
        f"Could not find '{DATA_PATH}'. Put your CSV there, or set DATA_PATH in .env"
    )

df = pd.read_csv(DATA_PATH)
df = df.fillna("")
print(f"Loaded {len(df):,} records.")

print("Converting rows to documents...")
documents = []
for _, row in df.iterrows():
    text = (
        f"Name: {row[COL_NAME]}\n"
        f"Business Name: {row[COL_BUSINESS]}\n"
        f"Phone: {row[COL_PHONE]}\n"
        f"Address: {row[COL_ADDRESS]}\n"
        f"City: {row[COL_CITY]}\n"
        f"State: {row[COL_STATE]}\n"
        f"Zip Code: {row[COL_ZIP]}"
    )
    documents.append(
        Document(
            text=text,
            metadata={
                "name": str(row[COL_NAME]),
                "business": str(row[COL_BUSINESS]),
                "phone": str(row[COL_PHONE]),
                "address": str(row[COL_ADDRESS]),
                "city": str(row[COL_CITY]),
                "state": str(row[COL_STATE]),
                "zip": str(row[COL_ZIP]),
            },
        )
    )

print(f"Building vector index for {len(documents):,} records — this can take a few minutes...")
index = VectorStoreIndex.from_documents(documents, show_progress=True)

index.storage_context.persist(persist_dir=PERSIST_DIR)
print(f"Index saved to ./{PERSIST_DIR}/")
print("\nDone. Now run app.py to launch the web interface.")
print("This whole folder (including ./citizen_index/) can be copied to any other computer as-is.")
