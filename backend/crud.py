
from .database import SessionLocal
from .models import CalculationResult

def save_result(result_data: dict):
    db = SessionLocal()
    try:
        result = CalculationResult(
            client=result_data["client"],
            project_name=result_data["project_name"],
            copper_mass_kg=result_data["copper_mass_kg"],
            efficiency=result_data["efficiency"],
            cost_15y=result_data["cost_15y"],
            losses_total=result_data["losses_total"],
            type=result_data["type"],
            installation=result_data["installation"],
            puissance=result_data["power_kva"],
            secondary_voltage=result_data["secondary_voltage"],
            primary_voltage=result_data["primary_voltage"],
            transformer_type=result_data["transformer_type"],
            winding_material=result_data["winding_material"],
            b_max=result_data["b_max"],
            u2_phase=result_data["u2_phase"]
        )
        db.add(result)
        db.commit()
        db.refresh(result)
        return result
    finally:
        db.close()