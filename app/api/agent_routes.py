from fastapi import APIRouter, UploadFile, File
from app.agents.technical_agent import TechnicalAgent
import json

router = APIRouter(prefix="/agent", tags=["Technical Agent"])

API_KEY = "AIzaSyDO8fUh6ClNXRiSgpzzcJR51hwebNpdbt0"
MONGO_URL = "mongodb+srv://sharibhasnain8_db_user:6P.Mgj#WB*wDULr@sharib.urytptj.mongodb.net/?appName=Sharib"

agent = TechnicalAgent(API_KEY, MONGO_URL)

@router.get("/update-embeddings")
def update_embeddings():
    result = agent.update_product_embeddings()
    return {"message": "Product embeddings updated", "result": result}

@router.post("/upload-rfp")
async def upload_rfp(file: UploadFile = File(...)):
    content = await file.read()
    rfp_json = json.loads(content.decode("utf-8"))
    output = agent.upload_and_store_rfp(rfp_json)
    return {"message": "RFP uploaded", "result": output}

@router.post("/match-products")
def match_products(payload: dict):
    rfp_emb = payload.get("embedding")
    results = agent.match_rfp_to_products(rfp_emb)
    return {"matches": results}
