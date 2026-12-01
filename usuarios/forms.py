from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import CuentaAcceso, RolCuenta


class CuentaAccesoCreateForm(forms.ModelForm):
    password = forms.CharField(
        label="Contraseña inicial",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "autocomplete": "new-password",
            "placeholder": "Escribe la contraseña inicial",
        }),
        help_text="Esta contraseña se guardará mediante el sistema seguro de Django.",
    )

    class Meta:
        model = CuentaAcceso
        fields = ["email", "id_rol", "esta_activo"]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email"}),
            "id_rol": forms.Select(attrs={"class": "form-select"}),
            "esta_activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if CuentaAcceso.objects.filter(email__iexact=email).exists():
            raise ValidationError("Ya existe una cuenta de acceso con este correo.")
        User = get_user_model()
        if User.objects.filter(username__iexact=email).exclude(email__iexact=email).exists():
            raise ValidationError("El correo ya está ocupado como nombre de usuario por otra cuenta.")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password


class CuentaAccesoUpdateForm(forms.ModelForm):
    password = forms.CharField(
        label="Nueva contraseña (opcional)",
        required=False,
        strip=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "autocomplete": "new-password",
            "placeholder": "Déjalo vacío para conservar la contraseña actual",
        }),
        help_text="Si la cuenta todavía no tiene usuario Django, debes establecer una contraseña aquí.",
    )

    class Meta:
        model = CuentaAcceso
        fields = ["email", "id_rol", "esta_activo"]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email"}),
            "id_rol": forms.Select(attrs={"class": "form-select"}),
            "esta_activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        duplicate = CuentaAcceso.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise ValidationError("Ya existe otra cuenta de acceso con este correo.")
        return email

    def clean_password(self):
        password = self.cleaned_data.get("password")
        if password:
            validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")
        if not email:
            return cleaned_data

        User = get_user_model()
        old_email = self.instance.email
        old_user = (
            User.objects.filter(email__iexact=old_email).first()
            or User.objects.filter(username__iexact=old_email).first()
        )
        new_user = (
            User.objects.filter(email__iexact=email).first()
            or User.objects.filter(username__iexact=email).first()
        )

        if old_user and new_user and old_user.pk != new_user.pk:
            self.add_error("email", "El nuevo correo ya pertenece a otro usuario.")
            return cleaned_data

        user_exists = old_user is not None or new_user is not None
        if not user_exists and not password:
            self.add_error(
                "password",
                "Esta cuenta aún no tiene usuario de Django. Escribe una contraseña para habilitar el acceso.",
            )
        return cleaned_data


class RegistroPublicoForm(forms.ModelForm):
    email = forms.EmailField(
        label="Correo Electrónico",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "correo@utvam.edu.mx"})
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "••••••••"})
    )
    rol_solicitado = forms.ModelChoiceField(
        queryset=RolCuenta.objects.all(),
        label="Rol que solicitas",
        widget=forms.Select(attrs={"class": "form-select"}),
        empty_label="-- Selecciona un Rol --"
    )

    class Meta:
        model = get_user_model()
        fields = ["email", "password"]

    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data["email"].strip().lower()
        user.username = email
        user.email = email
        user.set_password(self.cleaned_data["password"])
        user.is_active = False

        if commit:
            user.save()
            rol = self.cleaned_data["rol_solicitado"]
            CuentaAcceso.objects.create(
                email=user.email,
                id_rol=rol,
                esta_activo=False
            )
        return user
