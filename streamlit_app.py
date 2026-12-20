
import streamlit as st
import json
import re
from pathlib import Path

st.set_page_config(
    page_title="FairPrice",
    page_icon="🚗",
    layout="wide"
)

# Charger le backend une seule fois
@st.cache_resource
def charger_backend():
    from app import Voiture, predict, enc, cats
    return Voiture, predict, enc, cats

Voiture, predict, enc, cats = charger_backend()

# Recuperer les categories de l'encodeur
categories = {
    col: sorted(str(v) for v in valeurs)
    for col, valeurs in zip(cats, enc.categories_)
}

def choix(colonne, label):
    valeurs = categories.get(colonne, ["inconnue"])
    return st.selectbox(label, valeurs)

# Interface
st.title("🚗 FairPrice")
st.subheader("Estimation intelligente du prix automobile")

st.markdown(
    "Renseignez les caracteristiques du vehicule "
    "pour obtenir une estimation de son prix."
)

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### Identification")

    manufacturer = choix("manufacturer", "Marque")
    model = choix("model", "Modele")

    year = st.number_input(
        "Annee de fabrication",
        min_value=1900,
        max_value=2027,
        value=2018,
        step=1
    )

    listing_year = st.number_input(
        "Annee de publication",
        min_value=1900,
        max_value=2027,
        value=2026,
        step=1
    )

    odometer = st.number_input(
        "Kilometrage (miles)",
        min_value=0,
        max_value=1000000,
        value=80000,
        step=1000
    )

with col2:
    st.markdown("### Caracteristiques techniques")

    condition = choix("condition", "Etat")
    cylinders = choix("cylinders", "Cylindres")
    fuel = choix("fuel", "Carburant")
    transmission = choix("transmission", "Transmission")
    drive = choix("drive", "Motricite")

with col3:
    st.markdown("### Informations complementaires")

    title_status = choix("title_status", "Statut du titre")
    type_vehicule = choix("type", "Type de vehicule")
    paint_color = choix("paint_color", "Couleur")
    state = choix("state", "Etat geographique")

st.divider()

if st.button(
    "Estimer le prix",
    type="primary",
    use_container_width=True
):
    age = listing_year - year

    if not 0 <= age <= 100:
        st.error("Age du vehicule invalide.")

    else:
        try:
            voiture = Voiture(
                year=year,
                listing_year=listing_year,
                odometer=odometer,
                manufacturer=manufacturer,
                model=model,
                condition=condition,
                cylinders=cylinders,
                fuel=fuel,
                transmission=transmission,
                drive=drive,
                title_status=title_status,
                type=type_vehicule,
                paint_color=paint_color,
                state=state
            )

            with st.spinner("Estimation en cours..."):
                resultat = predict(voiture)

            prix = resultat["prix_estime_usd"]

            st.success("Estimation terminee !")
            st.metric(
                "Prix estime du vehicule",
                f"{prix:,.2f} USD"
            )

        except Exception as erreur:
            st.error(str(erreur))

st.divider()

st.caption(
    "FairPrice - Projet Machine Learning | "
    "Estimation du prix des vehicules d'occasion"
)
