# Projet Django Gestion Laboratoire Médical

## 🚀 PARTIE 1: PRÉPARATION ET CONFIGURATION

### Étape 1: Installation de l'environnement

__📦 Prérequis:__

    Python 3.8+

    Pip (gestionnaire de packages)

    Éditeur de code (VS Code recommandé)

```bash
# Créer une répertoire `gestion_lab` et Se déplacer dans ce dossier
mkdir gestion_lab && cd gestion_lab
```

__🔧 Installation:__

```py
# 1. Créer un environnement virtuel
python -m venv .env
# 2. Activer l'environnement
# Windows:
.env\Scripts\activate
# Linux/Mac:
source .env/bin/activate
# 3. Installer Django et pillow
pip install django pillow
# 4. Vérifier l'installation
python -m django --version
```

### Étape 2: Création du projet Django

__📁 Structure du projet:__

```py

# 1. Créer le projet Django

django-admin startproject gestion_lab .

# 2. Créer l'application principale

python manage.py startapp core

# 3. Structure finale attendue:

gestion_lab/
├── manage.py
├── gestion_lab/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── core/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    ├── views.py
    └── migrations/
        └── __init__.py
```

### Étape 3: Configuration de base

__🔧 Modifier `laboratoire_project/settings.py`:__

```py
# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    ...,
    ...,
    'core',  # Notre application principale
]
...
...
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Dossier templates global
        'APP_DIRS': True,
        ...
    },
]
# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'gestion_labDB.sqlite3',
    }
}
...
# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']  # Dossier static global
STATIC_ROOT = BASE_DIR / 'staticfiles'    # Pour la production

# Media files (uploads)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Login/Logout URLs
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'
LOGIN_URL = 'login'
...
```

__✅ Test de configuration:__

```py
# Lancer les migrations initiales
python manage.py migrate

# Créer un superutilisateur
python manage.py createsuperuser
# → Nom d'utilisateur: admin
# → Email: admin@laboratoire.com  
# → Mot de passe: admin123

# Tester le serveur
python manage.py runserver
```

## 🗃️ PARTIE 2: DÉVELOPPEMENT DES MODÈLES

### Étape 4: Création des modèles de données

__📊 Structure complète des modèles - `core/models.py`:__

```py
"""
FICHIER: core/models.py
BUT: Définition de tous les modèles de données
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class Utilisateur(AbstractUser):
    """Utilisateur personnalisé avec rôles étendus"""
    
    ROLE_CHOICES = [
        ('ADMIN', 'Administrateur'),
        ('RESPONSABLE_STOCK', 'Responsable de stock'),
        ('TECHNICIEN', 'Technicien de labo'),
        ('CAISSIER', 'Caissier'),
        ('SPECIALISTE', 'Spécialiste médical'),
    ]
    
    GENRE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    # Champs supplémentaires
    genre = models.CharField(max_length=1, choices=GENRE_CHOICES, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    nni = models.CharField(max_length=20, blank=True, verbose_name="NNI")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='TECHNICIEN')
    date_embauche = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to='photos_utilisateurs/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"
    
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

class Laboratoire(models.Model):
    """Informations du laboratoire"""
    nom = models.CharField(max_length=200)
    numero_identification = models.CharField(max_length=50, default="000014")
    adresse = models.TextField()
    telephone = models.CharField(max_length=20)
    email = models.EmailField()
    directeur = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, related_name='labo_directeur')
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)
    horaires_ouverture = models.TextField(default="Lundi-Vendredi: 08:00-18:00\nSamedi: 08:00-13:00")
    date_creation = models.DateField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Laboratoire"
        verbose_name_plural = "Informations du laboratoire"
    
    def __str__(self):
        return self.nom

class TypeAnalyse(models.Model):
    """Types d'analyses médicales"""
    
    CATEGORIES = [
        ('BIOCHIMIE', 'Biochimie'),
        ('HEMATOLOGIE', 'Hématologie'),
        ('MICROBIOLOGIE', 'Microbiologie'),
        ('IMMUNOLOGIE', 'Immunologie'),
        ('SEROLOGIE', 'Sérologie'),
        ('HORMONOLOGIE', 'Hormonologie'),
    ]
    
    UNITES = [
        ('G/L', 'g/L'),
        ('MG/L', 'mg/L'),
        ('MMOL/L', 'mmol/L'),
        ('UI/L', 'UI/L'),
        ('%', 'Pourcentage'),
        ('CELL/MM3', 'cell/mm³'),
    ]
    
    nom = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    categorie = models.CharField(max_length=50, choices=CATEGORIES)
    description = models.TextField(blank=True)
    prix = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delai_jours = models.IntegerField(default=1, help_text="Délai en jours")
    delai_heures = models.IntegerField(default=0, help_text="Délai en heures supplémentaires")
    unite_mesure = models.CharField(max_length=20, choices=UNITES, blank=True)
    equipement_requis = models.CharField(max_length=200, blank=True)
    reactif_consommable = models.CharField(max_length=200, blank=True)
    commentaire = models.TextField(blank=True)
    actif = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Type d'analyse"
        verbose_name_plural = "Types d'analyse"
    
    def __str__(self):
        return f"{self.code} - {self.nom}"
    
    @property
    def delai_total(self):
        """Retourne le délai total formaté"""
        if self.delai_heures > 0:
            return f"{self.delai_jours}j {self.delai_heures}h"
        return f"{self.delai_jours}j"

class Specialite(models.Model):
    """Spécialités médicales"""
    nom = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    analyses_associees = models.ManyToManyField(TypeAnalyse, related_name='specialites')
    responsable = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Spécialité"
        verbose_name_plural = "Spécialités"
    
    def __str__(self):
        return self.nom

class DemandeAnalyse(models.Model):
    """Demandes d'analyse complètes"""
    
    STATUT_CHOICES = [
        ('NOUVELLE', 'Nouvelle'),
        ('EN_COURS', 'En cours'),
        ('TERMINEE', 'Terminée'),
        ('ANNULEE', 'Annulée'),
    ]
    
    GENRE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    numero_demande = models.CharField(max_length=50, unique=True)
    
    # Informations demandeur
    nom_demandeur = models.CharField(max_length=200)
    telephone_demandeur = models.CharField(max_length=20)
    
    # Informations patient
    nom_patient = models.CharField(max_length=200)
    genre_patient = models.CharField(max_length=1, choices=GENRE_CHOICES)
    adresse_patient = models.TextField()
    date_naissance_patient = models.DateField()
    
    # Analyses demandées
    analyses = models.ManyToManyField(TypeAnalyse, through='LigneDemandeAnalyse')
    
    # Métadonnées
    renseignements_cliniques = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='NOUVELLE')
    date_demande = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(Utilisateur, on_delete=models.PROTECT)
    
    class Meta:
        verbose_name = "Demande d'analyse"
        verbose_name_plural = "Demandes d'analyse"
    
    def __str__(self):
        return f"Demande {self.numero_demande} - {self.nom_patient}"
    
    def save(self, *args, **kwargs):
        if not self.numero_demande:
            last_demande = DemandeAnalyse.objects.order_by('-id').first()
            last_id = last_demande.id if last_demande else 0
            self.numero_demande = f"DEM{timezone.now().strftime('%Y%m')}{(last_id + 1):04d}"
        super().save(*args, **kwargs)

class LigneDemandeAnalyse(models.Model):
    """Lignes détaillées d'une demande d'analyse"""
    demande = models.ForeignKey(DemandeAnalyse, on_delete=models.CASCADE, related_name='lignes')
    analyse = models.ForeignKey(TypeAnalyse, on_delete=models.CASCADE)
    resultat = models.TextField(blank=True)
    valeur_normale = models.CharField(max_length=100, blank=True)
    commentaire_technicien = models.TextField(blank=True)
    date_realisation = models.DateTimeField(null=True, blank=True)
    technicien = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['demande', 'analyse']

class Article(models.Model):
    """Gestion des stocks d'articles"""
    
    CATEGORIES = [
        ('REACTIF', 'Réactif'),
        ('CONSOMMABLE', 'Consommable'),
        ('EQUIPEMENT', 'Équipement'),
        ('MEDICAMENT', 'Médicament'),
    ]
    
    code = models.CharField(max_length=50, unique=True)
    nom = models.CharField(max_length=200)
    categorie = models.CharField(max_length=20, choices=CATEGORIES)
    quantite_stock = models.IntegerField(default=0)
    quantite_seuil = models.IntegerField(default=10, help_text="Seuil d'alerte")
    unite = models.CharField(max_length=20, default="Unité")
    fournisseur = models.CharField(max_length=200, blank=True)
    date_derniere_commande = models.DateField(null=True, blank=True)
    actif = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
    
    def __str__(self):
        return f"{self.code} - {self.nom}"
    
    @property
    def statut_stock(self):
        if self.quantite_stock <= 0:
            return 'RUPTURE'
        elif self.quantite_stock < self.quantite_seuil:
            return 'ALERTE'
        else:
            return 'NORMAL'

# Ajouter cette relation ManyToMany après la définition de TypeAnalyse
Utilisateur.add_to_class(
    'analyses_autorisees', 
    models.ManyToManyField(TypeAnalyse, blank=True)
)
```

__🔧 Mise à jour de settings.py pour l'utilisateur personnalisé:__

```python
# Ajouter en bas de settings.py
AUTH_USER_MODEL = 'core.Utilisateur'
```

__🚀 Application des migrations:__

```py
# Créer les fichiers de migration
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Vérifier que tout fonctionne
python manage.py runserver
```

### Étape 5: Configuration de l'admin Django

__📋 Fichier core/admin.py complet:__

``` py
"""
FICHIER: core/admin.py
BUT: Configuration de l'interface d'administration
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

class UtilisateurAdmin(UserAdmin):
    """Admin personnalisé pour Utilisateur"""
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active')
    list_filter = ('role', 'is_active', 'date_joined')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('genre', 'telephone', 'adresse', 'nni', 'role', 'date_embauche', 'photo', 'analyses_autorisees')
        }),
    )
    filter_horizontal = ('analyses_autorisees',)

class TypeAnalyseAdmin(admin.ModelAdmin):
    """Admin pour TypeAnalyse"""
    list_display = ('code', 'nom', 'categorie', 'prix', 'delai_total', 'actif')
    list_filter = ('categorie', 'actif')
    search_fields = ('code', 'nom')
    list_editable = ('actif',)

class DemandeAnalyseAdmin(admin.ModelAdmin):
    """Admin pour DemandeAnalyse"""
    list_display = ('numero_demande', 'nom_patient', 'nom_demandeur', 'statut', 'date_demande')
    list_filter = ('statut', 'date_demande')
    search_fields = ('numero_demande', 'nom_patient', 'nom_demandeur')
    readonly_fields = ('numero_demande', 'date_demande')

class SpecialiteAdmin(admin.ModelAdmin):
    """Admin pour Specialite"""
    list_display = ('nom', 'code', 'responsable', 'date_creation')
    filter_horizontal = ('analyses_associees',)
    search_fields = ('nom', 'code')

class ArticleAdmin(admin.ModelAdmin):
    """Admin pour Article"""
    list_display = ('code', 'nom', 'categorie', 'quantite_stock', 'quantite_seuil', 'statut_stock')
    list_filter = ('categorie', 'actif')
    search_fields = ('code', 'nom')

# Enregistrement des modèles
admin.site.register(Utilisateur, UtilisateurAdmin)
admin.site.register(Laboratoire)
admin.site.register(TypeAnalyse, TypeAnalyseAdmin)
admin.site.register(Specialite, SpecialiteAdmin)
admin.site.register(DemandeAnalyse, DemandeAnalyseAdmin)
admin.site.register(LigneDemandeAnalyse)
admin.site.register(Article, ArticleAdmin)
```

## 🔐 PARTIE 3: SYSTÈME D'AUTHENTIFICATION

### Étape 6: Utilisateur personnalisé

__📝 Créer core/forms.py:__

### Étape 7: Pages de connexion

__📁 Créer la structure des templates:__

```bash
# Créer les dossiers
mkdir templates
mkdir templates/core
mkdir static
mkdir static/css
mkdir static/js
mkdir media
```
