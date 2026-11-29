from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.contrib.auth.validators import UnicodeUsernameValidator

class UserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra_fields):
        if not email or not username:
            raise ValueError('Email và Username không được để trống')
        
        email = self.normalize_email(email)
        username = self.model.normalize_username(username)
        
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        
        return user
    
    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, username, password, **extra_fields)
        

class User(AbstractUser):
    first_name = None
    last_name = None
    
    username_validator = UnicodeUsernameValidator()
    
    username = models.CharField(
        max_length=100, unique=True, blank=False, validators=[username_validator], verbose_name='Username'
    )
    email = models.EmailField(
        unique=True, verbose_name='Email'
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    objects = UserManager()
    
    def get_full_name(self):
        return f'{self.username} - {self.email}'
    
    def get_short_name(self):
        return f'{self.email}'
    
    def __str__(self):
        return f'{self.email} - {self.username}'
    