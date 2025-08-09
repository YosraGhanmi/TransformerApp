import os
import streamlit as st
import pandas as pd
import requests
import json
from datetime import datetime
from core.advanced_transformer_optimization import TransformerSpecs, Weighting, optimize_transformer
from core.calculation_pipeline import calculate_all
from inputs.input_form import collect_user_inputs
from core.optimization import generate_design_variants, generate_real_variants
from output.report_generator import remplir_formulaire
st.set_page_config(page_title="SACEM - Conception de Transformateur", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    .stDataFrame thead th {
        background-color: #0a2e5a !important;
        color: white !important;
    }
    table thead th {
        background-color: #0a2e5a !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

st.sidebar.image("sacem.png", width=150)
st.title("🔧 SACEM - Conception intelligente de transformateurs")
if "generated_variants" not in st.session_state:
    st.session_state["generated_variants"] = []

# --- Formulaire utilisateur ---
with st.expander("📝 Saisie des paramètres utilisateur", expanded=True):
    user_inputs = collect_user_inputs()

    # === Sélecteur de mode ===
mode = st.selectbox(
    "Choisissez le mode d'exécution",
    ["-- Sélectionner --", "Calcul standard", "Optimisation"]
)

# === MODE CALCUL ===
if mode == "Calcul standard":
    if st.button("🚀 Lancer les calculs", key="btn_calculs"):
        try:
            results = calculate_all(user_inputs)
            st.session_state["results"] = results  # ✅ Sauvegarde pour accès plus tard
            st.success("✅ Calculs réalisés avec succès.")
            tabs = st.tabs([
            "📘 Résumé", "🔌 Électrique", "🔁 Bobinage", "🧲 Magnétique",
            "🔥 Thermique", "⚙️ Mécanique", "🔧 Pertes", "💡 Innovant",
            "📦 BOM", "📤 Envoi API"
             ])

        # Onglets affichage
            with tabs[0]:
              st.subheader("📘 Résumé global du transformateur")
              st.metric("Masse Cuivre", f"{results['copper_mass_kg']:.2f} kg")
              st.metric("Rendement", f"{results['improved_efficiency_percent']} %")
              st.metric("Coût total estimé (15 ans)", f"{results['lifetime_cost_eur']} €")

            with tabs[1]:
               st.subheader("🔌 Calculs électriques")
               df = pd.DataFrame(results["electrical"].items(), columns=["Paramètre", "Valeur"])
               st.markdown(df.style.format(precision=2).to_html(), unsafe_allow_html=True)

            with tabs[2]:
               st.subheader("🔁 Calculs de bobinage")
               df = pd.DataFrame(results["winding"].items(), columns=["Paramètre", "Valeur"])
               st.markdown(df.style.format(precision=2).to_html(), unsafe_allow_html=True)

            with tabs[3]:
               st.subheader("🧲 Calculs magnétiques")
               st.metric("Poids du noyau estimé (kg)", f"{results['geometry']['core_weight_kg']:.2f}")

            with tabs[4]:
               st.subheader("🔥 Calculs thermiques")
               df = pd.DataFrame(results["thermal"].items(), columns=["Paramètre", "Valeur"])
               st.markdown(df.style.format(precision=2).to_html(), unsafe_allow_html=True)

            with tabs[5]:
               st.subheader("⚙️ Calculs mécaniques")
               df = pd.DataFrame(results["mechanical"].items(), columns=["Paramètre", "Valeur"])
               st.markdown(df.style.format(precision=2).to_html(), unsafe_allow_html=True)

            with tabs[6]:
               st.subheader("🔧 Calculs de pertes")
               pertes_data = {
                "Type de perte": ["Pertes cuivre", "Pertes fer", "Pertes totales"],
                "Valeur (W)": [
                    results["electrical"]["losses_copper_W"],
                    results["electrical"]["losses_core_W"],
                    results["thermal"]["losses_total_W"]
                ]
               }
               df = pd.DataFrame(pertes_data)
               st.markdown(df.style.format(precision=1).to_html(), unsafe_allow_html=True)

            with tabs[7]:
               st.subheader("💡 Calculs innovants")
               df = pd.DataFrame([
                ["Masse de cuivre (kg)", results['copper_mass_kg']],
                ["Rendement amélioré (%)", results['improved_efficiency_percent']],
                ["Coût sur 15 ans (€)", results['lifetime_cost_eur']],
                ["Classe thermique suggérée", results['suggested_cooling_class']]
                ], columns=["Indicateur", "Valeur"])
               st.markdown(df.style.format(precision=2).to_html(), unsafe_allow_html=True)

               st.subheader("🌱 Empreinte carbone")
               df = pd.DataFrame(results["co2"].items(), columns=["Indicateur", "Valeur"])
               st.markdown(df.style.format(precision=2).to_html(), unsafe_allow_html=True)

               st.subheader("🌱 Décision")
               df = pd.DataFrame(results["innovations"].items(), columns=["Indicateur", "Valeur"])
               st.markdown(df.style.format(precision=2).to_html(), unsafe_allow_html=True)

            with tabs[8]:
               st.subheader("📦 Nomenclature (BOM)")
               st.markdown(results["bom"].style.format(precision=2).to_html(), unsafe_allow_html=True)
               st.success(f"💰 Coût total estimé : **{results['bom_cost']:.2f} €**")

            with tabs[9]:
                st.subheader("📤 Données envoyées à l'API")
                
                # Check if project name is provided
                if not user_inputs.get("Projet"):
                    st.warning("⚠️ Le champ 'Projet' est obligatoire.")
                else:
                    # Prepare API data only if project name exists
                    project_name = user_inputs["Projet"]
                    api_data = {
                        "installation": user_inputs["Installation"],
                        "type": user_inputs["Type"],
                        "client": user_inputs["Client"],
                        "project_name": str(project_name),
                        "copper_mass_kg": float(results.get("copper_mass_kg", 0)),
                        "efficiency": float(results.get("improved_efficiency_percent", 0)),
                        "cost_15y": float(results.get("lifetime_cost_eur", 0)),
                        "losses_total": float(results.get("thermal", {}).get("losses_total_W", 0)),
                        "power_kva": float(user_inputs["power_kva"]),
                        "secondary_voltage": float(user_inputs["secondary_voltage"]),
                        "primary_voltage": float(user_inputs["primary_voltage"]),
                        "transformer_type": user_inputs["transformer_type"],
                        "winding_material": user_inputs["winding_material"],
                        "b_max": user_inputs["b_max"],
                        "u2_phase": results.get("electrical", {}).get("Tension secondaire phase (V)", 0)
                    }
                    
                    st.markdown("### 📨 Données préparées pour l'envoi")
                    st.code(json.dumps(api_data, indent=2, ensure_ascii=False), language="json")

                    try:
                        with st.spinner("🔄 Envoi vers le backend (`/save/`) ..."):
                            response = requests.post("http://localhost:8000/save/", json=api_data)

                        st.success("✅ Requête envoyée avec succès.")
                        st.markdown(f"**📡 Statut HTTP** : `{response.status_code}`")

                        try:
                            response_json = response.json()
                            st.markdown("### 📥 Réponse JSON de l'API")
                            st.code(json.dumps(response_json, indent=2, ensure_ascii=False), language="json")

                            if isinstance(response_json, dict):
                                df_api = pd.DataFrame(response_json.items(), columns=["Champ", "Valeur"])
                                st.dataframe(df_api.style.format(precision=2), use_container_width=True)
                        except Exception:
                            st.warning("⚠️ Réponse non formatée en JSON.")
                            st.text(response.text)

                    except Exception as api_error:
                        st.error(f"❌ Erreur de connexion à l'API : {api_error}")
        except Exception as e:
               st.exception(f"❌ Une erreur est survenue pendant le calcul : {e}")

# === Choix du mode : Calcul ou Optimisation ===
mode_optimisation = None
# === MODE CALCUL STANDARD ===
if mode_optimisation is False:
    try:
        results = calculate_all(user_inputs)
    except Exception as e:
        st.exception(f"❌ Une erreur est survenue pendant le calcul : {e}")

# === MODE OPTIMISATION ===
# === MODE OPTIMISATION ===
elif mode == "Optimisation":
    st.subheader("🧠 Optimisation multicritère")

    with st.form("form_optimisation"):
        selected_criteria = st.multiselect(
            "Critères à optimiser :",
            ["Coût", "Rendement", "Poids", "Pertes"],
            default=["Coût", "Rendement"]
        )
        num_variants = st.slider("Nombre de variantes :", 1, 10, 5)
        submitted = st.form_submit_button("🔍 Générer les variantes")

    if submitted:
        try:
            variantes = generate_real_variants(user_inputs, "b_max", variation_range=0.2, num_variants=num_variants)
            st.session_state["generated_variants"] = variantes
            st.success("✅ Variantes générées avec succès.")
        except Exception as e:
            st.error(f"❌ Erreur lors de la génération des variantes : {e}")

    if st.session_state["generated_variants"]:
        df = pd.DataFrame([
            {k: v for k, v in variante.items() if k != "details"}  # Exclure les détails pour le tableau
            for variante in st.session_state["generated_variants"]
        ])
        st.markdown("### 📊 Détails des variantes générées")
        st.dataframe(df.style.format(precision=2), use_container_width=True)

        noms = df["nom"].tolist()
        selected_nom = st.radio("Choisissez une variante :", noms, key="radio_variant")
        selected_config = next(v for v in st.session_state["generated_variants"] if v["nom"] == selected_nom)

        st.markdown("### 📋 Détails techniques de la variante sélectionnée")
        st.json(selected_config["details"])

        if st.button("💾 Sauvegarder cette variante", key="btn_save_variant"):
            payload = {
                "nom": selected_config["nom"],
                "cout": selected_config["coût"],
                "rendement": selected_config["rendement"],
                "poids": selected_config["poids"],
                "pertes": selected_config["pertes"],
                "timestamp": str(datetime.now())
            }

            try:
                response = requests.post("http://localhost:8000/save/", json=payload)
                if response.status_code == 200:
                    st.success("✅ Variante sauvegardée dans la base.")
                else:
                    st.warning(f"⚠️ Erreur HTTP : {response.status_code}")
            except Exception as e:
                st.error(f"❌ Erreur API : {e}")


if "results" in st.session_state:
    results = st.session_state["results"]
    st.markdown("### 🧾 Télécharger un formulaire PDF pré-rempli")
    
    if st.button("📄 Remplir et télécharger le formulaire PDF", key="btn_pdf"):
        try:
            # Chemins relatifs recommandés
            input_pdf_path = "./output/100_kva_form.pdf"
            output_pdf_path = "./output/formulaire_rempli.pdf"
            
            champs_pdf = {
                "kVA": f"{user_inputs.get('power_kva', '')} kVA",
                "Fréquence" : f"{user_inputs.get('frequency_hz','')}",
                "Projet" : f"{user_inputs.get('Projet','')}",
                "V": f"{user_inputs.get('primary_voltage', '')} V",
                "V1": f"{user_inputs.get('secondary_voltage', '')} V",
                "Rendement": f"{results.get('improved_efficiency_percent', 'N/A')} %",
                "Cuivre (kg)": f"{results.get('copper_mass_kg', 'N/A')} kg"
            }
            
            # Vérification préalable
            if not os.path.exists(input_pdf_path):
                raise FileNotFoundError(f"Fichier modèle manquant : {input_pdf_path}")
            
            remplir_formulaire(input_pdf_path, output_pdf_path, champs_pdf)
            
            with open(output_pdf_path, "rb") as f:
                filled_pdf = f.read()
            
            st.download_button(
                label="📥 Télécharger le PDF rempli",
                data=filled_pdf,
                file_name=f"transformateur_{user_inputs.get('Projet', '')}.pdf",
                mime="application/pdf"
            )
            
        except Exception as e:
            st.error(f"❌ Échec du téléchargement : {str(e)}")

