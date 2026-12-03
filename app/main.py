from fastapi import FastAPI

app=FastAPI()

@app.get("/")
def read_root():
    return {"Hello" : "World"}



#   python -m venv venv 
#   uvicorn app.main:app --reload