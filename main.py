import os

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Float, Boolean
from sqlalchemy.orm import Session
from database import Base, engine, SessionLocal

app = FastAPI()

# ── Database Model (the actual table) ──────────────────────
class EmployeeModel(Base):
    __tablename__ = "employees"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String)
    department = Column(String)
    salary     = Column(Float)
    is_active  = Column(Boolean, default=True)

# Create the table in the DB if it doesn't exist yet
Base.metadata.create_all(bind=engine)

# ── Pydantic Schema (for validating API requests) ──────────
class EmployeeSchema(BaseModel):
    name: str
    department: str
    salary: float
    is_active: Optional[bool] = True

    class Config:
        orm_mode = True
        from_attributes = True

# ── DB Session (injected into every route) ─────────────────






def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ── Routes ─────────────────────────────────────────────────
@app.get("/employees")
def get_all(db: Session = Depends(get_db)):
    return db.query(EmployeeModel).all()

@app.get("/employees/{employee_id}")
def get_one(employee_id: int, db: Session = Depends(get_db)):
    emp = db.query(EmployeeModel).filter(EmployeeModel.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp

@app.post("/employees", status_code=201)
def create(employee: EmployeeSchema, db: Session = Depends(get_db)):
    new_emp = EmployeeModel(**employee.dict())
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    return new_emp

@app.put("/employees/{employee_id}")
def update(employee_id: int, updated: EmployeeSchema, db: Session = Depends(get_db)):
    emp = db.query(EmployeeModel).filter(EmployeeModel.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    for key, value in updated.dict().items():
        setattr(emp, key, value)
    db.commit()
    db.refresh(emp)
    return emp

@app.delete("/employees/{employee_id}")
def delete(employee_id: int, db: Session = Depends(get_db)):
    emp = db.query(EmployeeModel).filter(EmployeeModel.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    db.delete(emp)
    db.commit()
    return {"message": "Employee deleted"}

