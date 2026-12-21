
from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    PermissionsMixin,
    BaseUserManager
)


class UserManager(BaseUserManager):

    def create_user(self, cnic, email, full_name, contact_number, password=None):
        if not cnic:
            raise ValueError("CNIC is required")

        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)

        user = self.model(
            cnic=cnic,
            email=email,
            full_name=full_name,
            contact_number=contact_number
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, cnic, email, full_name, contact_number, password=None):
        user = self.create_user(
            cnic=cnic,
            email=email,
            full_name=full_name,
            contact_number=contact_number,
            password=password
        )

        user.is_staff = True
        user.is_superuser = True
        user.email_verified = True
        user.save(using=self._db)

        return user


class User(AbstractBaseUser, PermissionsMixin):

    cnic = models.CharField(max_length=13, unique=True)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    contact_number = models.CharField(max_length=20)

    email_verified = models.BooleanField(default=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'cnic'

    REQUIRED_FIELDS = ['email', 'full_name', 'contact_number']

    def __str__(self):
        return self.cnic
