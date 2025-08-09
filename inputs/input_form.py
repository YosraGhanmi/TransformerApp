import streamlit as st

def collect_user_inputs():
    """
    Affiche un formulaire professionnel dans la sidebar pour la saisie des paramètres du transformateur.
    Retourne un dictionnaire contenant les valeurs saisies.
    """
    st.sidebar.title("📝 Paramètres du transformateur")

    with st.sidebar.expander("👤 Informations générales", expanded=True):
        Client = st.text_input("Nom du client")
        Projet = st.text_input("Nom du projet *", value="Projet_1")
        Type = st.selectbox("Type de transformateur", ["Hermetique", "Respirant", "H59", "H61"])
        Installation = st.selectbox("Type d'installation", ["Extérieur", "Poteau", "Intérieur"])
        
    with st.sidebar.expander("🔥 Bobinage", expanded=False):
        cooling_bob_type = st.selectbox("Type BOB", ["Meplat", "Bande"])
        conducteur_Bt_Epaisseur=st.number_input("Epaisseur", min_value=1.0, value=4.0, step=100.0)
        conducteur_Bt_Hauteur=st.number_input("Hauteur", min_value=1.0, value=8.0, step=100.0)
        conducteur_Bt_Cond=st.number_input("Cond", min_value=1.0, value=1.0, step=100.0)
        Conducteur_Bt_Etage = st.number_input("Etage", min_value=1.0, value=2.0, step=100.0)
        nbre_couche_BT =  st.number_input("Couche_bt", min_value=1.0, value=2.0, step=100.0)
        nbre_sps_BT =  st.number_input("sps_bt", min_value=1.0, value=41.0, step=100.0)
        Epaisseur_Papier =  st.number_input("Ep_Papier", min_value=0.1, value=0.15, step=100.0)
        Nombre_Papier = st.number_input("Nb_Papier", min_value=1.0, value=1.0, step=100.0)
        isolement_bt=st.number_input("isolement_bt", value=Epaisseur_Papier*Nombre_Papier)
        Nombre_cannaux_bt= st.number_input("Nb_cannaux_bt", min_value=0.0, value=0.0, step=100.0)
        largeur_canal_BT = st.number_input("largeur_canal_BT", min_value=0.0, value=3.0, step=100.0)
        depart = st.selectbox("depart", ["100", "90","70","50"])
        dis_circuit_bt1=st.number_input("dis_circuit_bt1", min_value=1.0, value=3.5, step=100.0)
        

    with st.sidebar.expander("⚡ Spécifications électriques", expanded=True):
        power_kva = st.number_input("Puissance nominale (kVA)", min_value=0.1, value=100.0, step=0.1)
        primary_voltage = st.number_input("Tension primaire (V)", min_value=1.0, value=11000.0, step=100.0)
        secondary_voltage = st.number_input("Tension secondaire (V)", min_value=1.0, value=400.0, step=10.0)
        frequency_hz = st.number_input("Fréquence (Hz)", min_value=50, max_value=60, value=50, step=1)
        b_max = st.number_input("Induction magnétique max (B_max en T)", min_value=0.1, max_value=2.0, value=1.6, step=0.01)

    with st.sidebar.expander("🔁 Enroulements & circuit", expanded=False):
        transformer_type = st.selectbox("Configuration", ["Monophasé", "Triphasé"])
        winding_material = st.selectbox("Matériau des enroulements", ["Cuivre", "Aluminium"])
        couplage_primaire = st.selectbox("Couplage primaire", ["D", "YN", "Y", "ZN", "Z"])
        couplage_secondaire = st.selectbox("Couplage secondaire", ["YN", "D", "Y", "ZN"])

    with st.sidebar.expander("🧲 Noyau magnétique", expanded=False):
        core_material = st.selectbox("Matériau du noyau", ["Acier électrique", "Acier HiB"])
        Type_Tole = st.selectbox("Type de tôle", ["M110-23", "M120-27", "M130-30", "H75-23", "H85-23", "H80-23", "H95-27", "H105-30"])
        Type_Circuit = st.selectbox("Type de circuit magnétique", ["3Colonnes", "4Colonnes"])

    with st.sidebar.expander("🔥 Refroidissement & température", expanded=False):
        cooling_type = st.selectbox("Type de refroidissement", ["ONAN", "ONAF", "ONAN+", "AN"])
        max_temp_rise = st.number_input("Élévation de température max (°C)", min_value=20, max_value=120, value=65, step=5)

    # Rassemblement des données
    return {
        'Client': Client,
        'Projet': Projet,
        'Type': Type,
        'Installation': Installation,
        'power_kva': power_kva,
        'primary_voltage': primary_voltage,
        'secondary_voltage': secondary_voltage,
        'frequency_hz': frequency_hz,
        'b_max': b_max,
        'transformer_type': transformer_type,
        'winding_material': winding_material,
        'couplage_primaire': couplage_primaire,
        'couplage_secondaire': couplage_secondaire,
        'core_material': core_material,
        'Type_Tole': Type_Tole,
        'Type Circuit': Type_Circuit,
        'cooling_type': cooling_type,
        'max_temp_rise': max_temp_rise,
        "cooling_bob_type" : cooling_bob_type,
        "Epaisseur" : conducteur_Bt_Epaisseur,
        "Hauteur" : conducteur_Bt_Hauteur,
        "Etage" : Conducteur_Bt_Etage,
        "Cond" : conducteur_Bt_Cond,
        "Couche_BT" : nbre_couche_BT,
        "Sps_bt" : nbre_sps_BT,
        "Ep_Papier" : Epaisseur_Papier,
        "Nb_Papier" : Nombre_Papier,
        "isolement-bt" : isolement_bt,
        "Nb_cannaux_bt" : Nombre_cannaux_bt,
        "largeur_canal_BT": largeur_canal_BT,
        "depart" : depart,
        "dis_circuit_bt1" : dis_circuit_bt1
    }
