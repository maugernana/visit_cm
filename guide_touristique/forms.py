from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model

User = get_user_model()

class GuideRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adresse Email")
    
    CHOICES = [
        ('tourist', 'Touriste / Visiteur'), 
        ('guide', 'Guide Local')
    ]
    role = forms.ChoiceField(choices=CHOICES, label="Je m'inscris en tant que")

    # CORRECTION ICI : On hérite simplement de forms.ModelForm ou on déclare sans hériter de Meta de base
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data.get('role')
        
        # Gestion des rôles selon le choix dans le formulaire
        if role == 'guide':
            user.is_guide = True    # Active le statut de guide
            user.is_tourist = False
        else:
            user.is_guide = False
            user.is_tourist = True  # Par défaut, c'est un touriste
            
        if commit:
            user.save()
        return user


class GuideLoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Nom d'utilisateur",
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': "Entrez votre nom d'utilisateur"
        })
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Entrez votre mot de passe'
        })
    )