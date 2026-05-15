import streamlit as st
import pandas as pd
import numpy as np

def main():
    st.set_page_config(page_title="Comparateur Excel Avancé", layout="wide")
    st.title("Comparateur de Performance (Colonnes F à I)")

    # --- SECTION PARAMÈTRES (SEUILS) ---
    st.sidebar.header("Configuration des Seuils")
    seuil_alerte = st.sidebar.number_input("Seuil ALERTE (Jaune) %", min_value=0.0, value=5.0, step=0.1)
    seuil_stop = st.sidebar.number_input("Seuil ARRÊT (Rouge) %", min_value=0.0, value=10.0, step=0.1)

    col1, col2 = st.columns(2)
    with col1:
        file1 = st.file_uploader("Charger le Fichier 1 (RÉFÉRENCE)", type=['xlsx'])
    with col2:
        file2 = st.file_uploader("Charger le Fichier 2 (ACTUEL)", type=['xlsx'])

    if file1 and file2:
        # Lecture des fichiers
        df1 = pd.read_excel(file1)
        df2 = pd.read_excel(file2)

        # On cible les colonnes F, G, H, I (index 5 à 8)
        # On s'assure qu'elles existent dans les deux fichiers
        target_indices = [5, 6, 7, 8]
        
        if st.button("Lancer la comparaison"):
            try:
                # On prépare un nouveau DataFrame pour les résultats
                # On garde les premières colonnes (A à E) comme identifiants si elles existent
                res_df = df1.iloc[:, 0:5].copy() 

                for idx in target_indices:
                    col_name = df1.columns[idx]
                    
                    # Extraction des valeurs
                    val_ref = df1.iloc[:, idx]
                    val_act = df2.iloc[:, idx]
                    
                    # Calcul de l'écart en %
                    # Formule : ((Actuel - Réf) / Réf) * 100
                    # On gère la division par zéro avec np.where
                    ecart = np.where(val_ref != 0, ((val_act - val_ref) / val_ref) * 100, 0)
                    
                    # Ajout des colonnes au nouveau DataFrame
                    res_df[f"{col_name} (Réf)"] = val_ref
                    res_df[f"{col_name} (Act)"] = val_act
                    res_df[f"{col_name} Δ%"] = ecart

                # --- FONCTION DE STYLISATION ---
                def apply_color(row):
                    styles = [''] * len(row)
                    for i, col in enumerate(row.index):
                        if "Δ%" in col:
                            val = abs(row[col])
                            if val >= seuil_stop:
                                styles[i] = 'background-color: #ff4b4b; color: white; font-weight: bold' # Rouge
                            elif val >= seuil_alerte:
                                styles[i] = 'background-color: #ffff00; color: black' # Jaune
                            else:
                                styles[i] = 'background-color: #c6efce; color: #006100' # Vert
                    return styles

                st.subheader("Résultats de l'analyse")
                st.info(f"Légende : Vert < {seuil_alerte}% | Jaune (Alerte) >= {seuil_alerte}% | Rouge (Stop) >= {seuil_stop}%")
                
                # Affichage avec style
                styled_res = res_df.style.apply(apply_color, axis=1).format(precision=2)
                st.dataframe(styled_res, use_container_width=True)

                # Option de téléchargement
                # (Note: Le style pandas n'est pas exporté nativement en CSV, mais les données oui)
                csv = res_df.to_csv(index=False).encode('utf-8')
                st.download_button("Télécharger le rapport (CSV)", csv, "comparaison.csv", "text/csv")

            except Exception as e:
                st.error(f"Erreur lors de l'analyse : {e}")
                st.warning("Assurez-vous que les deux fichiers ont la même structure de colonnes.")

if __name__ == "__main__":
    main()
