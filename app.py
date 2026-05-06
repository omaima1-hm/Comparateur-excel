import streamlit as st
import pandas as pd
from io import BytesIO

def compare_excel(df1, df2):
    # On définit les colonnes à comparer (F, G, H, I correspondent aux index 5, 6, 7, 8)
    cols_to_compare = ['F', 'G', 'H', 'I']
    
    # Création d'un dataframe de style
    def style_diff(v1, v2):
        if v1 == v2:
            return 'background-color: #C6EFCE; color: #006100;' # Vert
        else:
            return 'background-color: #FFC7CE; color: #9C0006;' # Rouge

    # On s'assure que les deux fichiers ont la même structure pour la zone cible
    # On crée une copie pour appliquer le style
    styled_df = df1.copy()
    
    # Note : Cette approche suppose que les fichiers ont le même nombre de lignes/colonnes
    return df1.style.apply(lambda x: [
        style_diff(df1.iloc[row_idx, col_idx], df2.iloc[row_idx, col_idx]) 
        if df1.columns[col_idx] in cols_to_compare else ''
        for col_idx in range(len(df1.columns))
    ], axis=1)

def main():
    st.set_page_config(page_title="Comparateur Excel", layout="wide")
    st.title("Comparateur de fichiers Excel (Colonnes F à I)")

    col1, col2 = st.columns(2)
    
    with col1:
        file1 = st.file_uploader("Charger le premier fichier (Référence)", type=['xlsx'])
    with col2:
        file2 = st.file_uploader("Charger le deuxième fichier (À comparer)", type=['xlsx'])

    if file1 and file2:
        if st.button("Comparer les fichiers"):
            # Lecture des fichiers
            # usecols="F:I" permet de ne charger que ce qui nous intéresse, 
            # mais ici on charge tout pour l'affichage, en ciblant les colonnes spécifiques
            df1 = pd.read_excel(file1)
            df2 = pd.read_excel(file2)

            # Vérification des dimensions
            if df1.shape != df2.shape:
                st.warning("Attention : Les fichiers n'ont pas la même taille. La comparaison s'arrêtera à la zone commune.")

            # Logique de comparaison et coloration
            # On définit les noms de colonnes basés sur l'index (0=A, 5=F, etc.)
            target_cols = df1.columns[5:9] # Sélectionne F, G, H, I
            
            def highlight_cells(data):
                # On crée un DataFrame de styles vide
                attr = 'background-color: '
                style_df = pd.DataFrame('', index=data.index, columns=data.columns)
                
                for col in target_cols:
                    if col in df2.columns:
                        for row in range(min(len(df1), len(df2))):
                            val1 = df1.at[row, col]
                            val2 = df2.at[row, col]
                            
                            if val1 == val2:
                                style_df.at[row, col] = 'background-color: #d4edda' # Vert clair
                            else:
                                style_df.at[row, col] = 'background-color: #f8d7da' # Rouge clair
                return style_df

            st.subheader("Résultat de la comparaison (Fichier 1 coloré)")
            st.write("Le vert indique une correspondance avec le Fichier 2, le rouge une différence.")
            
            # Affichage du tableau stylisé
            st.dataframe(df1.style.apply(highlight_cells, axis=None), use_container_width=True)

if __name__ == "__main__":
    main()