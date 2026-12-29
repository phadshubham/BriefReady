from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from review import Review, review

class Request(BaseModel):
    text: str = Field(min_length=1,max_length=4000,pattern=r'\S')

app=FastAPI()
@app.post('/api/review')
def analyze(body:Request)->Review:
    return review(body.text)

app.mount('/',StaticFiles(directory='dist',html=True))
