"""
FICHIER: core/models.py
BUT: Définition de tous les modèles de données pour le système de gestion de laboratoire médical
AUTEUR: Fatimmetou Mohameden 
DATE: 11/10/2025
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class Utilisateur(AbstractUser):
    """
    Modèle d'utilisateur personnalisé étendant AbstractUser de Django
    Gère tous les acteurs du système avec leurs rôles et permissions
    """
    
    # Choix pour le rôle de l'utilisateur dans le système
    ROLE_CHOICES = [
        ('ADMIN', 'Administrateur'),  # Accès complet au système
        ('RESPONSABLE_STOCK', 'Responsable de stock'), # Gestion des stocks
        ('TECHNICIEN', 'Technicien de labo'),  # Réalisation des analyses
        ('CAISSIER', 'Caissier'), # Gestion des paiements
        ('SPECIALISTE', 'Spécialiste médical'), # Interprétation des résultats
    ]
    
    # Choix pour le genre de l'utilisateur
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    # === CHAMPS SUPPLÉMENTAIRES POUR L'UTILISATEUR ===
    # Informations personnelles
    genre = models.CharField(max_length=1, choices=SEXE_CHOICES, blank=True)
    telephone = models.CharField(max_length=20, blank=False) # Champ obligatoire
    adresse = models.TextField(blank=True) # Adresse complète
    nni = models.CharField(max_length=20, blank=True, verbose_name="NNI") # Numéro National d'Identification
    # Informations professionnelles
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='TECHNICIEN')
    date_embauche = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to='photos_utilisateurs/', null=True, blank=True) # Photo de profil
    # 
    def __str__(self):
        """Représentation textuelle de l'utilisateur"""
        return f"{self.get_full_name()} ({self.get_role_display()})"
    
    class Meta:
        """Métadonnées pour l'administration Django"""
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

class Laboratoire(models.Model):
    """
    Modèle stockant les informations de l'établissement/laboratoire
    Contient les données de configuration et d'identité
    """
    
    # === INFORMATIONS IDENTITE DU LABORATOIRE ===
    nom = models.CharField(max_length=200) # Nom officiel du labo
    numero_identification = models.CharField(max_length=50, default="000014") # Numéro d'agrément
    adresse = models.TextField() # Adresse postale complète 
    # Contact
    telephone = models.CharField(max_length=20) # Numéro de téléphone
    email = models.EmailField() # Adresse email de contact
    # === RELATIONS ET MEDIAS ===
    directeur = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, related_name='labo_directeur')
    logo = models.ImageField(upload_to='logos/', null=True, blank=True) # logo du Laboratoire
    # === INFORMATIONS OPERATIONNELLES ===
    horaires_ouverture = models.TextField(default="Lundi-Vendredi: 08:00-18:00\nSamedi: 08:00-13:00")
    date_creation = models.DateField(auto_now_add=True)
    
    class Meta:
        """Métadonnées pour l'administration Django"""
        verbose_name = "Laboratoire" 
        verbose_name_plural = "Informations du laboratoire"
    
    def __str__(self):
        """Représentation textuelle du laboratoire"""
        return self.nom

class TypeAnalyse(models.Model):
    """
    Catalogue des types d'analyses médicales disponibles
    Définit les caractéristiques techniques et tarifaires de chaque analyse
    """
    
    # === CATEGORIES D'ANALYSES ===
    CATEGORIES = [
        ('BIOCHIMIE', 'Biochimie'),
        ('HEMATOLOGIE', 'Hématologie'),
        ('MICROBIOLOGIE', 'Microbiologie'),
        ('IMMUNOLOGIE', 'Immunologie'),
        ('SEROLOGIE', 'Sérologie'),
        ('HORMONOLOGIE', 'Hormonologie'),
    ]
    # === UNITES DE MESURE ===
    UNITES = [
        ('G/L', 'g/L'),
        ('MG/L', 'mg/L'),
        ('MMOL/L', 'mmol/L'),
        ('UI/L', 'UI/L'),
        ('%', 'Pourcentage'),
        ('CELL/MM3', 'cell/mm³'),
    ]
    
    # === CHAMPS PRINCIPAUX ===
    nom = models.CharField(max_length=200) # Nom complet de l'analyse
    code = models.CharField(max_length=50, unique=True,) # Code unique d'identification
    categorie = models.CharField(max_length=50, choices=CATEGORIES)
    description = models.TextField(blank=True) # Description détaillée
    
    # === ASPECTS TARIFAIRES ET DELAIS ===
    prix = models.DecimalField(max_digits=10, decimal_places=2, default=0) # Prix en unité monétaire
    delai_jours = models.IntegerField(default=1, help_text="Délai en jours") # Délai principal en jours
    delai_heures = models.IntegerField(default=0, help_text="Délai en heures supplémentaires") # Heures supplémentaires
    
    # === SPECIFICATIONS TECHNIQUES ===
    unite_mesure = models.CharField(max_length=20, choices=UNITES, blank=True) # Unité de mesure du résultat
    equipement_requis = models.CharField(max_length=200, blank=True) # Équipement nécessaire
    reactif_consommable = models.CharField(max_length=200, blank=True) # Consommables utilisés
    # === METADONNEES ===
    commentaire = models.TextField(blank=True) # Commentaires divers
    actif = models.BooleanField(default=True) # Activation/désactivation
    
    class Meta:
        """Métadonnées pour l'administration Django"""
        verbose_name = "Type d'analyse"
        verbose_name_plural = "Types d'analyse"
    
    def __str__(self):
        """Représentation textuelle du type d'analyse"""
        return f"{self.code} - {self.nom}"
    # Propriété
    @property
    def delai_total(self):
        """
        Propriété calculée : retourne le délai total formaté
        Exemple: "2j 4h" ou "1j" si pas d'heures supplémentaires
        """
        if self.delai_heures > 0:
            return f"{self.delai_jours}j {self.delai_heures}h"
        return f"{self.delai_jours}j"

class Specialite(models.Model):
    """
    Spécialités médicales pour organiser les analyses par domaine d'expertise
    Permet de grouper les analyses et d'assigner des responsables
    """
    # === CHAMPS PRINCIPAUX ===
    nom = models.CharField(max_length=200) # Nom de la spécialité
    code = models.CharField(max_length=50, unique=True) # Code unique
    description = models.TextField(blank=True) # Description de la spécialité
    # === RELATIONS ===
    analyses_associees = models.ManyToManyField(TypeAnalyse, related_name='specialites') # Analyses liées
    responsable = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True) # Responsable de spécialité
    # === METADONNEES ===
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        """Métadonnées pour l'administration Django"""
        verbose_name = "Spécialité"
        verbose_name_plural = "Spécialités"
    
    def __str__(self):
        """Représentation textuelle de la spécialité"""
        return f"{self.code} - {self.nom}"

class DemandeAnalyse(models.Model):
    """
    Demande d'analyse médicale - coeur du processus métier
    Gère le cycle de vie complet d'une demande d'analyse
    """
    
    # === STATUTS POSSIBLES D'UNE DEMANDE ===
    STATUT_CHOICES = [
        ('NOUVELLE', 'Nouvelle'), # Demande créée, en attente de traitement
        ('EN_COURS', 'En cours'), # Analyses en cours de réalisation
        ('TERMINEE', 'Terminée'), # Toutes les analyses terminées
        ('ANNULEE', 'Annulée'),   # Demande annulée
    ]
    
    # === CHOIX GENRE PATIENT ===
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    # === NUMEROTATION UNIQUE ===
    numero_demande = models.CharField(max_length=50, unique=True) # Numéro auto-généré
    
    # === INFORMATIONS DU DEMANDEUR ===
    nom_demandeur = models.CharField(max_length=200) # Personne qui commande
    telephone_demandeur = models.CharField(max_length=20) # Contact du demandeur
    
    # === INFORMATIONS DU PATIENT ===
    nom_patient = models.CharField(max_length=200) # Nom complet du patient
    genre_patient = models.CharField(max_length=1, choices=SEXE_CHOICES) # Genre du patient
    adresse_patient = models.TextField() # Adresse du patient
    date_naissance_patient = models.DateField() # Date de naissance (pour calcul âge)
    
    # === ANALYSES DEMANDEES (RELATION MANY-TO-MANY VIA MODELE INTERMEDIAIRE) ===
    analyses = models.ManyToManyField(TypeAnalyse, through='LigneDemandeAnalyse')
    
    # === INFORMATIONS CLINIQUES ET SUIVI ===
    renseignements_cliniques = models.TextField(blank=True) # Contexte médical
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='NOUVELLE') # État courant
    date_demande = models.DateTimeField(auto_now_add=True,editable=True) # Date de création auto
    created_by = models.ForeignKey(Utilisateur, on_delete=models.PROTECT) # Utilisateur créateur

    class Meta:
        """Métadonnées pour l'administration Django"""
        verbose_name = "Demande d'analyse"
        verbose_name_plural = "Demandes d'analyse"
    
    def __str__(self):
        """Représentation textuelle de la demande"""
        return f"Demande {self.numero_demande} - {self.nom_patient}"
    
    @property
    def total_prix(self):
        """
        Propriété calculée : somme le prix de toutes les analyses de la demande
        Utilisé pour la facturation
        """
        return sum(ligne.analyse.prix for ligne in self.lignes.all())
    
    def save(self, *args, **kwargs):
        """
        Surcharge de la méthode save pour générer automatiquement le numéro de demande
        Format: DEM{année}{mois}{numéro incrémental sur 4 digits}
        Exemple: DEM2025100001
        """
        
        if not self.numero_demande:
            # Récupère la dernière demande pour incrémenter
            last_demande = DemandeAnalyse.objects.order_by('-id').first()
            last_id = last_demande.id if last_demande else 0
            # Génération du numéro unique
            self.numero_demande = f"DEM{timezone.now().strftime('%Y%m')}{(last_id + 1):04d}"
        super().save(*args, **kwargs)

class LigneDemandeAnalyse(models.Model):
    """
    Modèle intermédiaire riche pour la relation DemandeAnalyse - TypeAnalyse
    Stocke les résultats et informations d'exécution pour chaque analyse d'une demande
    """
    
    # === RELATIONS PRINCIPALES ===
    demande = models.ForeignKey(DemandeAnalyse, on_delete=models.CASCADE, related_name='lignes') # Demande parente
    analyse = models.ForeignKey(TypeAnalyse, on_delete=models.CASCADE) # Type d'analyse
    # === RESULTATS ET INTERPRETATION ===
    resultat = models.TextField(blank=True) # Valeur du résultat
    valeur_normale = models.CharField(max_length=100, blank=True) # Plage de normalité
    commentaire_technicien = models.TextField(blank=True) # Commentaires du technicien
    # === TRACABILITE ===
    date_realisation = models.DateTimeField(null=True, blank=True) # Date de réalisation
    technicien = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, blank=True) # Technicien exécutant
    
    class Meta:
        """Contrainte d'unicité : une analyse ne peut apparaître qu'une fois par demande"""
        unique_together = ['demande', 'analyse']

class Article(models.Model):
    """
    Gestion du stock des articles (réactifs, consommables, équipements)
    Système d'alerte pour les stocks faibles
    """
    
    # === CATEGORIES D'ARTICLES ===
    CATEGORIES = [
        ('REACTIF', 'Réactif'), # Produits chimiques et réactifs
        ('CONSOMMABLE', 'Consommable'), # Matériel à usage unique
        ('EQUIPEMENT', 'Équipement'),  # Matériel durable
        ('MEDICAMENT', 'Médicament'), # Produits pharmaceutiques
    ]
    
    # === IDENTIFICATION ===
    code = models.CharField(max_length=50, unique=True) # Code article unique
    nom = models.CharField(max_length=200) # Désignation complète
    categorie = models.CharField(max_length=20, choices=CATEGORIES) # Catégorie de l'article
    # === GESTION DE STOCK ===
    quantite_stock = models.IntegerField(default=0) # Stock actuel
    quantite_seuil = models.IntegerField(default=10, help_text="Seuil d'alerte")  # Seuil minimum
    unite = models.CharField(max_length=20, default="Unité") # Unité de mesure
    # === FOURNISSEUR ET APPROVISIONNEMENT ===
    fournisseur = models.CharField(max_length=200, blank=True) # Fournisseur principal
    date_derniere_commande = models.DateField(null=True, blank=True) # Dernière commande
    # === ETAT ===
    actif = models.BooleanField(default=True) # Article actif/inactif
    
    class Meta:
        """Métadonnées pour l'administration Django"""
        verbose_name = "Article"
        verbose_name_plural = "Articles"
    
    def __str__(self):
        """Représentation textuelle de l'article"""
        return f"{self.code} - {self.nom}"
    
    @property
    def statut_stock(self):
        """
        Propriété calculée : détermine l'état du stock
        - RUPTURE : stock épuisé
        - ALERTE : stock inférieur au seuil
        - NORMAL : stock suffisant
        """
        if self.quantite_stock <= 0:
            return 'RUPTURE'
        elif self.quantite_stock < self.quantite_seuil:
            return 'ALERTE'
        else:
            return 'NORMAL'
    
    @property
    def pourcentage_stock(self):
        """
        Propriété calculée : pourcentage du stock par rapport au seuil d'alerte
        Retourne un pourcentage entre 0 et 100%
        """
        if self.quantite_seuil > 0:
            return min(100, (self.quantite_stock / self.quantite_seuil) * 100)
        return 0

class Notification(models.Model):
    TYPES = [
        ('DEMANDE_NOUVELLE', 'Nouvelle demande'),
        ('RESULTAT_PRÊT', 'Résultat disponible'),
        ('ALERTE_STOCK', 'Alerte stock bas'),
        ('RETARD_ANALYSE', 'Analyse en retard'),
    ]
    
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    type_notification = models.CharField(max_length=50, choices=TYPES)
    message = models.TextField()
    lien = models.CharField(max_length=200, blank=True)
    lue = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

# === RELATION MANY-TO-MANY DYNAMIQUE ===
# Ajoute la relation ManyToMany après la définition de TypeAnalyse
# Permet de gérer les analyses autorisées pour chaque utilisateur
Utilisateur.add_to_class(
    'analyses_autorisees', 
    models.ManyToManyField(TypeAnalyse, blank=True)
)