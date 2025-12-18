"""
FICHIER: core/views.py
BUT: Gestion de toutes les vues de l'application
AUTEUR: Fatimetou Mohameden  
"""

from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count,Avg
from django.utils import timezone
from .decorators import *
from .models import *
from .forms import *



# ==================== SERVICES/MÉTIERS ====================

class DashboardService:
    """Service pour les calculs du dashboard"""
    
    @staticmethod
    def get_dashboard_stats():
        """Calcule les statistiques du dashboard"""
        return {
            'patients_total': DemandeAnalyse.objects.values('nom_patient').distinct().count(),
            'demandes_nouvelles': DemandeAnalyse.objects.filter(statut='NOUVELLE').count(),
            'analyses_total': TypeAnalyse.objects.filter(actif=True).count(),
            'specialistes_total': Utilisateur.objects.filter(role='SPECIALISTE', is_active=True).count(),
        }
    
    @staticmethod
    def get_alertes_importantes():
        """Calcule les alertes importantes"""
        return {
            'stock_critique': Article.objects.filter(
                quantite_stock__lt=models.F('quantite_seuil')
            ).count(),
            'demandes_attente': DemandeAnalyse.objects.filter(statut='NOUVELLE').count(),
            'analyses_retard': LigneDemandeAnalyse.objects.filter(
                date_realisation__isnull=True,
                demande__date_demande__lt=timezone.now() - timezone.timedelta(hours=24)
            ).count(),
        }

class StockService:
    """Service pour les calculs de stock"""
    
    @staticmethod
    def get_stock_stats():
        """Calcule les statistiques de stock"""
        articles = Article.objects.all()
        total_articles = articles.count()
        
        articles_normal = articles.filter(quantite_stock__gte=models.F('quantite_seuil')).count()
        articles_alerte = articles.filter(
            quantite_stock__lt=models.F('quantite_seuil')
        ).exclude(quantite_stock=0).count()
        articles_rupture = articles.filter(quantite_stock=0).count()
        
        return {
            'total_articles': total_articles,
            'articles_normal': articles_normal,
            'articles_alerte': articles_alerte,
            'articles_rupture': articles_rupture,
            'articles_a_commander': articles_alerte + articles_rupture,
        }

class NotificationService:
    @staticmethod
    def envoyer_notification(utilisateur, type_notif, message, lien=""):
        # Création en base
        notification = Notification.objects.create(
            utilisateur=utilisateur,
            type_notification=type_notif,
            message=message,
            lien=lien
        )
        
        # Notification par email si configurée
        if utilisateur.email_preferences.get('email_notifications', False):
            NotificationService.envoyer_email(utilisateur.email, message)
        
        # Notification push (future implémentation)
        return notification


# ==================== AUTHENTIFICATION ====================

def login_view(request):
    """
    Vue de connexion des utilisateurs
    Redirige vers le dashboard si déjà authentifié
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Bienvenue {user.get_full_name()}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    
    return render(request, 'auth/login.html')

def logout_view(request):
    """Vue de déconnexion des utilisateurs"""
    logout(request)
    messages.info(request, "Vous avez été déconnecté avec succès.")
    return redirect('login')

# ==================== DASHBOARD ====================
@login_required
def dashboard(request):
    """Vue du tableau de bord principal avec statistiques et alertes"""
    # === Récupération des données via les services ===
    stats = DashboardService.get_dashboard_stats()
    alertes_importantes = DashboardService.get_alertes_importantes()
    
    # === Données supplémentaires ===
    # Dernières demandes
    dernieres_demandes = DemandeAnalyse.objects.all().order_by('-date_demande')[:5]
    # Analyses par catégorie
    analyses_par_categorie = TypeAnalyse.objects.values('categorie').annotate(total=Count('id'))
    # Calcul du total des alertes actives
    alerts_total = sum(1 for alert in alertes_importantes.values() if alert and alert > 0)
    
    context = {
        'stats': stats,
        'dernieres_demandes': dernieres_demandes,
        'analyses_par_categorie': analyses_par_categorie,
        'alertes_importantes': alertes_importantes,
        'alerts_total': alerts_total,
    }
    
    return render(request, 'core/dashboard.html', context)

# ==================== GESTION DES UTILISATEURS ====================

@login_required
@admin_required
def gestion_utilisateurs(request):
    """Gestion des utilisateurs avec statistiques"""

    utilisateurs = Utilisateur.objects.all().order_by('-date_joined')
    
    # Statistiques utilisateurs
    stats = {
        'total_utilisateurs': utilisateurs.count(),
        'admins_count': utilisateurs.filter(role='ADMIN').count(),
        'techniciens_count': utilisateurs.filter(role='TECHNICIEN').count(),
        'specialistes_count': utilisateurs.filter(role='SPECIALISTE').count(),
    }
    
    return render(request, 'core/gestion_utilisateurs.html', {
        'utilisateurs': utilisateurs,
        **stats
    })

@login_required
@admin_required
def ajouter_utilisateur(request):
    """Ajouter un nouvel utilisateur au système"""
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Utilisateur {user.get_full_name()} créé avec succès!")
            return redirect('gestion_utilisateurs')
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'core/ajouter_utilisateur.html', {'form': form})

@login_required
@admin_required
def modifier_utilisateur(request, utilisateur_id):
    """"Modifier les informations d'un utilisateur existant"""
    
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=utilisateur)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Utilisateur {user.get_full_name()} modifié avec succès!")
            return redirect('detail_utilisateur', utilisateur_id=user.id)
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = CustomUserChangeForm(instance=utilisateur)
    
    return render(request, 'core/modifier_utilisateur.html', {
        'form': form, 
        'utilisateur': utilisateur
    })

@login_required
def detail_utilisateur(request, utilisateur_id):
    """Détails d'un utilisateur"""
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    
    # Statistiques de l'utilisateur
    demandes_count = DemandeAnalyse.objects.filter(created_by=utilisateur).count()
    analyses_autorisees_count = utilisateur.analyses_autorisees.count()
    
    return render(request, 'core/detail_utilisateur.html', {
        'utilisateur': utilisateur,
        'demandes_count': demandes_count,
        'analyses_autorisees_count': analyses_autorisees_count,
    })

@login_required
@admin_required
def toggle_utilisateur_activation(request, utilisateur_id):
    """Activer ou désctiver un utilisateur"""
    
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    
    # Empêcher l'auto-désactivation
    if utilisateur.id == request.user.id:
        messages.error(request, "Vous ne pouvez pas modifier votre propre statut.")
        return redirect('gestion_utilisateurs')
    # Basculer l'état d'activation
    utilisateur.is_active = not utilisateur.is_active
    utilisateur.save()
    action = "activé" if utilisateur.is_active else "désactivé"
    messages.success(request, f"Utilisateur {utilisateur.get_full_name()} {action} avec succès!")
    return redirect('gestion_utilisateurs')

@login_required
@admin_required
def supprimer_utilisateur(request, utilisateur_id):
    """Supprimer définitivement un utilisateur"""
    
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    
    # Empêcher l'auto-suppression
    if utilisateur.id == request.user.id:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
        return redirect('gestion_utilisateurs')
    
    nom = utilisateur.get_full_name()
    utilisateur.delete()
    
    messages.success(request, f"Utilisateur {nom} supprimé avec succès!")
    return redirect('gestion_utilisateurs')

# ==================== INFORMATION DU LABORATOIRE ====================

@login_required
def information_labo(request):
    """Afficher les informations du laboratoire"""
    
    laboratoire = Laboratoire.objects.first()
    
    # Création d'un laboratoire par défaut si inexistant
    if not laboratoire:
        laboratoire = Laboratoire.objects.create(
            nom="SmartLab",
            numero_identification="000014",
            adresse="Avenue Bouddah ould bousseiri, NKC, RIM",
            telephone="22 33 44 55",
            email="smartlab@gmail.com"
        )
        
    # === CALCUL DES POURCENTAGES ===
    def calcul_pourcent(courant, dernier):
        if dernier == 0:
            return 100 if courant > 0 else 0
        return round(((courant - dernier) / dernier) * 100,1)-1
    
    # Date actuelle pour les calculs
    now = timezone.now()
    aujourd_hui = now.date()
    hier = aujourd_hui - timedelta(days=1)
    mois_courant = now.month
    annee_courante = now.year
    mois_dernier = mois_courant - 1 if mois_courant > 1 else 12
    annee_mois_dernier = annee_courante if mois_courant > 1 else annee_courante - 1
    # === STATISTIQUES DU MOIS COURANT ===
    def stats_mois():
        # Demandes ce mois
        demandes_mois_courant = DemandeAnalyse.objects.filter(
            date_demande__month=mois_courant,
            date_demande__year=annee_courante
        ).count()
        # Analyses réalisées ce mois
        analyses_mois_courant = LigneDemandeAnalyse.objects.filter(
            date_realisation__month=mois_courant,
            date_realisation__year=annee_courante
        ).count()
        analyses_en_cours_mois_courant = LigneDemandeAnalyse.objects.filter(
            date_realisation__month=mois_courant,
            date_realisation__year=annee_courante,
            resultat__isnull=True
        ).count()
        # Patients uniques ce mois
        patients_mois_courant = DemandeAnalyse.objects.filter(
            date_demande__month=mois_courant,
            date_demande__year=annee_courante
        ).values('nom_patient', 'telephone_demandeur').distinct().count()
        
        # === STATISTIQUES DU MOIS DERNIER (POUR COMPARAISON) ===
        
        demandes_mois_dernier = DemandeAnalyse.objects.filter(
            date_demande__month=mois_dernier,
            date_demande__year=annee_mois_dernier
        ).count()
        
        analyses_mois_dernier = LigneDemandeAnalyse.objects.filter(
            date_realisation__month=mois_dernier,
            date_realisation__year=annee_mois_dernier
        ).count()
        
        analyses_en_cours_mois_dernier=LigneDemandeAnalyse.objects.filter(
            date_realisation__month=mois_dernier,
            date_realisation__year=annee_mois_dernier,
            resultat__isnull=True
        ).count()
        
        patients_mois_dernier = DemandeAnalyse.objects.filter(
            date_demande__month=mois_dernier,
            date_demande__year=annee_mois_dernier
        ).values('nom_patient', 'telephone_demandeur').distinct().count()
        # Calcul des pourcentages
        pourcentage_demandes_nouvelles = calcul_pourcent(demandes_mois_courant, demandes_mois_dernier)
        pourcentage_analyses_realisees = calcul_pourcent(analyses_mois_courant, analyses_mois_dernier)
        pourcentage_patients_total = calcul_pourcent(patients_mois_courant, patients_mois_dernier)
        pourcentage_analyses_en_cours = calcul_pourcent(analyses_en_cours_mois_courant,analyses_en_cours_mois_dernier)
        stats = {
        'demandes_nouvelles': demandes_mois_courant,
        'analyses_realisees': analyses_mois_courant,
        'patients_total': patients_mois_courant,
        'analyses_en_cours': analyses_en_cours_mois_courant,
        'pourcentage_demandes_nouvelles': pourcentage_demandes_nouvelles,
        'pourcentage_analyses_realisees': pourcentage_analyses_realisees, 
        'pourcentage_patients_total': pourcentage_patients_total,
        'pourcentage_analyses_en_cours': pourcentage_analyses_en_cours,
        }
        return stats
    
    def stats_jours():
        # === CHIFFRES AUJOURD'HUI ===
        demandes_aujourdhui = DemandeAnalyse.objects.filter(
            date_demande__date=aujourd_hui,
            statut='NOUVELLE'
        ).count()
        
        analyses_aujourdhui = LigneDemandeAnalyse.objects.filter(
            date_realisation__date=aujourd_hui
        ).count()
        
        patients_aujourdhui = DemandeAnalyse.objects.filter(
            date_demande__date=aujourd_hui
        ).values('nom_patient').distinct().count()
        
        analyses_en_cours_aujourdhui = LigneDemandeAnalyse.objects.filter(
            resultat__isnull=True
        ).count()
        
        # === CHIFFRES HIER ===
        demandes_hier = DemandeAnalyse.objects.filter(
            date_demande__date=hier,
            statut='NOUVELLE'
        ).count()
        
        analyses_hier = LigneDemandeAnalyse.objects.filter(
            date_realisation__date=hier
        ).count()
        
        patients_hier = DemandeAnalyse.objects.filter(
            date_demande__date=hier
        ).values('nom_patient').distinct().count()
        
        analyses_en_cours_hier = LigneDemandeAnalyse.objects.filter(
            resultat__isnull=True,
            demande__date_demande__date=hier
        ).count()
        
        pourcentage_demandes_nouvelles = calcul_pourcent(demandes_aujourdhui, demandes_hier)
        pourcentage_analyses_realisees = calcul_pourcent(analyses_aujourdhui, analyses_hier)
        pourcentage_patients_total = calcul_pourcent(patients_aujourdhui, patients_hier)
        pourcentage_analyses_en_cours = calcul_pourcent(analyses_en_cours_aujourdhui, analyses_en_cours_hier)
        stats = {
            'demandes_nouvelles': demandes_aujourdhui,
            'analyses_realisees': analyses_aujourdhui,
            'patients_total': patients_aujourdhui,
            'analyses_en_cours': analyses_en_cours_aujourdhui,
            'pourcentage_demandes_nouvelles': pourcentage_demandes_nouvelles,
            'pourcentage_analyses_realisees': pourcentage_analyses_realisees, 
            'pourcentage_patients_total': pourcentage_patients_total,
            'pourcentage_analyses_en_cours': pourcentage_analyses_en_cours,
        }
        return stats
    
    
    return render(request, 'core/information_labo.html', {
        'laboratoire': laboratoire,
        **stats_jours()
    })

@login_required
@admin_required
def modifier_information_labo(request):
    """Modifier les informations du laboratoire"""
    
    laboratoire = Laboratoire.objects.first()
    
    if request.method == 'POST':
        form = LaboratoireForm(request.POST, request.FILES, instance=laboratoire)
        if form.is_valid():
            form.save()
            messages.success(request, "Informations du laboratoire mises à jour!")
            return redirect('information_labo')
    else:
        form = LaboratoireForm(instance=laboratoire)
    
    return render(request, 'core/modifier_information_labo.html', {'form': form})

# ==================== GESTION DES SPÉCIALITÉS ====================

@login_required
def gestion_specialites(request):
    """Gestion des spécialités médicales"""
    specialites = Specialite.objects.all().order_by('-date_creation')
    return render(request, 'core/gestion_specialites.html', {'specialites': specialites})

@login_required
@role_required(['ADMIN', 'SPECIALISTE'])
def ajouter_specialite(request):
    """Ajouter une nouvelle spécialité médicale"""
    if request.method == 'POST':
        form = SpecialiteForm(request.POST)
        if form.is_valid():
            specialite = form.save()
            messages.success(request, f"Spécialité {specialite.nom} créée avec succès!")
            return redirect('gestion_specialites')
    else:
        form = SpecialiteForm()
    
    return render(request, 'core/ajouter_specialite.html', {'form': form})

@login_required
@role_required(['ADMIN', 'SPECIALISTE'])
def modifier_specialite(request, specialite_id):
    """Modifier une spécialité existante"""
    
    specialite = get_object_or_404(Specialite, id=specialite_id)
    
    if request.method == 'POST':
        form = SpecialiteForm(request.POST, instance=specialite)
        if form.is_valid():
            form.save()
            messages.success(request, f"Spécialité {specialite.nom} modifiée avec succès!")
            return redirect('gestion_specialites')
    else:
        form = SpecialiteForm(instance=specialite)
    
    return render(request, 'core/modifier_specialite.html', {'form': form, 'specialite': specialite})

@login_required
def detail_specialite(request, specialite_id):
    """Détails d'une spécialité"""
    specialite = get_object_or_404(Specialite, id=specialite_id)
    return render(request, 'core/detail_specialite.html', {'specialite': specialite})

@login_required
@admin_required
def supprimer_specialite(request, specialite_id):
    """Supprimer une spécialité"""
    
    specialite = get_object_or_404(Specialite, id=specialite_id)
    nom = specialite.nom
    specialite.delete()
    
    messages.success(request, f"Spécialité {nom} supprimée avec succès!")
    return redirect('gestion_specialites')

# ==================== GESTION DES ANALYSES ====================

@login_required
def gestion_analyses(request):
    """Gestion des types d'analyse avec statistiques"""
    analyses = TypeAnalyse.objects.all().order_by('categorie', 'code')
    
    # Statistiques des analyses
    total_analyses = analyses.count()
    analyses_actives = analyses.filter(actif=True).count()
    categories_count = analyses.values('categorie').distinct().count()
    
    # Prix moyen
    prix_moyen = analyses.aggregate(avg_prix=Avg('prix'))['avg_prix'] or 0
    
    # Statistiques par catégorie
    categories_stats = analyses.values('categorie').annotate(
        total=Count('id')
    ).order_by('-total')
    
    # Ajouter les pourcentages
    for categorie in categories_stats:
        categorie['pourcentage'] = round((categorie['total'] / total_analyses) * 100) if total_analyses > 0 else 0
    
    context = {
        'analyses': analyses,
        'total_analyses': total_analyses,
        'analyses_actives': analyses_actives,
        'categories_count': categories_count,
        'prix_moyen': round(prix_moyen, 2),
        'categories_stats': categories_stats,
    }
    
    return render(request, 'core/gestion_analyses.html', context)

@login_required
@role_required(['ADMIN', 'RESPONSABLE_STOCK'])
def ajouter_analyse(request):
    """Ajouter un nouveau type d'analyse"""
    
    if request.method == 'POST':
        form = TypeAnalyseForm(request.POST)
        if form.is_valid():
            analyse = form.save()
            messages.success(request, f"Analyse {analyse.nom} créée avec succès!")
            return redirect('gestion_analyses')
    else:
        form = TypeAnalyseForm()
    
    return render(request, 'core/ajouter_analyse.html', {'form': form})

@login_required
@role_required(['ADMIN', 'RESPONSABLE_STOCK'])
def modifier_analyse(request, analyse_id):
    """Modifier un type d'analyse existant"""
    
    analyse = get_object_or_404(TypeAnalyse, id=analyse_id)
    
    if request.method == 'POST':
        form = TypeAnalyseForm(request.POST, instance=analyse)
        if form.is_valid():
            form.save()
            messages.success(request, f"Analyse {analyse.nom} modifiée avec succès!")
            return redirect('detail_analyse', analyse_id=analyse.id)
    else:
        form = TypeAnalyseForm(instance=analyse)
    
    return render(request, 'core/modifier_analyse.html', {
        'form': form, 
        'analyse': analyse
    })

@login_required
def detail_analyse(request, analyse_id):
    """Afficher les détails d' une analyse"""
    
    analyse = get_object_or_404(TypeAnalyse, id=analyse_id)
    specialites = analyse.specialites.all()
    
    # Compter le nombre de demandes pour cette analyse
    demandes_count = analyse.demandeanalyse_set.count()
    
    return render(request, 'core/detail_analyse.html', {
        'analyse': analyse,
        'specialites': specialites,
        'demandes_count': demandes_count,
    })

@login_required
@role_required(['ADMIN', 'RESPONSABLE_STOCK'])
def toggle_analyse_activation(request, analyse_id):
    """Activer ou désactiver une analyse"""
    
    analyse = get_object_or_404(TypeAnalyse, id=analyse_id)
    analyse.actif = not analyse.actif
    analyse.save()
    
    action = "activée" if analyse.actif else "désactivée"
    messages.success(request, f"Analyse {analyse.nom} {action} avec succès!")
    
    return redirect('gestion_analyses')

@login_required
@admin_required
def supprimer_analyse(request, analyse_id):
    """Supprimer définitivement une analyse"""
    
    analyse = get_object_or_404(TypeAnalyse, id=analyse_id)
    nom = analyse.nom
    
    # Vérifier si l'analyse est utilisée dans des demandes
    if analyse.lignedemandeanalyse_set.exists():
        messages.error(request, f"Impossible de supprimer {nom} : elle est utilisée dans des demandes d'analyse.")
        return redirect('gestion_analyses')
    
    analyse.delete()
    messages.success(request, f"Analyse {nom} supprimée avec succès!")
    return redirect('gestion_analyses')

# ==================== DEMANDES D'ANALYSE ====================

@login_required
def gestion_demandes_analyse(request):
    """Gestion des demandes d'analyse"""
    demandes = DemandeAnalyse.objects.all().order_by('-date_demande')
    return render(request, 'core/gestion_demandes_analyse.html', {'demandes': demandes})

@login_required
@role_required(['ADMIN', 'CAISSIER', 'TECHNICIEN'])
def nouvelle_demande_analyse(request):
    """Créer une nouvelle demande d'analyse"""
    
    if request.method == 'POST':
        form = DemandeAnalyseForm(request.POST)
        if form.is_valid():
            demande = form.save(commit=False)
            demande.created_by = request.user
            demande.save()
            form.save_m2m()  # Sauvegarder les relations ManyToMany
            
            messages.success(request, f"Demande {demande.numero_demande} créée avec succès!")
            return redirect('gestion_demandes_analyse')
    else:
        form = DemandeAnalyseForm()
    
    return render(request, 'core/nouvelle_demande_analyse.html', {'form': form})

@login_required
def detail_demande_analyse(request, demande_id):
    """Afficher les détails d'une demande d'analyse"""
    
    demande = get_object_or_404(DemandeAnalyse, id=demande_id)
    
    return render(request, 'core/detail_demande_analyse.html', {
        'demande': demande,
    })

@login_required
@role_required(['ADMIN', 'CAISSIER', 'TECHNICIEN'])
def modifier_demande_analyse(request, demande_id):
    """Modifier une demande d'analyse existante"""
    
    demande = get_object_or_404(DemandeAnalyse, id=demande_id)
    
    if request.method == 'POST':
        form = DemandeAnalyseForm(request.POST, instance=demande)
        if form.is_valid():
            form.save()
            messages.success(request, f"Demande {demande.numero_demande} modifiée avec succès!")
            return redirect('gestion_demandes_analyse')
    else:
        form = DemandeAnalyseForm(instance=demande)
    
    return render(request, 'core/modifier_demande_analyse.html', {'form': form, 'demande': demande})

@login_required
@role_required(['ADMIN', 'TECHNICIEN'])
def changer_statut_demande(request, demande_id):
    """Changer le statut d'une demande d'analyse"""
    
    demande = get_object_or_404(DemandeAnalyse, id=demande_id)
    nouveau_statut = request.GET.get('statut')
    
    if nouveau_statut in dict(DemandeAnalyse.STATUT_CHOICES):
        demande.statut = nouveau_statut
        demande.save()
        messages.success(request, f"Statut de la demande {demande.numero_demande} changé en {demande.get_statut_display()}!")
    
    return redirect('detail_demande_analyse', demande_id=demande_id)

@login_required
@admin_required
def supprimer_demande_analyse(request, demande_id):
    """Supprimer une demande d'analyse"""
    if not request.user.is_superuser and request.user.role != 'ADMIN':
        messages.error(request, "Action non autorisée.")
        return redirect('gestion_demandes_analyse')
    
    demande = get_object_or_404(DemandeAnalyse, id=demande_id)
    numero = demande.numero_demande
    demande.delete()
    
    messages.success(request, f"Demande {numero} supprimée avec succès!")
    return redirect('gestion_demandes_analyse')

@login_required
@role_required(['TECHNICIEN'])
def saisir_resultat(request, ligne_id):
    """Saisir le résultat d'une analyse"""
    
    ligne = get_object_or_404(LigneDemandeAnalyse, id=ligne_id)
    
    if request.method == 'POST':
        form = SaisirResultatForm(request.POST, instance=ligne)
        if form.is_valid():
            ligne_form = form.save(commit=False)
            ligne_form.technicien = request.user
            ligne_form.date_realisation = timezone.now()
            ligne_form.save()
            
            messages.success(request, f"Résultat pour {ligne.analyse.nom} enregistré!")
            return redirect('detail_demande_analyse', demande_id=ligne.demande.id)
    else:
        form = SaisirResultatForm(instance=ligne)
    
    return render(request, 'core/saisir_resultat.html', {'form': form, 'ligne': ligne})

@login_required
def voir_resultat(request, ligne_id):
    """Voir le résultat d'une analyse"""
    ligne = get_object_or_404(LigneDemandeAnalyse, id=ligne_id)
    return render(request, 'core/voir_resultat.html', {'ligne': ligne})

# ==================== GESTION DES STOCKS ====================

@login_required
def suivie_stock(request):
    """Suivi des stocks - Page unifiée Stock & Articles"""
    articles = Article.objects.all().order_by('categorie', 'nom')
    stats = StockService.get_stock_stats()
    
    # Calcul de la valeur totale estimée (exemple)
    valeur_totale = sum(article.quantite_stock * 100 for article in articles)  # Prix fictif
    
    # Préparer les données des articles avec leurs statistiques
    articles_avec_stats = []
    for article in articles:
        # Calculer le pourcentage de stock
        if article.quantite_seuil > 0:
            pourcentage_stock = min(100, (article.quantite_stock / article.quantite_seuil) * 100)
        else:
            pourcentage_stock = 0
        
        # Déterminer le statut et la classe CSS
        if article.quantite_stock == 0:
            statut = "RUPTURE"
            badge_class = "danger"
        elif article.quantite_stock < article.quantite_seuil:
            statut = "ALERTE"
            badge_class = "warning"
        else:
            statut = "NORMAL"
            badge_class = "success"
        
        articles_avec_stats.append({
            'article': article,
            'pourcentage_stock': pourcentage_stock,
            'statut': statut,
            'badge_class': badge_class
        })
    
    context = {
        'articles_avec_stats': articles_avec_stats,
        **stats
    }
    
    return render(request, 'core/suivie_stock.html', context)

@login_required
@role_required(['ADMIN', 'RESPONSABLE_STOCK'])
def ajouter_article(request):
    """Ajouter un nouvel article au stock"""
    
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Article ajouté avec succès!")
            return redirect('suivie_stock')
    else:
        form = ArticleForm()
    
    return render(request, 'core/ajouter_article.html', {'form': form})

@login_required
@role_required(['ADMIN', 'RESPONSABLE_STOCK'])
def modifier_article(request, article_id):
    """Modifier un article existant"""
    article = get_object_or_404(Article, id=article_id)
    
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, f"Article {article.nom} modifié avec succès!")
            return redirect('suivie_stock')
    else:
        form = ArticleForm(instance=article)
    
    return render(request, 'core/modifier_article.html', {'form': form, 'article': article})

@login_required
@role_required(['ADMIN', 'RESPONSABLE_STOCK'])
def ajuster_stock(request, article_id):
    """Ajuster le stock d'un article (entrée ou sortie)"""
    
    article = get_object_or_404(Article, id=article_id)
    
    if request.method == 'POST':
        form = AjusterStockForm(request.POST)
        if form.is_valid():
            quantite = form.cleaned_data['quantite']
            type_ajustement = form.cleaned_data['type_ajustement']
            motif = form.cleaned_data['motif']
            
            if type_ajustement == 'entree':
                article.quantite_stock += quantite
            elif type_ajustement == 'sortie':
                article.quantite_stock = max(0, article.quantite_stock - quantite)
            
            article.save()
            messages.success(request, f"Stock de {article.nom} ajusté avec succès!")
            return redirect('suivie_stock')
    else:
        form = AjusterStockForm()
    
    return render(request, 'core/ajuster_stock.html', {'form': form, 'article': article})

@login_required
@role_required(['ADMIN', 'RESPONSABLE_STOCK'])
def supprimer_article(request, article_id):
    """Supprimer un article du stock"""
    
    article = get_object_or_404(Article, id=article_id)
    nom = article.nom
    article.delete()
    
    messages.success(request, f"Article {nom} supprimé avec succès!")
    return redirect('suivie_stock')
