import json
import nltk
import requests
from pymongo import MongoClient
import google.generativeai as genai

class TechnicalAgent:

    def __init__(self, api_key, mongo_url):
        self.api_key = api_key
        self.mongo_url = mongo_url

        genai.configure(api_key=self.api_key)
        nltk.download("stopwords", quiet=True)

        self.client = MongoClient(self.mongo_url)
        self.db = self.client["asian_paints_db"]
        self.products_col = self.db["products"]
        self.rfps_col = self.db["rfps"]

    def generate_embedding(self, content, model="models/text-embedding-004"):
        try:
            resp = genai.embed_content(
                model=model,
                content=content,
                request_options={"timeout": 120},
            )
            return resp["embedding"]
        except Exception as e:
            print("❌ Embedding error:", e)
            return None

    def search_products(self, query_embedding, top_k=5):
        if query_embedding is None:
            return []

        pipeline = [
            {
                "$vectorSearch": {
                    "index": "default",
                    "queryVector": query_embedding,
                    "path": "embedding",
                    "numCandidates": 50,
                    "limit": top_k,
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "sku": 1,
                    "name": 1,
                    "description": 1,
                    "_score": {"$meta": "vectorSearchScore"},
                }
            },
        ]

        return list(self.products_col.aggregate(pipeline))

    def update_product_embeddings(self):
        docs = list(self.products_col.find({}))
        updated = 0

        for doc in docs:
            desc = doc.get("description", "")

            if not desc:
                continue

            emb = self.generate_embedding(desc)
            if emb is None:
                continue

            self.products_col.update_one(
                {"_id": doc["_id"]},
                {"$set": {"embedding": emb}}
            )
            updated += 1

        return {"updated": updated}

    def upload_and_store_rfp(self, rfp_json):
        rfp_text = json.dumps(rfp_json, indent=2)
        rfp_embedding = self.generate_embedding(rfp_text)

        rfp_id = self.rfps_col.insert_one(
            {
                "rfp_data": rfp_json,
                "rfp_text": rfp_text,
                "embedding": rfp_embedding,
            }
        ).inserted_id

        return {"rfp_id": str(rfp_id), "embedding_length": len(rfp_embedding)}

    def match_rfp_to_products(self, rfp_embedding, top_k=5):
        return self.search_products(rfp_embedding, top_k)
