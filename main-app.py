from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import os
import shutil
import json
import pandas as pd
from config import INPUT_FOLDER_NAME, OUTPUT_FOLDER_NAME
from processes.process_main import ProcessMain


os.makedirs(INPUT_FOLDER_NAME, exist_ok=True)
os.makedirs(OUTPUT_FOLDER_NAME, exist_ok=True)

app = FastAPI(title="Image Upload & Processing API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"],
)


def save_to_csv(records, filename):
    df = pd.DataFrame(records)
    df.to_csv(f"{filename}.csv", index=False)


def save_to_json(records, filename):
    with open(f"{filename}.json", "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=4)


# app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.post("/upload")
async def upload_and_process(file: UploadFile = File(...)):
    """Upload an image, process it, and return the result."""
    input_path = os.path.join(INPUT_FOLDER_NAME, file.filename)

    try:
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    try:
        processor = ProcessMain(OUTPUT_FOLDER_NAME)
        result = processor.run(input_path)

        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_base = os.path.join(OUTPUT_FOLDER_NAME, base_name)

        save_to_json(result, output_base)
        save_to_csv(result, output_base)

        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
