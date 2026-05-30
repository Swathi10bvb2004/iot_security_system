import os
import torch
import pickle
import numpy as np
from PIL import Image
from facenet_pytorch import InceptionResnetV1, MTCNN

DATASET_PATH = "../dataset"
OUTPUT_FILE = "face_embeddings.pkl"

device = "cuda" if torch.cuda.is_available() else "cpu"

mtcnn = MTCNN(image_size=160, margin=20, device=device)
model = InceptionResnetV1(pretrained="vggface2").eval().to(device)

embeddings = []

for person_name in os.listdir(DATASET_PATH):
    person_dir = os.path.join(DATASET_PATH, person_name)
    if not os.path.isdir(person_dir):
        continue

    for img_name in os.listdir(person_dir):
        img_path = os.path.join(person_dir, img_name)
        img = Image.open(img_path).convert("RGB")

        face = mtcnn(img)
        if face is None:
            continue

        with torch.no_grad():
            emb = model(face.unsqueeze(0).to(device)).cpu().numpy()[0]

        embeddings.append({
            "name": person_name,
            "embedding": emb
        })

with open(OUTPUT_FILE, "wb") as f:
    pickle.dump(embeddings, f)

print("✅ FaceNet embeddings created successfully")
print(f"Total embeddings: {len(embeddings)}")
