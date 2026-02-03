# Start Avinya Backend Server
Set-Location E:\VScode\Avinya\backend
conda activate edutube
python -m uvicorn app.main:app --reload
