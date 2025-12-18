-- TABLE: core_utilisateur
CREATE TABLE core_utilisateur (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    password VARCHAR(128) NOT NULL,
    last_login DATETIME,
    is_superuser BOOLEAN NOT NULL,
    username VARCHAR(150) UNIQUE NOT NULL,
    first_name VARCHAR(150) NOT NULL,
    last_name VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL,
    is_staff BOOLEAN NOT NULL,
    is_active BOOLEAN NOT NULL,
    date_joined DATETIME NOT NULL,
    genre CHAR(1) CHECK (genre IN ('M', 'F')),
    telephone VARCHAR(20) NOT NULL,
    adresse TEXT,
    nni VARCHAR(20),
    role VARCHAR(20) NOT NULL CHECK (role IN ('ADMIN', 'RESPONSABLE_STOCK', 'TECHNICIEN', 'CAISSIER', 'SPECIALISTE')),
    date_embauche DATE,
    photo VARCHAR(100),
    CONSTRAINT valid_role CHECK (role IN ('ADMIN', 'RESPONSABLE_STOCK', 'TECHNICIEN', 'CAISSIER', 'SPECIALISTE'))
);

-- TABLE: core_laboratoire
CREATE TABLE core_laboratoire (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom VARCHAR(200) NOT NULL,
    numero_identification VARCHAR(50) DEFAULT '000014',
    adresse TEXT NOT NULL,
    telephone VARCHAR(20) NOT NULL,
    email VARCHAR(254) NOT NULL,
    directeur_id INTEGER,
    logo VARCHAR(100),
    horaires_ouverture TEXT DEFAULT 'Lundi-Vendredi: 08:00-18:00\nSamedi: 08:00-13:00',
    date_creation DATE DEFAULT CURRENT_DATE,
    FOREIGN KEY (directeur_id) REFERENCES core_utilisateur(id) ON DELETE SET NULL
);

-- TABLE: core_typeanalyse
CREATE TABLE core_typeanalyse (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom VARCHAR(200) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    categorie VARCHAR(50) NOT NULL CHECK (categorie IN ('BIOCHIMIE', 'HEMATOLOGIE', 'MICROBIOLOGIE', 'IMMUNOLOGIE', 'SEROLOGIE', 'HORMONOLOGIE')),
    description TEXT,
    prix DECIMAL(10,2) DEFAULT 0,
    delai_jours INTEGER DEFAULT 1,
    delai_heures INTEGER DEFAULT 0,
    unite_mesure VARCHAR(20) CHECK (unite_mesure IN ('G/L', 'MG/L', 'MMOL/L', 'UI/L', '%', 'CELL/MM3')),
    equipement_requis VARCHAR(200),
    reactif_consommable VARCHAR(200),
    commentaire TEXT,
    actif BOOLEAN DEFAULT 1
);

-- TABLE: core_specialite
CREATE TABLE core_specialite (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom VARCHAR(200) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    responsable_id INTEGER,
    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (responsable_id) REFERENCES core_utilisateur(id) ON DELETE SET NULL
);

-- TABLE: core_specialite_analyses_associees (Table de liaison)
CREATE TABLE core_specialite_analyses_associees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    specialite_id INTEGER NOT NULL,
    typeanalyse_id INTEGER NOT NULL,
    FOREIGN KEY (specialite_id) REFERENCES core_specialite(id) ON DELETE CASCADE,
    FOREIGN KEY (typeanalyse_id) REFERENCES core_typeanalyse(id) ON DELETE CASCADE,
    UNIQUE(specialite_id, typeanalyse_id)
);

-- TABLE: core_demandeanalyse
CREATE TABLE core_demandeanalyse (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_demande VARCHAR(50) UNIQUE NOT NULL,
    nom_demandeur VARCHAR(200) NOT NULL,
    telephone_demandeur VARCHAR(20) NOT NULL,
    nom_patient VARCHAR(200) NOT NULL,
    genre_patient CHAR(1) NOT NULL CHECK (genre_patient IN ('M', 'F')),
    adresse_patient TEXT NOT NULL,
    date_naissance_patient DATE NOT NULL,
    renseignements_cliniques TEXT,
    statut VARCHAR(20) DEFAULT 'NOUVELLE' CHECK (statut IN ('NOUVELLE', 'EN_COURS', 'TERMINEE', 'ANNULEE')),
    date_demande DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by_id INTEGER NOT NULL,
    FOREIGN KEY (created_by_id) REFERENCES core_utilisateur(id) ON DELETE CASCADE
);

-- TABLE: core_lignedemandeanalyse
CREATE TABLE core_lignedemandeanalyse (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    demande_id INTEGER NOT NULL,
    analyse_id INTEGER NOT NULL,
    resultat TEXT,
    valeur_normale VARCHAR(100),
    commentaire_technicien TEXT,
    date_realisation DATETIME,
    technicien_id INTEGER,
    FOREIGN KEY (demande_id) REFERENCES core_demandeanalyse(id) ON DELETE CASCADE,
    FOREIGN KEY (analyse_id) REFERENCES core_typeanalyse(id) ON DELETE CASCADE,
    FOREIGN KEY (technicien_id) REFERENCES core_utilisateur(id) ON DELETE SET NULL,
    UNIQUE(demande_id, analyse_id)
);

-- TABLE: core_article
CREATE TABLE core_article (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code VARCHAR(50) UNIQUE NOT NULL,
    nom VARCHAR(200) NOT NULL,
    categorie VARCHAR(20) NOT NULL CHECK (categorie IN ('REACTIF', 'CONSOMMABLE', 'EQUIPEMENT', 'MEDICAMENT')),
    quantite_stock INTEGER DEFAULT 0,
    quantite_seuil INTEGER DEFAULT 10,
    unite VARCHAR(20) DEFAULT 'Unité',
    fournisseur VARCHAR(200),
    date_derniere_commande DATE,
    actif BOOLEAN DEFAULT 1
);

-- TABLE: core_utilisateur_analyses_autorisees (Table de liaison)
CREATE TABLE core_utilisateur_analyses_autorisees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utilisateur_id INTEGER NOT NULL,
    typeanalyse_id INTEGER NOT NULL,
    FOREIGN KEY (utilisateur_id) REFERENCES core_utilisateur(id) ON DELETE CASCADE,
    FOREIGN KEY (typeanalyse_id) REFERENCES core_typeanalyse(id) ON DELETE CASCADE,
    UNIQUE(utilisateur_id, typeanalyse_id)
);

-- INDEXES POUR PERFORMANCE
CREATE INDEX idx_utilisateur_role ON core_utilisateur(role);
CREATE INDEX idx_utilisateur_actif ON core_utilisateur(is_active);
CREATE INDEX idx_analyse_categorie ON core_typeanalyse(categorie);
CREATE INDEX idx_analyse_actif ON core_typeanalyse(actif);
CREATE INDEX idx_demande_statut ON core_demandeanalyse(statut);
CREATE INDEX idx_demande_date ON core_demandeanalyse(date_demande);
CREATE INDEX idx_demande_created_by ON core_demandeanalyse(created_by_id);
CREATE INDEX idx_ligne_demande ON core_lignedemandeanalyse(demande_id);
CREATE INDEX idx_ligne_analyse ON core_lignedemandeanalyse(analyse_id);
CREATE INDEX idx_article_categorie ON core_article(categorie);
CREATE INDEX idx_article_actif ON core_article(actif);
CREATE INDEX idx_article_stock ON core_article(quantite_stock);

-- VUES SQL POUR LES RAPPORTS
CREATE VIEW vw_stats_demande AS
SELECT 
    DATE(date_demande) as jour,
    COUNT(*) as total_demandes,
    COUNT(CASE WHEN statut = 'NOUVELLE' THEN 1 END) as nouvelles,
    COUNT(CASE WHEN statut = 'EN_COURS' THEN 1 END) as en_cours,
    COUNT(CASE WHEN statut = 'TERMINEE' THEN 1 END) as terminees,
    COUNT(CASE WHEN statut = 'ANNULEE' THEN 1 END) as annulees
FROM core_demandeanalyse
GROUP BY DATE(date_demande);

CREATE VIEW vw_stock_alerte AS
SELECT 
    code,
    nom,
    categorie,
    quantite_stock,
    quantite_seuil,
    CASE 
        WHEN quantite_stock <= 0 THEN 'RUPTURE'
        WHEN quantite_stock < quantite_seuil THEN 'ALERTE'
        ELSE 'NORMAL'
    END as statut,
    ROUND((quantite_stock * 100.0 / quantite_seuil), 2) as pourcentage
FROM core_article
WHERE actif = 1
ORDER BY quantite_stock ASC;

CREATE VIEW vw_analyses_populaires AS
SELECT 
    ta.id,
    ta.code,
    ta.nom,
    ta.categorie,
    ta.prix,
    COUNT(lda.id) as total_demandes,
    ROUND(AVG(ta.prix), 2) as prix_moyen_demande
FROM core_typeanalyse ta
LEFT JOIN core_lignedemandeanalyse lda ON ta.id = lda.analyse_id
WHERE ta.actif = 1
GROUP BY ta.id, ta.code, ta.nom, ta.categorie, ta.prix
ORDER BY total_demandes DESC;