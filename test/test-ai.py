from pathlib import Path
import sys

project_root = str(Path(__file__).resolve().parents[1])
if project_root not in sys.path:
    sys.path.insert(0, project_root)
    
from ai.generate import ask

model = input("Character (miku, nino, yotsuba, ichika, itsuki) : ")
text = input("Text to ask : ")

print(ask(model, text))