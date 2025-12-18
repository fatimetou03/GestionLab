"""
FICHIER: core/forms.py
BUT: Définition de tous les formulaires personnalisés de l'application
AUTEUR: Fatimetou Mohameden
DATE: 15/10/2025

DESCRIPTION:
    Ce module contient tous les formulaires Django utilisés dans l'application.
    Chaque formulaire est basé sur ModelForm quand possible et inclut :
    - Personnalisation des widgets pour l'UI
    - Validation des données métier
    - Configuration des champs affichés
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import *

# ==================== MIXINS ET CLASSES DE BASE ====================
class BootstrapFormMixin:
    """
    Mixin pour appliquer automatiquement les classes Bootstrap
    à tous les champs du formulaire
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()
    
    def _apply_bootstrap_classes(self):
        """Applique les classes CSS Bootstrap aux champs du formulaire"""
        for field_name, field in self.fields.items():
            # Classes de base pour tous les champs
            if isinstance(field.widget, (forms.TextInput, forms.EmailInput, forms.NumberInput, forms.DateInput)):
                field.widget.attrs.update({'class': 'form-control'})
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.update({'class': 'form-select'})
            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs.update({'class': 'form-control', 'rows': 3})
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})
            elif isinstance(field.widget, forms.CheckboxSelectMultiple):
                field.widget.attrs.update({'class': 'form-check-input'})

# ==================== FORMULAIRES UTILISATEURS ====================

class CustomUserCreationForm(BootstrapFormMixin,UserCreationForm):
    """
    Formulaire de création d'utilisateur personnalisé
    Étend UserCreationForm avec des champs supplémentaires
    """
    class Meta:
        model = Utilisateur
        fields = [
            'username', 'email', 'first_name', 'last_name', 'genre', 
            'telephone', 'adresse', 'nni', 'role', 'photo', 'analyses_autorisees'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Nom'}),
            'username': forms.TextInput(attrs={'placeholder': "Nom d'utilisateur"}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email'}),
            'genre': forms.Select(),
            'telephone': forms.TextInput(attrs={'placeholder': 'Téléphone'}),
            'adresse': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Adresse'}),
            'nni': forms.TextInput(attrs={'placeholder': 'NNI'}),
            'role': forms.Select(),
        }

class CustomUserChangeForm(BootstrapFormMixin,UserChangeForm):
    """
    Formulaire de modification d'utilisateur personnalisé
    Permet la modification des informations utilisateur avec validation
    """
    class Meta:
        model = Utilisateur
        fields = ('username', 'email', 'first_name', 'last_name', 'genre', 'nni', 
                'adresse', 'role', 'telephone', 'photo', 'analyses_autorisees', 'is_active')
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if self.instance.username == username:
            return username
        if Utilisateur.objects.filter(username=username).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Un utilisateur avec ce nom d'utilisateur existe déjà.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if self.instance.email == email:
            return email
        if Utilisateur.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Un utilisateur avec cet email existe déjà.")
        return email

# ==================== FORMULAIRES LABORATOIRE ====================

class LaboratoireForm(BootstrapFormMixin,forms.ModelForm):
    """
    Formulaire pour la gestion des informations du laboratoire
    Inclut la validation des données de contact
    """
    
    class Meta:
        model = Laboratoire
        fields = ['nom', 'numero_identification', 'adresse', 'telephone', 'email', 'directeur', 'logo', 'horaires_ouverture']
        widgets = {
            'nom': forms.TextInput(),
            'numero_identification': forms.TextInput(),
            'adresse': forms.Textarea(attrs={'rows': 3}),
            'telephone': forms.TextInput(),
            'email': forms.EmailInput(),
            'directeur': forms.Select(),
            'horaires_ouverture': forms.Textarea(attrs={'rows': 4}),
        }
    def clean_telephone(self):
        """Validation du numéro de téléphone du laboratoire"""
        telephone = self.cleaned_data.get('telephone')
        if not telephone:
            raise ValidationError("Le numéro de téléphone est obligatoire.")
        return telephone
    
    def clean_email(self):
        """Validation de l'email du laboratoire"""
        email = self.cleaned_data.get('email')
        if not email:
            raise ValidationError("L'adresse email est obligatoire.")
        return email

# ==================== FORMULAIRES ANALYSES ====================

class TypeAnalyseForm(BootstrapFormMixin,forms.ModelForm):
    """
    Formulaire pour la gestion des types d'analyse
    Inclut la validation des données techniques et tarifaires
    """
    
    class Meta:
        model = TypeAnalyse
        fields = [
            'nom', 'code', 'categorie', 'description', 'prix', 
            'delai_jours', 'delai_heures', 'unite_mesure', 
            'equipement_requis', 'reactif_consommable', 'commentaire'
        ]
        widgets = {
            'nom': forms.TextInput(attrs={'placeholder': 'Nom de l\'analyse'}),
            'code': forms.TextInput(attrs={'placeholder': 'Code de l\'analyse'}),
            'categorie': forms.Select(),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Description'}),
            'prix': forms.NumberInput(attrs={'step': '0.01'}),
            'delai_jours': forms.NumberInput(),
            'delai_heures': forms.NumberInput(),
            'unite_mesure': forms.Select(),
            'equipement_requis': forms.TextInput(attrs={'placeholder': 'Équipement requis'}),
            'reactif_consommable': forms.TextInput(attrs={'placeholder': 'Réactif/Consommable'}),
            'commentaire': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Commentaires'}),
        }
    def clean_code(self):
        """Validation de l'unicité du code d'analyse"""
        code = self.cleaned_data.get('code')
        if self.instance.pk:  # Modification
            if TypeAnalyse.objects.filter(code=code).exclude(pk=self.instance.pk).exists():
                raise ValidationError("Une analyse avec ce code existe déjà.")
        else:  # Création
            if TypeAnalyse.objects.filter(code=code).exists():
                raise ValidationError("Une analyse avec ce code existe déjà.")
        return code
    
    def clean_prix(self):
        """Validation du prix (doit être positif)"""
        prix = self.cleaned_data.get('prix')
        if prix < 0:
            raise ValidationError("Le prix ne peut pas être négatif.")
        return prix
    
    def clean_delai_heures(self):
        """Validation des heures supplémentaires (0-23)"""
        delai_heures = self.cleaned_data.get('delai_heures')
        if delai_heures < 0 or delai_heures > 23:
            raise ValidationError("Les heures supplémentaires doivent être entre 0 et 23.")
        return delai_heures

# ==================== FORMULAIRES SPÉCIALITÉS ====================

class SpecialiteForm(BootstrapFormMixin,forms.ModelForm):
    """
    Formulaire pour la gestion des spécialités médicales
    Gère l'association des analyses par spécialité
    """
    class Meta:
        model = Specialite
        fields = ['nom', 'code', 'description', 'analyses_associees', 'responsable']
        widgets = {
            'nom': forms.TextInput(attrs={'placeholder': 'Nom de la spécialité'}),
            'code': forms.TextInput(attrs={'placeholder': 'Code de la spécialité'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Description de la spécialité'}),
            'analyses_associees': forms.CheckboxSelectMultiple(),
            'responsable': forms.Select(),
        }
    def clean_code(self):
        """Validation de l'unicité du code de spécialité"""
        code = self.cleaned_data.get('code')
        if self.instance.pk:  # Modification
            if Specialite.objects.filter(code=code).exclude(pk=self.instance.pk).exists():
                raise ValidationError("Une spécialité avec ce code existe déjà.")
        else:  # Création
            if Specialite.objects.filter(code=code).exists():
                raise ValidationError("Une spécialité avec ce code existe déjà.")
        return code

# ==================== FORMULAIRES DEMANDES D'ANALYSE ====================

class DemandeAnalyseForm(BootstrapFormMixin,forms.ModelForm):
    """
    Formulaire pour la création et modification des demandes d'analyse
    Inclut la sélection multiple des analyses avec filtrage des actives
    """
    
    analyses = forms.ModelMultipleChoiceField(
        queryset=TypeAnalyse.objects.filter(actif=True),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        help_text="Sélectionnez les analyses à réaliser"
    )
    
    class Meta:
        model = DemandeAnalyse
        fields = [
            'nom_demandeur', 'telephone_demandeur', 'nom_patient',
            'genre_patient', 'adresse_patient', 'date_naissance_patient',
            'renseignements_cliniques', 'analyses'
        ]
        widgets = {
            'nom_demandeur': forms.TextInput(attrs={'placeholder': 'Nom du demandeur'}),
            'telephone_demandeur': forms.TextInput(attrs={'placeholder': 'Téléphone  du demandeur'}),
            'nom_patient': forms.TextInput(attrs={'placeholder': 'Nom du patient'}),
            'genre_patient': forms.Select(),
            'adresse_patient': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Adresse du patient'}),
            'date_naissance_patient': forms.DateInput(attrs={'type': 'date'}),
            'renseignements_cliniques': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Renseignements cliniques, symptômes, antécédents...'}),
        }
    def clean_date_naissance_patient(self):
        """Validation de la date de naissance (ne peut pas être dans le futur)"""
        date_naissance = self.cleaned_data.get('date_naissance_patient')
        if date_naissance and date_naissance > timezone.now().date():
            raise ValidationError("La date de naissance ne peut pas être dans le futur.")
        return date_naissance
    def clean_telephone_demandeur(self):
        """Validation du numéro de téléphone du demandeur"""
        telephone = self.cleaned_data.get('telephone_demandeur')
        if not telephone:
            raise ValidationError("Le numéro de téléphone du demandeur est obligatoire.")
        return telephone

class SaisirResultatForm(BootstrapFormMixin,forms.ModelForm):
    """
    Formulaire pour la saisie des résultats d'analyse par les techniciens
    Inclut les champs techniques et d'interprétation
    """
    
    class Meta:
        model = LigneDemandeAnalyse
        fields = ['resultat', 'valeur_normale', 'commentaire_technicien']
        widgets = {
            'resultat': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Saisissez le résultat de l\'analyse...'}),
            'valeur_normale': forms.TextInput(attrs={'placeholder': 'Plage de valeurs normales de référence'}),
            'commentaire_technicien': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Commentaires, observations techniques...'}),
        }
    def clean_resultat(self):
        """Validation du résultat (ne peut pas être vide)"""
        resultat = self.cleaned_data.get('resultat')
        if not resultat or not resultat.strip():
            raise ValidationError("Le résultat ne peut pas être vide.")
        return resultat.strip()
# ==================== FORMULAIRES STOCK ====================

class ArticleForm(BootstrapFormMixin,forms.ModelForm):
    """
    Formulaire pour la gestion des articles en stock
    Inclut la validation des quantités et seuils
    """
    class Meta:
        model = Article
        fields = ['code', 'nom', 'categorie', 'quantite_stock', 'quantite_seuil', 'unite', 'fournisseur']
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'Code unique de l\'article'}),
            'nom': forms.TextInput(attrs={'placeholder': 'Désignation complète'}),
            'categorie': forms.Select(),
            'quantite_stock': forms.NumberInput(attrs={'min': '0'}),
            'quantite_seuil': forms.NumberInput(attrs={'min': '0'}),
            'unite': forms.TextInput(attrs={'placeholder': 'Unité de mesure (pièce, litre, kg...)'}),
            'fournisseur': forms.TextInput(attrs={'placeholder': 'Nom du fournisseur principal'}),
        }
    
    def clean_code(self):
        """Validation de l'unicité du code article"""
        code = self.cleaned_data.get('code')
        if self.instance.pk:  # Modification
            if Article.objects.filter(code=code).exclude(pk=self.instance.pk).exists():
                raise ValidationError("Un article avec ce code existe déjà.")
        else:  # Création
            if Article.objects.filter(code=code).exists():
                raise ValidationError("Un article avec ce code existe déjà.")
        return code
    
    def clean_quantite_seuil(self):
        """Validation du seuil (doit être positif)"""
        quantite_seuil = self.cleaned_data.get('quantite_seuil')
        if quantite_seuil < 0:
            raise ValidationError("Le seuil d'alerte ne peut pas être négatif.")
        return quantite_seuil
    
    def clean(self):
        """Validation croisée : stock ne peut pas être négatif"""
        cleaned_data = super().clean()
        quantite_stock = cleaned_data.get('quantite_stock')
        
        if quantite_stock is not None and quantite_stock < 0:
            self.add_error('quantite_stock', "La quantité en stock ne peut pas être négative.")
        
        return cleaned_data


class AjusterStockForm(BootstrapFormMixin,forms.Form):
    """
    Formulaire pour l'ajustement des stocks (entrées/sorties)
    Formulaire standalone (non basé sur un modèle)
    """
    
    TYPE_AJUSTEMENT_CHOICES = [
        ('entree', 'Entrée en stock'),
        ('sortie', 'Sortie de stock'),
    ]
    
    type_ajustement = forms.ChoiceField(
        choices=TYPE_AJUSTEMENT_CHOICES,
        widget=forms.Select(),
        label="Type d'ajustement"
    )
    quantite = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'placeholder': 'Quantité'}),
        label="Quantité"
    )
    motif = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Motif de l\'ajustement...'}),
        label="Motif (optionnel)"
    )
    def clean_quantite(self):
        """Validation de la quantité (doit être positive)"""
        quantite = self.cleaned_data.get('quantite')
        if quantite <= 0:
            raise ValidationError("La quantité doit être supérieure à zéro.")
        return quantite