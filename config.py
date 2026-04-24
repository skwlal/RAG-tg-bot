from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.environ["BOT_TOKEN"]
GIGACHAT_CREDENTIALS = os.environ["GIGACHAT_CREDENTIALS"]
SALUTE_CREDENTIALS = os.environ["SALUTE_CREDENTIALS"]
CHROMA_DIR = "./chroma_data"
