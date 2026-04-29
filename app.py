import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import matplotlib.ticker as ticker

# Configuration de la page
st.set_page_config(
    page_title="Analyse des habitudes d'étude",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Personnalisation CSS pour une meilleure apparence
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        color: white;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .student-card {
        background-color: #e8f4f8;
        padding: 0.8rem;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# En-tête personnalisé
st.markdown("""
<div class="main-header">
    <h1> Studyloop </h1>
    <p style="font-size: 1.2rem;">Analyse des habitudes d'étude et performance académique</p>
</div>
""", unsafe_allow_html=True)

# ============================================
# FONCTION POUR FORMATER LES AXES EN ENTIERS
# ============================================
def format_axis_integer(ax):
    """Formate les axes pour afficher des entiers sans virgules"""
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{int(x)}'))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f'{int(y)}'))
    return ax

# ============================================
# SIDEBAR - Navigation simplifiée
# ============================================
with st.sidebar:
    st.title(" Navigation")
    page = st.radio(
        "Choisissez une section",
        [" Collecte de données", " Analyse descriptive", " Corrélations", " Données brutes"]
    )

# ============================================
# INITIALISATION DU FICHIER DE DONNÉES
# ============================================
DATA_FILE = "etudiants_data.csv"

def init_dataframe():
    """Crée un DataFrame vide avec les bonnes colonnes si le fichier n'existe pas"""
    columns = {
        "Date": [],
        "Nom": [],
        "Matricule": [],
        "Age": [],
        "Niveau": [],
        "Filiere": [],
        "HeuresEtude": [],
        "SeancesParJour": [],
        "MethodePreferee": [],
        "UtiliseIA": [],
        "PrendNotes": [],
        "GroupeEtude": [],
        "SommeilAvantExamen": [],
        "StressNiveau": [],
        "NoteExam": [],
        "Travail_groupe": [],
        "Cafe_par_jour": [],
        "ActiviteSportive": []
    }
    df = pd.DataFrame(columns)
    df.to_csv(DATA_FILE, index=False)
    return df

# Chargement des données existantes
try:
    df = pd.read_csv(DATA_FILE)
    if df.empty:
        df = init_dataframe()
except FileNotFoundError:
    df = init_dataframe()

# ============================================
# FONCTION POUR VALIDER LE MATRICULE
# ============================================
def is_matricule_unique(matricule, df_existant):
    """Vérifie si le matricule est unique"""
    if df_existant.empty:
        return True
    return matricule not in df_existant['Matricule'].values

# ============================================
# SECTION 1: COLLECTE DE DONNÉES
# ============================================
if page == " Collecte de données":
    st.header(" Formulaire d'enregistrement des habitudes d'étude")
    
    with st.form("study_form", clear_on_submit=True):
        # Section identification de l'étudiant
        st.subheader(" Identification de l'étudiant")
        col_id1, col_id2 = st.columns(2)
        with col_id1:
            nom = st.text_input("Nom complet de l'étudiant", placeholder="Ex: Urielle")
        with col_id2:
            matricule = st.text_input("Matricule", placeholder="Ex: 24F2780")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(" Informations personnelles")
            age = st.slider("Âge", 16, 60, 21)
            niveau = st.selectbox("Niveau d'étude", [
                "Lycée", "Licence 1", "Licence 2", "Licence 3", 
                "Master 1", "Master 2", "Doctorat", "Formation professionnelle"
            ])
            filiere = st.selectbox("Filière/Domaine", [
                "Informatique", "Mathématiques", "Physique", "Biologie", 
                "Chimie", "Lettres", "Droit", "Économie", "Médecine", "ICT", "Energie renouvelable"
            ])
            
            st.subheader(" Méthodologie de travail")
            methode_preferee = st.selectbox("Méthode d'étude préférée", [
                "Lecture seule", "Prises de notes", "Recherches", 
                "Exercices pratiques", "Vidéo/tutoriels", "Auto-explications"
            ])
            prend_notes = st.radio("Prenez-vous des notes ?", ["Toujours", "Souvent", "Parfois", "Jamais"])
            travail_groupe = st.radio("Préférez-vous le travail en groupe ?", ["Oui, toujours", "Parfois", "Non, seul"])
        
        with col2:
            st.subheader(" Quantité d'étude")
            heures_etude = st.slider("Heures d'étude par jour", 0, 12, 3)
            seances_par_jour = st.number_input("Nombre de sessions d'étude par jour", 1, 10, 3)
            
            st.subheader(" Habitudes complémentaires")
            utilise_ia = st.radio("Utilisez-vous l'IA (ChatGPT, etc.) pour étudier ?", ["Oui, très souvent", "Oui, parfois", "Rarement", "Jamais"])
            groupe_etude = st.radio("Faites-vous partie d'un groupe d'étude ?", ["Oui, régulier", "Occasionnel", "Non"])
            sport = st.radio("Pratiquez-vous une activité sportive ?", ["Oui, régulièrement", "Occasionnellement", "Non"])
            
            st.subheader(" Bien-être et performance")
            sommeil = st.slider("Heures de sommeil la veille d'un examen", 2, 10, 7)
            stress = st.slider("Niveau de stress perçu (1=faible, 10=élevé)", 1, 10, 5)
            cafe = st.slider("Tasses de café/thé par jour", 0, 10, 2)
            note = st.slider("Dernière note obtenue (sur 20)", 0, 20, 12)
        
        # Bouton de soumission
        submit = st.form_submit_button(" Enregistrer mes données", use_container_width=True)
        
        if submit:
            # Validation des champs obligatoires
            if not nom.strip():
                st.error(" Veuillez entrer le nom de l'étudiant")
            elif not matricule.strip():
                st.error(" Veuillez entrer le matricule de l'étudiant")
            elif not is_matricule_unique(matricule, df):
                st.error(f" Le matricule '{matricule}' existe déjà dans la base de données")
            else:
                nouvelle_donnee = pd.DataFrame([{
                    "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Nom": nom.strip().upper(),
                    "Matricule": matricule.strip().upper(),
                    "Age": age,
                    "Niveau": niveau,
                    "Filiere": filiere,
                    "HeuresEtude": heures_etude,
                    "SeancesParJour": seances_par_jour,
                    "MethodePreferee": methode_preferee,
                    "UtiliseIA": utilise_ia,
                    "PrendNotes": prend_notes,
                    "GroupeEtude": groupe_etude,
                    "SommeilAvantExamen": sommeil,
                    "StressNiveau": stress,
                    "NoteExam": note,
                    "Travail_groupe": travail_groupe,
                    "Cafe_par_jour": cafe,
                    "ActiviteSportive": sport
                }])
                
                df_combine = pd.concat([df, nouvelle_donnee], ignore_index=True)
                df_combine.to_csv(DATA_FILE, index=False)
                
                # Message de succès personnalisé
                st.success(f" Étudiant **{nom.strip().upper()}** (Matricule: {matricule.strip().upper()}) enregistré avec succès !")
                st.balloons()

# ============================================
# SECTION 2: ANALYSE DESCRIPTIVE
# ============================================
elif page == " Analyse descriptive":
    if df.empty:
        st.warning(" Aucune donnée disponible. Commencez par ajouter des étudiants via la section 'Collecte de données'.")
    else:
        st.header(" Statistiques descriptives des habitudes d'étude")
        
        # KPI principaux
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(" Nombre d'étudiants", len(df))
        with col2:
            st.metric(" Moyenne heures/jour", f"{df['HeuresEtude'].mean():.1f} h")
        with col3:
            st.metric(" Note moyenne", f"{df['NoteExam'].mean():.1f}/20")
        with col4:
            st.metric(" Sommeil moyen examen", f"{df['SommeilAvantExamen'].mean():.1f} h")
        
        st.markdown("---")
        
        # Onglets pour différentes visualisations
        tab1, tab2, tab3, tab4 = st.tabs([
            " Étude vs Performance", 
            " Par filière", 
            " Bien-être", 
            " Méthodes d'étude"
        ])
        
        with tab1:
            st.subheader("Relation entre heures d'étude et notes")
            fig, ax = plt.subplots(figsize=(10, 6))
            scatter = ax.scatter(df['HeuresEtude'], df['NoteExam'], 
                                c=df['StressNiveau'], cmap='coolwarm', 
                                s=100, alpha=0.6, edgecolors='black')
            ax.set_xlabel("Heures d'étude par jour")
            ax.set_ylabel("Note obtenue (/20)")
            ax.set_title("Heures d'étude vs Performance académique\n(La couleur représente le niveau de stress)")
            plt.colorbar(scatter, label="Niveau de stress")
            
            # Formatage des axes en entiers
            ax = format_axis_integer(ax)
            
            st.pyplot(fig)
            
            # Groupe par tranche d'heures
            df['GroupeHeures'] = pd.cut(df['HeuresEtude'], bins=[0, 2, 4, 6, 8, 20], 
                                        labels=['0-2h', '2-4h', '4-6h', '6-8h', '8h+'])
            perf_par_heures = df.groupby('GroupeHeures')['NoteExam'].agg(['mean', 'count']).round(2)
            st.dataframe(perf_par_heures.rename(columns={'mean': 'Note moyenne', 'count': 'Nb étudiants'}))
        
        with tab2:
            st.subheader("Performance par filière")
            perf_filiere = df.groupby('Filiere')['NoteExam'].agg(['mean', 'std', 'count']).round(2)
            perf_filiere = perf_filiere.sort_values('mean', ascending=False)
            
            fig, ax = plt.subplots(figsize=(10, 5))
            bars = ax.bar(range(len(perf_filiere)), perf_filiere['mean'].values, 
                         color='skyblue', edgecolor='black')
            ax.set_xticks(range(len(perf_filiere)))
            ax.set_xticklabels(perf_filiere.index, rotation=45, ha='right')
            ax.set_ylabel("Note moyenne (/20)")
            ax.set_title("Notes moyennes par filière")
            
            # Ajouter les valeurs sur les barres
            for bar, val in zip(bars, perf_filiere['mean'].values):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                       f'{val:.1f}', ha='center', fontweight='bold')
            
            # Formatage des axes en entiers
            ax = format_axis_integer(ax)
            
            plt.tight_layout()
            st.pyplot(fig)
            st.dataframe(perf_filiere)
        
        with tab3:
            st.subheader("Impact du sommeil et du stress sur les performances")
            fig, axes = plt.subplots(1, 2, figsize=(12, 5))
            
            # Sommeil vs Note
            axes[0].scatter(df['SommeilAvantExamen'], df['NoteExam'], 
                          alpha=0.6, c='green', edgecolors='black')
            axes[0].set_xlabel("Heures de sommeil avant examen")
            axes[0].set_ylabel("Note (/20)")
            axes[0].set_title("Sommeil vs Performance")
            
            # Stress vs Note  
            axes[1].scatter(df['StressNiveau'], df['NoteExam'], 
                          alpha=0.6, c='red', edgecolors='black')
            axes[1].set_xlabel("Niveau de stress (1-10)")
            axes[1].set_ylabel("Note (/20)")
            axes[1].set_title("Stress vs Performance")
            
            # Formatage des axes en entiers
            for ax in axes:
                ax = format_axis_integer(ax)
            
            plt.tight_layout()
            st.pyplot(fig)
            
            # Calcul des corrélations
            corr_sommeil = df['SommeilAvantExamen'].corr(df['NoteExam'])
            corr_stress = df['StressNiveau'].corr(df['NoteExam'])
            col1, col2 = st.columns(2)
            with col1:
                st.info(f" Corrélation sommeil/note: **{corr_sommeil:.3f}**")
                st.caption("Valeur positive = plus on dort, meilleure est la note")
            with col2:
                st.warning(f" Corrélation stress/note: **{corr_stress:.3f}**")
                st.caption("Valeur négative = plus de stress → note plus basse")
        
        with tab4:
            st.subheader("Efficacité des méthodes d'étude")
            perf_methode = df.groupby('MethodePreferee')['NoteExam'].mean().sort_values(ascending=False)
            
            fig, ax = plt.subplots(figsize=(10, 5))
            bars = ax.bar(range(len(perf_methode)), perf_methode.values, color='teal', edgecolor='black')
            ax.set_xticks(range(len(perf_methode)))
            ax.set_xticklabels(perf_methode.index, rotation=45, ha='right')
            ax.set_ylabel("Note moyenne (/20)")
            ax.set_title("Note moyenne par méthode d'étude préférée")
            ax.set_ylim(0, 20)
            
            # Ajouter les valeurs sur les barres
            for bar, val in zip(bars, perf_methode.values):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                       f'{val:.1f}', ha='center', fontweight='bold')
            
            # Formatage des axes en entiers
            ax = format_axis_integer(ax)
            
            plt.tight_layout()
            st.pyplot(fig)

# ============================================
# SECTION 3: CORRÉLATIONS
# ============================================
elif page == " Corrélations":
    if df.empty:
        st.warning(" Aucune donnée disponible.")
    else:
        st.header(" Matrice de corrélation entre variables numériques")
        
        st.markdown("""
        Cette matrice montre comment les différentes habitudes d'étude sont liées entre elles.
        - **Couleurs chaudes (rouges)** : corrélation positive
        - **Couleurs froides (bleues)** : corrélation négative
        """)
        
        # Sélection des colonnes numériques
        cols_numeriques = ['Age', 'HeuresEtude', 'SeancesParJour', 
                          'SommeilAvantExamen', 'StressNiveau', 'NoteExam', 'Cafe_par_jour']
        
        corr_matrix = df[cols_numeriques].corr()
        
        # Heatmap avec annotations
        fig, ax = plt.subplots(figsize=(10, 8))
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdBu_r', 
                   center=0, fmt='.2f', square=True, 
                   linewidths=0.5, ax=ax, cbar_kws={"shrink": 0.8})
        ax.set_title("Matrice des corrélations", fontsize=14, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
        
        st.markdown("---")
        st.subheader(" Interprétations clés")
        
        # Extraire les corrélations les plus fortes avec la note
        corr_avec_note = corr_matrix['NoteExam'].drop('NoteExam').sort_values(ascending=False)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("** Facteurs qui améliorent la note**")
            facteurs_positifs = False
            for var, corr in corr_avec_note.items():
                if corr > 0:
                    st.write(f"• **{var}**: {corr:.3f}")
                    facteurs_positifs = True
            if not facteurs_positifs:
                st.info("Aucun facteur avec corrélation positive significative")
        
        with col2:
            st.markdown("** Facteurs qui diminuent la note**")
            facteurs_negatifs = False
            for var, corr in corr_avec_note.items():
                if corr < 0:
                    st.write(f"• **{var}**: {corr:.3f}")
                    facteurs_negatifs = True
            if not facteurs_negatifs:
                st.info("Aucun facteur avec corrélation négative significative")

# ============================================
# SECTION 5: DONNÉES BRUTES
# ============================================
elif page == " Données brutes":
    if df.empty:
        st.warning(" Aucune donnée disponible.")
    else:
        st.header(" Toutes les données collectées")
        
        # Filtres
        st.subheader(" Filtres")
        col1, col2, col3 = st.columns(3)
        with col1:
            filtre_filiere = st.multiselect("Filtrer par filière", df['Filiere'].unique())
        with col2:
            nom_recherche = st.text_input("Rechercher par nom", placeholder="Entrez un nom...")
        with col3:
            note_min, note_max = st.slider("Intervalle de notes", 0.0, 20.0, (0.0, 20.0))
        
        df_filtre = df.copy()
        if filtre_filiere:
            df_filtre = df_filtre[df_filtre['Filiere'].isin(filtre_filiere)]
        if nom_recherche:
            df_filtre = df_filtre[df_filtre['Nom'].str.contains(nom_recherche.upper(), na=False)]
        df_filtre = df_filtre[(df_filtre['NoteExam'] >= note_min) & (df_filtre['NoteExam'] <= note_max)]
        
        # Affichage des colonnes importantes en premier
        cols_affichage = ['Nom', 'Matricule', 'Filiere', 'Niveau', 'NoteExam', 
                          'HeuresEtude', 'SommeilAvantExamen', 'StressNiveau', 'Date']
        cols_disponibles = [col for col in cols_affichage if col in df_filtre.columns]
        st.dataframe(df_filtre[cols_disponibles], use_container_width=True)
        
        # Export
        csv = df_filtre.to_csv(index=False).encode('utf-8')
        st.download_button(
            " Télécharger les données filtrées (CSV)",
            csv,
            "donnees_etudiants.csv",
            "text/csv",
            use_container_width=True
        )
        
        st.subheader(" Résumé des données")
        st.write(f"**Total des enregistrements:** {len(df_filtre)}")