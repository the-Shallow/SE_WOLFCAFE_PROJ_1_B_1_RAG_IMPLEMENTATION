import json
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from dotenv import load_dotenv
import os


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_KEY"))

with open("./data/raw_text.json","r",encoding="utf-8") as f:
    data = json.load(f)

model = SentenceTransformer('all-MiniLM-L6-v2')

texts = [item["text"] for item in data]
metadata = [(item["metadata"]["source"],item["metadata"]["chunk_number"]) for item in data]

embeddings = model.encode(texts, convert_to_numpy=True)
print(f"Generated {len(embeddings)} embeddings of dimension {embeddings.shape[1]}")

dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(embeddings)
print(f"FAISS index has {index.ntotal} vectors.")

with open("./data/metadata.pkl","wb") as f:
    pickle.dump(metadata,f)

faiss.write_index(index, "./data/faiss_index.bin")
print("FAISS index and metadata saved.")


if __name__ == "__main__":
    query = """Generate NEW and DISTINCT use cases for a food delivery system. 
    Each use case should be grounded in the provided context (documents). 
    """


    USE_CASE_TEMPLATE = """
    Generate 5 new use cases for a food delivery system that are not duplicates of already generated ones.
    Use the following example to understand template and follow it strictly:

    Description: -- Car approaches at intersection.
    Preconditions: -- the traffic light has been initialized.
    Main Flow:
    1. The driver approaches the intersection.
    2. The driver checks the status [Check Status].
    3. The driver clears the intersection [Go].

    Subflows:
    • [Check Status] The driver checks the light [Check Light] and the queue [Check Queue]. If the light is
    green and the queue is empty the driver clears the intersection [Go]. Otherwise, the driver joins a
    queue [Join Queue].
    • [Check Light] Check if the light is red, yellow, or green.
    • [Check Queue] Check if the queue is empty or not.
    • [Go] The driver clears the intersection and the use case ends.
    • [Join Queue] The driver joins the end of the queue and checks status every 15 seconds [Check
    Status].
    Alternative Flows:
    • [Light Out] The light is not turned on. Wait for a clear intersection and gun it.
    • [Accident] An accident is blocking the intersection. Rubber neck and slowly drive around it.
    • [Ice Storm] There is an ice storm preventing safe driving. Abandon your car and walk.

    Context documents:
    {context}

    Make sure each use case is realistic and relevant to food delivery systems.
    """

    query_embedding = model.encode([query], convert_to_numpy=True)
    k = 15
    distances, indices = index.search(query_embedding, k)
    ## LLM integration
    context = "\n\n".join(texts[idx] for i,idx in enumerate(indices[0]))
    print(context)
    prompt = USE_CASE_TEMPLATE.format(context=context)
    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role":"system","content":"You are a helpful assistant who has the task of analyzing relevant chunks and answer queries based on knowledge you learnt."},
            {"role":"user","content":prompt }]
    )

    print("Response from LLM:")
    print(response.choices[0].message.content)