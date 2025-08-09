from sqlalchemy import Column, Integer, Float, String
from .database import Base
from sqlalchemy import Column, Integer, Float, String, DateTime
from datetime import datetime

class CalculationResult(Base):
    __tablename__ = "results"

    id = Column(Integer, primary_key=True, index=True)
    client = Column(String, index=True)
    project_name = Column(String, index=True)
    copper_mass_kg = Column(Float)
    efficiency = Column(Float)
    cost_15y = Column(Float)
    losses_total = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    type = Column(String, index=True)
    installation = Column(String, index=True)
    puissance = Column(Float)
    primary_voltage = Column(Float)
    secondary_voltage = Column(Float)
    transformer_type = Column(String, index=True)
    winding_material = Column(String, index=True)
    b_max= Column(Float)
    u2_phase= Column(Float)