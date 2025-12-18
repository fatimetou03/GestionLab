"""
FICHIER: core/urls.py
BUT: Configuration des URLs de l'application core
AUTEUR: Fatimetou Mohameden
STRUCTURE URLS:
- /login/                    → Authentification
- /dashboard/                → Tableau de bord
- /utilisateurs/*            → Gestion utilisateurs
- /laboratoire/*             → Infos laboratoire  
- /specialites/*             → Gestion spécialités
- /analyses/*                → Catalogue analyses
- /demandes/*                → Demandes d'analyse
- /stock/*                   → Gestion des stocks
"""

from django.urls import path
from . import views

urlpatterns = [
    # URLs pour l'authentification
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # URLs pour le dashboard (racine)
    path('', views.dashboard, name='dashboard'),
    
    # URLs pour la gestion des utilisateurs
    path('utilisateurs/', views.gestion_utilisateurs, name='gestion_utilisateurs'),
    path('utilisateurs/nouveau/', views.ajouter_utilisateur, name='ajouter_utilisateur'),
    path('utilisateurs/<int:utilisateur_id>/modifier/', views.modifier_utilisateur, name='modifier_utilisateur'),
    path('utilisateurs/<int:utilisateur_id>/', views.detail_utilisateur, name='detail_utilisateur'),
    path('utilisateurs/<int:utilisateur_id>/activation/', views.toggle_utilisateur_activation, name='toggle_utilisateur_activation'),
    path('utilisateurs/<int:utilisateur_id>/supprimer/', views.supprimer_utilisateur, name='supprimer_utilisateur'),

    # URLs pour les informations du laboratoire
    path('information-labo/', views.information_labo, name='information_labo'),
    path('laboratoire/modifier/', views.modifier_information_labo, name='modifier_information_labo'),
    
    # URLs pour la gestion des spécialités
    path('specialites/', views.gestion_specialites, name='gestion_specialites'),
    path('specialites/nouvelle/', views.ajouter_specialite, name='ajouter_specialite'),
    path('specialites/<int:specialite_id>/', views.detail_specialite, name='detail_specialite'),
    path('specialites/<int:specialite_id>/modifier/', views.modifier_specialite, name='modifier_specialite'),
    path('specialites/<int:specialite_id>/supprimer/', views.supprimer_specialite, name='supprimer_specialite'),

    # URLs pour la gestion des analyses
    path('analyses/', views.gestion_analyses, name='gestion_analyses'),
    path('analyses/nouvelle/', views.ajouter_analyse, name='ajouter_analyse'),
    path('analyses/<int:analyse_id>/modifier/', views.modifier_analyse, name='modifier_analyse'),
    path('analyses/<int:analyse_id>/', views.detail_analyse, name='detail_analyse'),
    path('analyses/<int:analyse_id>/activation/', views.toggle_analyse_activation, name='toggle_analyse_activation'),
    path('analyses/<int:analyse_id>/supprimer/', views.supprimer_analyse, name='supprimer_analyse'),

    # URLs pour la gestion des demandes d'analyse
    path('demande/', views.gestion_demandes_analyse, name='gestion_demandes_analyse'),
    path('demande/nouvelle/', views.nouvelle_demande_analyse, name='nouvelle_demande_analyse'),
    path('demande/<int:demande_id>/', views.detail_demande_analyse, name='detail_demande_analyse'),
    path('demande/<int:demande_id>/modifier/', views.modifier_demande_analyse, name='modifier_demande_analyse'),
    path('demande/<int:demande_id>/statut/', views.changer_statut_demande, name='changer_statut_demande'),
    path('demande/<int:demande_id>/supprimer/', views.supprimer_demande_analyse, name='supprimer_demande_analyse'),
    path('demande/resultats/<int:ligne_id>/saisir/', views.saisir_resultat, name='saisir_resultat'),
    path('demande/resultats/<int:ligne_id>/consulter/', views.voir_resultat, name='voir_resultat'),
    
    # URLs pour la gestion des stocks
    path('stock/', views.suivie_stock, name='suivie_stock'),
    path('stock/articles/nouveau/', views.ajouter_article, name='ajouter_article'),
    path('stock/articles/<int:article_id>/modifier/', views.modifier_article, name='modifier_article'),
    path('stock/articles/<int:article_id>/ajuster/', views.ajuster_stock, name='ajuster_stock'),
    path('stock/articles/<int:article_id>/supprimer/', views.supprimer_article, name='supprimer_article'),

]
