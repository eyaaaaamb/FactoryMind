"""Central settings. Every other file imports its values from here.

Values come from the .env file when it exists, otherwise from the defaults below.
Importing this file first also prepares the network behavior for the other libraries.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # read the .env file (if any) into the environment

# --- Network behavior (must run before the model libraries are imported) ---
# HF_HUB_OFFLINE=1 tells the Hugging Face library not to check the internet
# for the embedding model: it uses the copy already saved on this PC.
# For the very first run (model not downloaded yet), set HF_HUB_OFFLINE=0 in .env.
os.environ["HF_HUB_OFFLINE"] = os.getenv("HF_HUB_OFFLINE", "1")
# Some proxies/VPNs intercept requests to localhost and cause the Ollama 502 error.
# NO_PROXY makes Python talk to Ollama directly.
os.environ.setdefault("NO_PROXY", "localhost,127.0.0.1")
os.environ.setdefault("no_proxy", "localhost,127.0.0.1")

# --- Models and search (can be changed in .env) ---
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
LLM_NAME = os.getenv("LLM_NAME", "qwen3.5:4b")                 # answers questions
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")  # text -> vectors
TOP_K = int(os.getenv("TOP_K", "5"))                            # chunks sent to the LLM
APP_URL = os.getenv("APP_URL", "http://localhost:8501")         # base of the PDF links

# --- Paths (built from the project folder, so the current folder does not matter) ---
ROOT = Path(__file__).resolve().parent.parent
CHUNKS_PATH = ROOT / "data" / "processed" / "chunks.jsonl"
VECTORS_PATH = ROOT / "data" / "processed" / "vectors.npy"
CHROMA_PATH = str(ROOT / "data" / "chroma")
COLLECTION = "dobot_manual"                                     # Chroma collection name

# --- The document ---
PDF_FILE = "cr_series_user_guide_v1.5_2023-12-27_en.pdf"
PAGE_OFFSET = 8  # PDF page = printed page + 8 (cover + 7 roman-numbered pages)
DOBOT_SITE = "https://www.dobot-robots.com"
DOBOT_CR = "https://dobot-robots.com/products/cr-series/dobot-cr-series.html"