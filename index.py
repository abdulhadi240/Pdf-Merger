from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import StreamingResponse
from typing import List
from PyPDF2 import PdfMerger
import io

app = FastAPI(title="PDF Merger API", version="1.0.0")

@app.get("/")
async def root():
    return {
        "message": "PDF Merger API",
        "endpoints": {
            "/merge": "POST - Upload multiple PDFs to merge"
        }
    }

@app.post("/merge")
async def merge_pdfs(files: List[UploadFile] = File(...)):
    """
    Merge multiple PDF files into a single PDF.
    
    Args:
        files: List of PDF files to merge
        
    Returns:
        StreamingResponse: The merged PDF file
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="At least 2 PDF files are required for merging")
    
    # Verify all files are PDFs
    for file in files:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400, 
                detail=f"File '{file.filename}' is not a PDF"
            )
    
    try:
        merger = PdfMerger()
        
        # Read and merge all PDFs
        for file in files:
            content = await file.read()
            pdf_file = io.BytesIO(content)
            merger.append(pdf_file)
        
        # Create output buffer
        output = io.BytesIO()
        merger.write(output)
        merger.close()
        
        # Reset buffer position to beginning
        output.seek(0)
        
        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=merged.pdf"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error merging PDFs: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)