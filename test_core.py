from core.calculation_pipeline import calculate_all

user_inputs = {
    "power_kva": 100,
    "primary_voltage": 11000,
    "secondary_voltage": 400,
    "transformer_type": "Monophasé",
    "couplage_primaire": "YN",
    "couplage_secondaire": "YN",
    "core_material": "Acier électrique",
    "cooling_type": ["ONAN"],
    "winding_material": "Cuivre",
    "diametre_noyau_mm": 129.07,
    "gradin_type": "1/0"
}

def test_calculation():
    results = calculate_all(user_inputs)

    # Affichage des résultats du noyau gradin
    gradin_results = results.get("core_gradin", {})
    print("Résultats noyau gradin :")
    for k, v in gradin_results.items():
        print(f"{k}: {v}")

if __name__ == "__main__":
    test_calculation()

    # Table de correspondance des gradins
    gradins = {
        "1/0": {"largeur": 100, "epaisseur": 88,"section":8800,},
        "1/1": {"largeur": 90, "epaisseur": 43.6,"section":3923,},
        "2/0": {"largeur": 70, "epaisseur": 27.8,"section":1948,},
        "2/1": {"largeur": 50, "epaisseur": 15.2,"section":759,},
        # Ajouter d'autres types ici si besoin
    }