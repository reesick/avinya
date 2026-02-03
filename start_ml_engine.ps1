# Start Avinya ML Recommendation Engine
Set-Location E:\VScode\Avinya\recommendation-engine
conda activate edutube
python -m uvicorn app.main:app --reload --port 8001
