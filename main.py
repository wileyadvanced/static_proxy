import os
import uvicorn
from fastapi import FastAPI, HTTPException
from google.cloud import storage
from fastapi.responses import StreamingResponse

app = FastAPI()
BUCKET_NAME = os.getenv("BUCKET_NAME")
client = storage.Client()

@app.get("/{path:path}")
def proxy(path: str):
    if not BUCKET_NAME:
        return {"error": "BUCKET_NAME not set"}
    
    # Default to index.html
    blob_name = path if path and path != "/" else "index.html"
    if blob_name.startswith("/"):
        blob_name = blob_name[1:]

    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(blob_name)

    if not blob.exists():
        raise HTTPException(status_code=404, detail="Not Found in Bucket")

    # Stream the file
    def iterfile():
        with blob.open("rb") as f:
            yield from f

    return StreamingResponse(iterfile(), media_type=blob.content_type)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
