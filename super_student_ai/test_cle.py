import os
from dotenv import load_dotenv
load_dotenv()
cle = os.environ.get("ANTHROPIC_API_KEY")
print("Clé chargée :", cle)
