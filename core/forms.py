from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import User  # On utilise le nouveau nom 'User'
from .sites_data import SITE_CHOICES

class CustomUserCreationForm(UserCreationForm):
    # Ajout du champ nom complet pour le site touristique
    full_name = forms.CharField(
        max_length=255, 
        required=True, 
        label="Nom complet",
        widget=forms.TextInput(attrs={'placeholder': 'Ex: Jean Dupont'})
    )

    class Meta(UserCreationForm.Meta):
        model = User
        # On inclut les champs nécessaires à l'inscription
        fields = ('full_name', 'email', 'username') 

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("Cet email est déjà utilisé.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.full_name = self.cleaned_data["full_name"]
        if commit:
            user.save()
        return user

class CustomAuthenticationForm(AuthenticationForm):
    # On personnalise le label pour que l'utilisateur sache qu'il peut entrer son email
    username = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={'autofocus': True}))

    def confirm_login_allowed(self, user):
        if not user.is_active:
            raise ValidationError(
                "Ce compte est désactivé. Veuillez contacter l'administration de VisitCM.",
                code='inactive',
            )
class ReservationForm(forms.Form):
    site_name = forms.ChoiceField(choices=SITE_CHOICES, label="Destination")
    date_arrivee = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    date_depart = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    nb_personnes = forms.IntegerField(min_value=1, initial=1)
    hebergement = forms.CharField(max_length=150, required=False)

    def clean(self):
        cleaned = super().clean()
        arrivee, depart = cleaned.get('date_arrivee'), cleaned.get('date_depart')
        if arrivee and depart and depart <= arrivee:
            raise forms.ValidationError("La date de départ doit être après la date d'arrivée.")
        return cleaned