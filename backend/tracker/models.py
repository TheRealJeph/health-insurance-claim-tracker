import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager
from .storage import PrivateDocumentStorage


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")

        email = self.normalize_email(email).lower()

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role", "admin")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)
class User(AbstractUser):
    username = None

    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=16,
        choices=[
            ("patient", "Patient"),
            ("officer", "Officer"),
            ("admin", "Admin"),
        ],
        default="patient",
    )

    phone = models.CharField(max_length=30, blank=True)

    OFFICER_APPROVAL_STATUS = [
        ("not_required", "Not required"),
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    officer_approval_status = models.CharField(
        max_length=16,
        choices=OFFICER_APPROVAL_STATUS,
        default="not_required",
    )

    facility = models.ForeignKey(
        "Facility",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="officers",
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]
class Facility(models.Model):
 name=models.CharField(max_length=180)
 district=models.CharField(max_length=100,blank=True)
 def __str__(self): return self.name
class Claim(models.Model):
 STATUS=[("submitted","Submitted"),("under_review","Under review"),("approved","Approved"),("rejected","Rejected")]
 reference=models.CharField(max_length=24,unique=True,editable=False)
 patient=models.ForeignKey(User,on_delete=models.PROTECT,related_name="claims")
 facility=models.ForeignKey(Facility,on_delete=models.PROTECT)
 amount=models.DecimalField(max_digits=12,decimal_places=2)
 description=models.TextField(blank=True)
 status=models.CharField(max_length=20,choices=STATUS,default="submitted")
 rejection_reason=models.TextField(blank=True)
 submitted_at=models.DateTimeField(auto_now_add=True)
 updated_at=models.DateTimeField(auto_now=True)
 def save(self,*a,**kw):
  if not self.reference:self.reference="CLM-"+uuid.uuid4().hex[:10].upper()
  super().save(*a,**kw)
class ClaimDocument(models.Model):
    claim = models.ForeignKey(
        Claim,
        on_delete=models.CASCADE,
        related_name="documents"
    )

    file = models.FileField(
        storage=PrivateDocumentStorage(),
        upload_to="claims/%Y/%m/"
    )

    original_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.original_name} - {self.claim.reference}"
class ClaimHistory(models.Model):
 claim=models.ForeignKey(Claim,on_delete=models.CASCADE,related_name="history")
 status=models.CharField(max_length=20,choices=Claim.STATUS)
 note=models.TextField(blank=True)
 changed_by=models.ForeignKey(User,null=True,on_delete=models.SET_NULL)
 created_at=models.DateTimeField(auto_now_add=True)
class Notification(models.Model):
 user=models.ForeignKey(User,on_delete=models.CASCADE)
 title=models.CharField(max_length=180)
 message=models.TextField()
 is_read=models.BooleanField(default=False)
 created_at=models.DateTimeField(auto_now_add=True)
