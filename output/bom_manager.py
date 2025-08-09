import logging
import math
from typing import Any, Dict, Optional
from dataclasses import dataclass
import pandas as pd

# Logger config
logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

@dataclass
class Component:
    name: str
    material: str
    unit: str
    unit_cost: float
    quantity: float = 0.0
    total_cost: float = 0.0
    required: bool = True


class BOMManager:
    def __init__(self, transformer_type: str = "huile") -> None:
        self.type = transformer_type  # "huile", "sec", "resine"
        self.components: Dict[str, Component] = {
            'core': Component('Noyau magnétique', 'Acier électrique', 'kg', 5.2),
            'primary_winding': Component('Enroulement primaire', 'Cuivre', 'kg', 8.5),
            'secondary_winding': Component('Enroulement secondaire', 'Cuivre', 'kg', 8.5),
            'tank': Component('Cuve', 'Acier', 'litre', 3.0, required=False),
            'oil': Component('Huile de refroidissement', 'Huile minérale', 'litre', 1.8, required=False),
            'insulation': Component('Isolation', 'Papier kraft', 'm²', 2.3, required=False)
        }
        self.material_overrides: Dict[str, Dict[str, Dict[str, Any]]] = {
            'Aluminium': {
                'primary_winding': {'material': 'Aluminium', 'unit_cost': 4.2},
                'secondary_winding': {'material': 'Aluminium', 'unit_cost': 4.2}
            },
            'Acier HiB': {
                'core': {'material': 'Acier HiB', 'unit_cost': 6.8}
            }
        }

    def set_material_config(self, winding_material: str) -> None:
        overrides = self.material_overrides.get(winding_material)
        if overrides:
            for key, params in overrides.items():
                comp = self.components.get(key)
                if comp:
                    for attr, val in params.items():
                        setattr(comp, attr, val)
        logger.debug("Overrides appliqués pour %s : %s", winding_material, overrides)

    def generate_bom(self, design_data: Dict[str, Any]) -> pd.DataFrame:
        logger.info("Génération de la BOM avec : %s", design_data)
        data = self._normalize(design_data)
        self._validate(data)
        self._estimate_if_needed(data)
        self._update(data)
        return self._to_dataframe()

    def _normalize(self, data: Dict[str, Any]) -> Dict[str, Any]:
        keys = ['core_weight_kg', 'primary_winding_mass_kg', 'secondary_winding_mass_kg', 'tank_volume_liters', 'power_kva']
        for k in keys:
            data.setdefault(k, 0.0)
        return data

    def _validate(self, data: Dict[str, Any]) -> None:
        if data.get('power_kva', 0.0) <= 0:
            raise ValueError("La puissance (power_kva) est requise et doit être > 0")

    def _estimate_if_needed(self, data: Dict[str, Any]) -> None:
        pk = data['power_kva']
        if data['core_weight_kg'] <= 0:
            data['core_weight_kg'] = round(1.25 * pk ** 0.85, 2)  # loi empirique
        if data['primary_winding_mass_kg'] <= 0:
            data['primary_winding_mass_kg'] = round(0.9 * pk ** 0.8, 2)
        if data['secondary_winding_mass_kg'] <= 0:
            data['secondary_winding_mass_kg'] = round(0.75 * pk ** 0.8, 2)
        if data['tank_volume_liters'] <= 0 and self.type == "huile":
            data['tank_volume_liters'] = round(3.6 * pk ** 0.7, 2)

    def _update(self, data: Dict[str, Any]) -> None:
        self.components['core'].quantity = data['core_weight_kg']
        self.components['primary_winding'].quantity = data['primary_winding_mass_kg']
        self.components['secondary_winding'].quantity = data['secondary_winding_mass_kg']

        if self.type == "huile":
            vol = data['tank_volume_liters']
            self.components['tank'].quantity = vol
            self.components['oil'].quantity = round(vol * 0.75, 2)
        else:
            self.components['tank'].quantity = 0.0
            self.components['oil'].quantity = 0.0

        # Isolation : dépend du type et tension (approximation)
        if self.type == "sec":
            factor = 0.25
        elif self.type == "resine":
            factor = 0.18
        else:
            factor = 0.12
        self.components['insulation'].quantity = round(factor * math.sqrt(data['power_kva']), 2)

        # Coût total par composant
        for comp in self.components.values():
            comp.total_cost = round(comp.quantity * comp.unit_cost, 2)

    def _to_dataframe(self) -> pd.DataFrame:
        rows = []
        for comp in self.components.values():
            if comp.quantity > 0 or comp.required:
                rows.append({
                    'Composant': comp.name,
                    'Matériau': comp.material,
                    'Quantité': round(comp.quantity, 2),
                    'Unité': comp.unit,
                    'Coût Unitaire (€)': comp.unit_cost,
                    'Coût Total (€)': round(comp.total_cost, 2)
                })
        df = pd.DataFrame(rows)
        return df.sort_values('Coût Total (€)', ascending=False).reset_index(drop=True)

    def calculate_total_cost(self, df: Optional[pd.DataFrame] = None) -> float:
        if df is not None and 'Coût Total (€)' in df.columns:
            return float(df['Coût Total (€)'].sum())
        return sum(c.total_cost for c in self.components.values() if c.quantity > 0)

    def get_cost_breakdown(self) -> Dict[str, float]:
        return {
            'Noyau magnétique': self.components['core'].total_cost,
            'Enroulements': self.components['primary_winding'].total_cost + self.components['secondary_winding'].total_cost,
            'Cuve et huile': self.components['tank'].total_cost + self.components['oil'].total_cost,
            'Isolation': self.components['insulation'].total_cost
        }
