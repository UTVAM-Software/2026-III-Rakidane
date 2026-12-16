from django.test import TestCase

from .forms import CuentaAccesoCreateForm, CuentaAccesoUpdateForm
from .models import CuentaAcceso, RolCuenta
from .views import _sincronizar_usuario_cuenta


class CuentaAccesoAuthenticationTests(TestCase):
    def setUp(self):
        self.rol = RolCuenta.objects.create(
            nombre_rol="Docente",
            descripcion="Rol para pruebas",
        )

    def test_create_form_requires_a_password(self):
        form = CuentaAccesoCreateForm(data={
            "email": "docente@example.test",
            "id_rol": str(self.rol.pk),
            "esta_activo": "on",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)

    def test_account_creation_creates_django_user_with_hashed_password(self):
        account = CuentaAcceso.objects.create(
            email="docente@example.test",
            id_rol=self.rol,
            esta_activo=True,
        )
        raw_password = "Nube-Limon-2026!Clave"

        user = _sincronizar_usuario_cuenta(account, password=raw_password)

        self.assertEqual(user.email, account.email)
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password(raw_password))
        self.assertNotEqual(user.password, raw_password)
        self.assertTrue(user.groups.filter(name="Docente").exists())
        account.refresh_from_db()
        self.assertIsNone(account.password_hash)

    def test_editing_orphan_account_requires_password(self):
        account = CuentaAcceso.objects.create(
            email="sinusuario@example.test",
            id_rol=self.rol,
            esta_activo=True,
        )
        form = CuentaAccesoUpdateForm(
            instance=account,
            data={
                "email": account.email,
                "id_rol": str(self.rol.pk),
                "esta_activo": "on",
                "password": "",
            },
        )

        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)
