import streamlit as st
import pandas as pd
import requests
import json
from datetime import datetime
from core.advanced_transformer_optimization import TransformerSpecs, Weighting, optimize_transformer
from core.calculation_pipeline import calculate_all
from inputs.input_form import collect_user_inputs
from core.optimization import generate_design_variants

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
               if not user_inputs.get("Projet"):
                st.warning("⚠️ Le champ 'Projet' est obligatoire.")
                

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

# === MODE OPTIMISATION ===
elif mode == "Optimisation":
    st.subheader("🧠 Optimisation multicritère")

    base_design = {
        "coût": 1000,
        "rendement": 0.975,
        "poids": 350.0,
        "pertes": 150.0
    }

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
            variantes = generate_design_variants(base_design, selected_criteria, num_variants)
            st.session_state["generated_variants"] = variantes
            st.success("✅ Variantes générées avec succès.")
        except Exception as e:
            st.error(f"❌ Erreur lors de la génération des variantes : {e}")

    if "generated_variants" in st.session_state:
        df = pd.DataFrame(st.session_state["generated_variants"])
        st.markdown("### 📊 Détails des variantes générées")
        st.dataframe(df.style.format(precision=2), use_container_width=True)

        selected = st.radio("Choisissez une variante à sauvegarder :", df["nom"].tolist(), key="radio_variant")
        selected_config = df[df["nom"] == selected].iloc[0].to_dict()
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


# === Choix du mode : Calcul ou Optimisation ===
mode_optimisation = None
# === MODE CALCUL STANDARD ===
if mode_optimisation is False:
    try:
        results = calculate_all(user_inputs)

        

    except Exception as e:
        st.exception(f"❌ Une erreur est survenue pendant le calcul : {e}")

# === MODE OPTIMISATION ===
elif mode_optimisation is True:
    st.subheader("🧠 Optimisation multicritère")

    # Base fictive de conception pour la démo
    base_design = {
        "coût": 1000,
        "rendement": 0.975,
        "poids": 350.0,
        "pertes": 150.0
    }

    selected_criteria = st.multiselect(
        "Critères à optimiser :",
        ["Coût", "Rendement", "Poids", "Pertes"],
        default=["Coût", "Rendement"],
        key="crit_select"
    )

    num_variants = st.slider("Nombre de variantes à générer :", 1, 10, 5, key="slider_var")

    # Lorsqu'on clique sur le bouton
    if st.button("🔍 Générer les variantes", key="btn_generate_variants"):
        try:
            variants = generate_design_variants(base_design, selected_criteria, num_variants)
            df = pd.DataFrame(variants)

            st.success("✅ Variantes générées avec succès")
            st.markdown("### 📊 Tableau des variantes proposées")
            st.dataframe(df.style.format(precision=3), use_container_width=True)

            # Choix de variante
            selected = st.radio("Choisissez une variante à sauvegarder :", df["nom"].tolist(), key="radio_variant")
            selected_config = df[df["nom"] == selected].iloc[0].to_dict()

            # Sauvegarde
            if st.button("💾 Sauvegarder cette variante", key="btn_save_variante"):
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
                    st.error(f"❌ Erreur lors de l'appel à l'API : {e}")
        except Exception as e:
            st.error(f"❌ Erreur dans la génération des variantes : {e}")





