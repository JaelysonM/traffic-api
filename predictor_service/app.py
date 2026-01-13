from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from predictor import AccidentPredictor
import tempfile
import shutil
from pathlib import Path

app = FastAPI(
    title="Traffic Accident Classification API",
    description="Classify traffic accidents into: severe, moderate, or non-accident using Gaussian Naive Bayes",
    version="1.0.0"
)

try:
    predictor = AccidentPredictor()
    print("Model loaded successfully")
except Exception as e:
    print(f"Error loading model: {e}")
    predictor = None


@app.get("/")
def read_root():
    """Root endpoint with API information."""
    return {
        "message": "Traffic Accident Classification API",
        "status": "online" if predictor else "model not loaded",
        "endpoints": {
            "POST /predict": "Submit image for classification",
            "GET /health": "Check API status"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "status": "healthy",
        "model": "Gaussian Naive Bayes",
        "classes": ["grave", "moderado", "nao_acidente"]
    }


@app.post("/predict")
async def predict_accident(file: UploadFile = File(...)):
    """
    Classify traffic accident image.
    
    Args:
        file: Image file (JPG, JPEG, PNG)
    
    Returns:
        JSON with predicted class, description, confidence and probabilities
    """
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {file.content_type}. Use JPG, JPEG or PNG."
        )
    
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name
        
        result = predictor.predict(tmp_path)
        
        Path(tmp_path).unlink()
        
        return JSONResponse(content={
            "success": True,
            "filename": file.filename,
            "resultado": result
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
