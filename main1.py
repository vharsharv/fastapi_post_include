from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse 
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Optional, Literal
import json

app=FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="ID of the patient")]

    name: Annotated[str, Field(..., description="Name of the patient")]
    city: Annotated[str, Field(..., description="City of the patient")] 
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age of the patient")]
    gender: Annotated[Literal['male','female','other'], Field(..., description="gender of the patient")]
    height: Annotated[float, Field(..., gt=0, description="Height of the patient in meters")]
    weight: Annotated[float, Field(..., gt=0, description="Weight of the patient in kgs")]  

    @computed_field
    @property
    def bmi(self) -> float:
        bmi=round(self.weight / (self.height ** 2), 2)
        return bmi
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 24.9:
            return "Normal"
        elif 25 <= self.bmi < 29.9:
            return "Overweight"
        else:
            return "Obese"


def load_data(): 
    with open("patients.json",'r') as f:
        data=json.load(f)

    return data

def save_data(data):
    with open("patients.json",'w') as f:
        json.dump(data,f)

@app.get("/")
def hello():
    return {"message":"Hello, Patient Management System!"}


@app.get("/about")
def about():
    return {"message":"This is a Patient Management System API built with FastAPI."}

@app.get("/view")
def view():
    data=load_data()
    return data



@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description = "ID of the patient to retrieve", example="P001")):
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    
    raise HTTPException(status_code=404, detail="Patient not found")



@app.get("/sort")
def sort_patients(sort_by : str = Query(..., description=" Sort on the basis of height, weight, or bmi"), order : str = Query("asc", description="Sort in ascending or descending order")):

    valid_fields = ['height', 'weight', 'bmi']

    if sort_by not in valid_fields :
        raise HTTPException (status_code = 400, detail = f"Invalid field Select from {valid_fields}")
    
    valid_orders=['asc','desc']

    if order not in valid_orders:
        raise HTTPException (status_code=400, detail= f'Invalid Orders select from {valid_orders}')
    
    data= load_data()
    sort_order= True if order == 'desc' else False

    sorted_data = sorted ( data.values(), key= lambda x : x.get(sort_by, 0), reverse=sort_order)

    return sorted_data



@app.post("/create")
def create_patient(patient: Patient):
    data=load_data()


    #check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")
    #new patient add to the database
    data[patient.id]= patient.model_dump(exclude=['id'])

     #save the updated data back to the json file
    save_data(data)

    return JSONResponse(status_code=201, content={"message":"Patient created successfully"}) 
