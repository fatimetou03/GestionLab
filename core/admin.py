"""
FICHIER: core/admin.py
BUT: Configuration de l'interface d'administration
DESCRIPTION:
Ce module configure l'interface d'administration Django pour tous les modèles
de l'application core. Chaque modèle est personnalisé pour offrir une expérience
optimale aux administrateurs.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.urls import reverse
from .models import *
# ==================== ACTIONS PERSONNALISÉES ====================

# ==================== ADMIN PERSONNALISÉS ====================
class LaboratoireAdmin(admin.ModelAdmin):
    """
    Administration pour le modèle Laboratoire
    Gère les informations de l'établissement
    """
    
    list_display = (
        'nom', 'numero_identification', 'telephone', 'email', 
        'directeur', 'date_creation'
    )
    list_filter = ('date_creation',)
    search_fields = ('nom', 'numero_identification', 'email', 'telephone')
    readonly_fields = ('date_creation',)
    
    fieldsets = (
        ('Identité', {
            'fields': ('nom', 'numero_identification', 'logo')
        }),
        ('Coordonnées', {
            'fields': ('adresse', 'telephone', 'email')
        }),
        ('Organisation', {
            'fields': ('directeur', 'horaires_ouverture')
        }),
        ('Métadonnées', {
            'fields': ('date_creation',),
            'classes': ('collapse',)
        }),
    )
    
class UtilisateurAdmin(UserAdmin):
    """
    Interface d'administration personnalisée pour le modèle Utilisateur
    Étend UserAdmin standard avec des champs personnalisés
    """
    
    # Configuration de l'affichage de la liste
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active')
    list_filter = (
        'role', 'is_active', 'genre', 'date_joined', 'date_embauche'
    )
    search_fields = (
        'username', 'email', 'first_name', 'last_name', 'nni', 'telephone'
    )
    list_editable = ('is_active', 'role')
    ordering = ('-date_joined',)
    # Configuration des détails
    fieldsets = UserAdmin.fieldsets + (
        ('Informations personnelles', {
            'fields': (
                'genre', 'telephone', 'adresse', 'nni', 'photo'
            )
        }),
        ('Informations professionnelles', {
            'fields': (
                'role', 'date_embauche', 'analyses_autorisees'
            )
        }),
    )
    filter_horizontal = ('analyses_autorisees',)


class TypeAnalyseAdmin(admin.ModelAdmin):
    """
    Administration pour le modèle TypeAnalyse
    Gère le catalogue des analyses disponibles
    """
    list_display = ('code', 'nom', 'categorie', 'prix', 'delai_total', 'actif')
    list_filter = ('categorie', 'actif')
    search_fields = ('code', 'nom')
    list_editable = ('actif',)
    ordering = ('categorie', 'code')

class DemandeAnalyseAdmin(admin.ModelAdmin):
    """
    Administration pour le modèle DemandeAnalyse
    Gère le cycle de vie complet des demandes d'analyse
    """
    list_display = ('numero_demande', 'nom_patient', 'nom_demandeur', 'statut', 'date_demande')
    list_filter = ('statut', 'date_demande')
    search_fields = ('numero_demande', 'nom_patient', 'nom_demandeur')
    readonly_fields = ('numero_demande',)
    # list_editable = ('date_demande',)
    
    # , 'date_demande')

class LigneDemandeAnalyseAdmin(admin.ModelAdmin):
    """
    Administration pour le modèle LigneDemandeAnalyse
    Gère les résultats d'analyse individuels
    """
    
    list_display = (
        'demande_link', 'analyse', 'technicien', 'date_realisation', 
        'has_resultat'
    )
    list_filter = ('date_realisation', 'analyse__categorie')
    search_fields = (
        'demande__numero_demande', 'demande__nom_patient', 
        'analyse__nom', 'resultat'
    )
    readonly_fields = ('demande', 'analyse', 'date_realisation', 'technicien')
    ordering = ('-date_realisation',)
    
    fieldsets = (
        ('Contexte', {
            'fields': ('demande', 'analyse')
        }),
        ('Résultats', {
            'fields': ('resultat', 'valeur_normale', 'commentaire_technicien')
        }),
        ('Traçabilité', {
            'fields': ('technicien', 'date_realisation'),
            'classes': ('collapse',)
        }),
    )
    
class SpecialiteAdmin(admin.ModelAdmin):
    """
    Administration pour le modèle Specialite
    Gère les spécialités médicales et leurs analyses associées
    """
    list_display = ('nom', 'code', 'responsable', 'date_creation')
    filter_horizontal = ('analyses_associees',)
    search_fields = ('nom', 'code')

class ArticleAdmin(admin.ModelAdmin):
    """
    Administration pour le modèle Article
    Gère l'inventaire des articles en stock
    """
    
    list_display = ('code', 'nom', 'categorie', 'quantite_stock', 'quantite_seuil', 'statut_stock')
    list_filter = ('categorie', 'actif')
    search_fields = ('code', 'nom')

# Enregistrement des modèles
admin.site.register(Utilisateur, UtilisateurAdmin)
admin.site.register(Laboratoire, LaboratoireAdmin)
admin.site.register(TypeAnalyse, TypeAnalyseAdmin)
admin.site.register(Specialite, SpecialiteAdmin)
admin.site.register(DemandeAnalyse, DemandeAnalyseAdmin)
admin.site.register(LigneDemandeAnalyse)
admin.site.register(Article, ArticleAdmin)