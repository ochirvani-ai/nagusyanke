
"""
Архитектура и реализация социальной сети для машинистов спецтехники: 
Интеграция Django, Flask и внешних сервисов для создания цифрового бортжурнала

Генерация структуры проекта и кода для MVP "На Гусянке"
"""

import os
from pathlib import Path

# 1. Генерация структуры проекта
def generate_project_structure():
    """
    #Генерирует дерево файлов проекта Django для социальной сети "На Гусянке"
    """
structure = [
"nas_gusyanke/",
"├── manage.py",
"├── nas_gusyanke/",
"│   ├── __init__.py",
"│   ├── settings.py",
"│   ├── urls.py",
"│   └── wsgi.py",
"├── users/",
"│   ├── __init__.py",
"│   ├── models.py",
"│   ├── views.py",
"│   ├── urls.py",
"│   ├── admin.py",
"│   ├── serializers.py",
"│   └── apps.py",
"├── journal/",
"│   ├── __init__.py",
"│   ├── models.py",
"│   ├── views.py",
"│   ├── urls.py",
"│   ├── admin.py",
"│   ├── serializers.py",
"│   └── apps.py",
"├── core/",
"│   ├── __init__.py",
"│   ├── models.py",
"│   ├── views.py",
"│   ├── admin.py",
"│   ├── apps.py",
"│   └── management/",
"│       └── commands/",
"│           └── populate_equipment.py",
"├── api/",
"│   ├── __init__.py",
"│   ├── views.py",
"│   ├── urls.py",
"│   ├── serializers.py",
"│   └── apps.py",
"├── payments/",
"│   ├── __init__.py",
"│   ├── models.py",
"│   ├── views.py",
"│   ├── urls.py",
"│   ├── apps.py",
"│   └── services.py",
"├── static/",
"├── media/",
"├── templates/",
"├── requirements.txt",
"├── Dockerfile",
"├── docker-compose.yml",
"└── README.md",
]

print("Структура проекта:")
for item in structure:
    print(item)

# 2. Код моделей
def generate_models_code():
#"""
#Генерирует код моделей для всех приложений
#"""

# users/models.py
    users_models_content = '''
"""
#Модели приложения users - пользователи и профили машинистов
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator


class User(AbstractUser):
"""
Кастомная модель пользователя, расширяющая AbstractUser
"""
phone_validator = RegexValidator(
regex=r'^\\+?1?\\d{9,15}$',
message="Телефон должен быть в формате: '+999999999'. От 9 до 15 цифр."
)

phone = models.CharField(
validators=[phone_validator],
max_length=17,
unique=True,
help_text="Телефон пользователя в формате +7XXXXXXXXXX"
)
nickname = models.CharField(max_length=150, unique=True)
is_verified = models.BooleanField(default=False)
consent_pd = models.DateTimeField(null=True, blank=True)
created_at = models.DateTimeField(auto_now_add=True)
updated_at = models.DateTimeField(auto_now=True)

def __str__(self):
return f"{self.username} ({self.nickname})"

class Meta:
db_table = 'users'
verbose_name = 'Пользователь'
verbose_name_plural = 'Пользователи'


class UserProfile(models.Model):
"""
Профиль машиниста с дополнительной информацией
"""
STATUS_CHOICES = [
('searching', 'В поиске'),
('busy', 'Занят'),
('not_looking', 'Не ищу'),
('part_time', 'Подработка'),
]

user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_looking')
license_categories = models.CharField(max_length=100, help_text="Категории прав через запятую")
experience_years = models.PositiveIntegerField(default=0)
fms_experience = models.TextField(blank=True, help_text="Опыт работы с FMS-системами")
bio = models.TextField(max_length=1000, blank=True)
city = models.CharField(max_length=100)

# Связи с справочниками
equipment_brands = models.ManyToManyField('core.EquipmentBrand', blank=True)
equipment_models = models.ManyToManyField('core.EquipmentModel', blank=True)
skills = models.ManyToManyField('core.Skill', blank=True)

created_at = models.DateTimeField(auto_now_add=True)
updated_at = models.DateTimeField(auto_now=True)

def __str__(self):
return f"Профиль {self.user.username}"

class Meta:
db_table = 'user_profiles'
verbose_name = 'Профиль пользователя'
verbose_name_plural = 'Профили пользователей'


class DrivingLicense(models.Model):
"""
Модель для хранения фотографий водительских прав
"""
user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='license')
front_image = models.ImageField(upload_to='licenses/front/')
back_image = models.ImageField(upload_to='licenses/back/')
uploaded_at = models.DateTimeField(auto_now_add=True)

def __str__(self):
return f"Права {self.user.username}"

class Meta:
db_table = 'driving_licenses'
verbose_name = 'В verbose_name_plural = 'Водительские права'
'''

# journal/models.py
journal_models_content = '''
"""
Модели приложения journal - бортжурнал и публикации
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone
from core.models import EquipmentModel
from django.contrib.gis.geos import Point
from django.contrib.gis.db import models as gis_models


User = get_user_model()


class JournalEntry(models.Model):
"""
Запись в бортжурнале - фото/видео/документ с геолокацией
"""
CONTENT_TYPE_CHOICES = [
('photo', 'Фото'),
('video', 'Видео'),
('document', 'Документ'),
]

MODERATION_STATUS_CHOICES = [
('pending', 'На модерации'),
('approved', 'Одобрено'),
('rejected', 'Отклонено'),
]

author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='journal_entries')
content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)
media_file = models.FileField(upload_to='journal_media/')
geotag = gis_models.PointField(srid=4326, null=True, blank=True)  # Для хранения геолокации
caption = models.TextField(max_length=1000, blank=True)
timestamp = models.DateTimeField(default=timezone.now)
is_verified = models.BooleanField(default=False)
verification_notes = models.TextField(blank=True)
moderation_status = models.CharField(max_length=20, choices=MODERATION_STATUS_CHOICES, default='pending')

# Дополнительные поля для описания работы
equipment_used = models.ForeignKey(EquipmentModel, on_delete=models.SET_NULL, null=True, blank=True)
work_description = models.TextField(max_length=2000, blank=True)
work_start_time = models.DateTimeField(null=True, blank=True)
work_end_time = models.DateTimeField(null=True, blank=True)

created_at = models.DateTimeField(auto_now_add=True)
updated_at = models.DateTimeField(auto_now=True)

def clean(self):
if self.content_type == 'photo' and not self.media_file.name.lower().endswith(('.jpg', '.jpeg', '.png')):
    raise ValidationError('Фото должно быть в формате JPG или PNG')
if self.content_type == 'video' and not self.media_file.name.lower().endswith(('.mp4', '.avi', '.mov')):
    raise ValidationError('Видео должно быть в формате MP4, AVI или MOV')

def __str__(self):
return f"Запись {self.id} от {self.author.username}"

class Meta:
db_table = 'journal_entries'
verbose_name = 'Запись бортжурнала'
verbose_name_plural = 'Записи бортжурнала'


class Verification(models.Model):
"""
Модель для подтверждения записей другими пользователями
"""
entry = models.ForeignKey(JournalEntry, on_delete=models.CASCADE, related_name='verifications')
verifier = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verified_entries')
verified_at = models.DateTimeField(auto_now_add=True)
notes = models.TextField(blank=True)

def __str__(self):
return f"{self.verifier.username} подтвердил {self.entry.id}"

class Meta:
db_table = 'verifications'
verbose_name = 'Подтверждение записи'
verbose_name_plural = 'Подтверждения записей'
unique_together = ('entry', 'verifier')  # Один пользователь может подтвердить запись только один раз
'''

# core/models.py
core_models_content = '''
"""
Модели приложения core - справочники и общие данные
"""
from django.db import models


class EquipmentBrand(models.Model):
"""
Марка спецтехники (например, Komatsu, Caterpillar)
"""
name = models.CharField(max_length=100, unique=True)
description = models.TextField(blank=True)

def __str__(self):
return self.name

class Meta:
db_table = 'equipment_brands'
verbose_name = 'Марка техники'
verbose_name_plural = 'Марки техники'


class EquipmentModel(models.Model):
"""
Модель спецтехники (например, Komatsu PC200)
"""
brand = models.ForeignKey(EquipmentBrand, on_delete=models.CASCADE, related_name='models')
name = models.CharField(max_length=100, unique=True)
description = models.TextField(blank=True)
year = models.PositiveIntegerField(null=True, blank=True)

def __str__(self):
return f"{self.brand.name} {self.name}"

class Meta:
db_table = 'equipment_models'
verbose_name = 'Модель техники'
verbose_name_plural = 'Модели техники'


class Skill(models.Model):
"""
Навык/обязанность/разряд по ЕТКС
"""
SKILL_CATEGORY_CHOICES = [
('position', 'Должность'),
('skill', 'Навык'),
('rank', 'Разряд'),
('certification', 'Сертификация'),
]

name = models.CharField(max_length=200)
category = models.CharField(max_length=20, choices=SKILL_CATEGORY_CHOICES)
description = models.TextField(blank=True)

def __str__(self):
return f"{self.name} ({self.get_category_display()})"

class Meta:
db_table = 'skills'
verbose_name = 'Навык'
verbose_name_plural = 'Навыки'


class DataProcessingConsent(models.Model):
"""
Модель для хранения согласий на обработку персональных данных (152-ФЗ)
"""
user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='consents')
consent_date = models.DateTimeField()
consent_version = models.CharField(max_length=20, default='1.0')
ip_address = models.GenericIPAddressField(null=True, blank=True)
user_agent = models.TextField(blank=True)

def __str__(self):
return f"Согласие {self.user.username} {self.consent_date}"

class Meta:
db_table = 'data_processing_consents'
verbose_name = 'Согласие на обработку ПДн'
verbose_name_plural = 'Согласия на обработку ПДн'
'''

# payments/models.py
payments_models_content = '''
"""
Модели приложения payments - платежи и разблокировка контактов
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone


User = get_user_model()


class ContactUnlock(models.Model):
"""
Модель для отслеживания оплаты доступа к контактам машиниста
"""
STATUS_CHOICES = [
('pending', 'Ожидает оплаты'),
('paid', 'Оплачено'),
('completed', 'Завершено'),
('cancelled', 'Отменено'),
]

customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contact_unlock_requests')
target_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contact_unlocks_received')
amount = models.DecimalField(max_digits=10, decimal_places=2)
currency = models.CharField(max_length=3, default='RUB')
status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
payment_id = models.CharField(max_length=100, blank=True)  # ID платежа у провайдера
created_at = models.DateTimeField(auto_now_add=True)
updated_at = models.DateTimeField(auto_now=True)

def __str__(self):
return f"{self.customer.username} -> {self.target_user.username} ({self.status})"

class Meta:
db_table = 'contact_unlocks'
verbose_name = 'Разблокировка контакта'
verbose_name_plural = 'Разблокировки контактов'
'''

print("=== users/models.py ===")
# print(api_serializers_content)  # временно отключено
print("\n=== journal/models.py ===")
print(journal_models_content)
print("\n=== core/models.py ===")
print(core_models_content)
print("\n=== payments/models.py ===")
print(payments_models_content)


# 3. Код API Views
def generate_api_views():
#"""
#Генерирует код API Views и Serializers
#"""

# api/serializers.py
    api_serializers_content = '''
"""
Сериализаторы API
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from users.models import UserProfile, DrivingLicense
from journal.models import JournalEntry, Verification
from core.models import EquipmentBrand, EquipmentModel, Skill
from django.contrib.gis.geos import Point


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
class Meta:
model = User
fields = ['id', 'username', 'first_name', 'last_name', 'email', 'phone', 'nickname', 'is_verified']
read_only_fields = ['is_verified']


class UserProfileSerializer(serializers.ModelSerializer):
user = UserSerializer(read_only=True)
equipment_brands = serializers.PrimaryKeyRelatedField(queryset=EquipmentBrand.objects.all(), many=True)
equipment_models = serializers.PrimaryKeyRelatedField(queryset=EquipmentModel.objects.all(), many=True)
skills = serializers.PrimaryKeyRelatedField(queryset=Skill.objects.all(), many=True)

class Meta:
model = UserProfile
fields = '__all__'
read_only_fields = ['created_at', 'updated_at']


class DrivingLicenseSerializer(serializers.ModelSerializer):
class Meta:
model = DrivingLicense
fields = '__all__'
read_only_fields = ['uploaded_at']


class JournalEntrySerializer(serializers.ModelSerializer):
author_username = serializers.CharField(source='author.username', read_only=True)
geotag = serializers.SerializerMethodField()

class Meta:
model = JournalEntry
fields = '__all__'
read_only_fields = ['author', 'created_at', 'updated_at', 'moderation_status', 'is_verified']

def get_geotag(self, obj):
if obj.geotag:
    return {
        'latitude': obj.geotag.y,
        'longitude': obj.geotag.x
    }
return None

def create(self, validated_data):
user = self.context['request'].user
validated_data['author'] = user
return super().create(validated_data)


class VerificationSerializer(serializers.ModelSerializer):
verifier_username = serializers.CharField(source='verifier.username', read_only=True)

class Meta:
model = Verification
fields = '__all__'
read_only_fields = ['verifier', 'verified_at']

def create(self, validated_data):
user = self.context['request'].user
validated_data['verifier'] = user
return super().create(validated_data)
'''

# api/views.py
api_views_content = '''
"""
Views API
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate, login
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.conf import settings
import redis
import random
import string
from users.models import UserProfile, DrivingLicense
from journal.models import JournalEntry, Verification
from .serializers import (
UserSerializer, UserProfileSerializer, DrivingLicenseSerializer,
JournalEntrySerializer, VerificationSerializer
)
from django.contrib.gis.geos import Point


User = get_user_model()
redis_client = redis.Redis.from_url(settings.REDIS_URL)


class RegisterView(APIView):
"""
Регистрация пользователя по телефону
"""
permission_classes = [permissions.AllowAny]

def post(self, request):
phone = request.data.get('phone')
username = request.data.get('username')
password = request.data.get('password')
nickname = request.data.get('nickname')

# Проверяем уникальность
if User.objects.filter(phone=phone).exists():
    return Response({'error': 'Пользователь с таким телефоном уже существует'}, 
                    status=status.HTTP_400_BAD_REQUEST)

if User.objects.filter(nickname=nickname).exists():
    return Response({'error': 'Никнейм занят'}, 
                    status=status.HTTP_400_BAD_REQUEST)

# Создаем пользователя
user = User.objects.create_user(
    username=username,
    phone=phone,
    nickname=nickname,
    password=password
)

# Генерируем код подтверждения
confirmation_code = ''.join(random.choices(string.digits, k=6))
redis_client.setex(f"sms_code_{phone}", 300, confirmation_code)  # TTL 5 минут

# TODO: Отправить SMS с кодом (реализация через провайдера)
print(f"Отправлен SMS-код: {confirmation_code}")  # Заглушка

# Создаем профиль
UserProfile.objects.create(user=user)

return Response({
    'message': 'Код подтверждения отправлен',
    'user_id': user.id
}, status=status.HTTP_201_CREATED)


class ConfirmPhoneView(APIView):
"""
Подтверждение телефона по коду
"""
permission_classes = [permissions.AllowAny]

def post(self, request):
phone = request.data.get('phone')
code = request.data.get('code')

stored_code = redis_client.get(f"sms_code_{phone}")

if stored_code and stored_code.decode() == code:
    try:
        user = User.objects.get(phone=phone)
        user.is_verified = True
        user.save()
        
        # Удаляем код из кеша
        redis_client.delete(f"sms_code_{phone}")
        
        return Response({'message': 'Телефон подтвержден'}, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({'error': 'Пользователь не найден'}, status=status.HTTP_404_NOT_FOUND)
else:
    return Response({'error': 'Неверный код подтверждения'}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveUpdateAPIView):
"""
Получение и обновление профиля пользователя
"""
serializer_class = UserProfileSerializer
permission_classes = [permissions.IsAuthenticated]

def get_object(self):
profile, created = UserProfile.objects.get_or_create(user=self.request.user)
return profile


class JournalEntryListView(generics.ListCreateAPIView):
"""
Список записей бортжурнала (для текущего пользователя или всех)
"""
serializer_class = JournalEntrySerializer
permission_classes = [permissions.IsAuthenticated]

def get_queryset(self):
# Фильтруем только одобренные записи, если не админ
if self.request.user.is_staff:
    return JournalEntry.objects.all()
else:
    return JournalEntry.objects.filter(moderation_status='approved')

def perform_create(self, serializer):
# Извлекаем геолокацию из EXIF если доступна
geotag = self.request.data.get('geotag')
if geotag:
    point = Point(float(geotag['longitude']), float(geotag['latitude']))
    serializer.save(author=self.request.user, geotag=point)
else:
    serializer.save(author=self.request.user)


class JournalEntryDetailView(generics.RetrieveUpdateDestroyAPIView):
"""
Получение, обновление или удаление конкретной записи
"""
serializer_class = JournalEntrySerializer
permission_classes = [permissions.IsAuthenticated]

def get_queryset(self):
return JournalEntry.objects.filter(author=self.request.user)


class VerificationCreateView(generics.CreateAPIView):
"""
Создание подтверждения записи
"""
serializer_class = VerificationSerializer
permission_classes = [permissions.IsAuthenticated]

def perform_create(self, serializer):
serializer.save(verifier=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_profile_stats(request):
"""
Статистика профиля пользователя
"""
profile = request.user.profile
stats = {
'total_entries': profile.user.journal_entries.count(),
'verified_entries': profile.user.journal_entries.filter(is_verified=True).count(),
'total_verifications': Verification.objects.filter(verifier=request.user).count(),
}
return Response(stats)
'''

print("=== api/serializers.py ===")
# print(api_serializers_content) # временно отключено
print("\n=== api/views.py ===")
print(api_views_content)


# 4. Конфигурация settings.py
def generate_settings():
#"""
#Генерирует конфигурацию settings.py
#"""
    settings_content = '''
"""
Конфигурация Django для проекта "На Гусянке"
"""
import os
from pathlib import Path
from decouple import config


BASE_DIR = Path(__file__).resolve().parent.parent


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='your-secret-key-here')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=False, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')


# Application definition
INSTALLED_APPS = [
'django.contrib.admin',
'django.contrib.auth',
'django.contrib.contenttypes',
'django.contrib.sessions',
'django.contrib.messages',
'django.contrib.staticfiles',
'django.contrib.gis',

# Third party
'rest_framework',
'rest_framework_gis',
'corsheaders',
'django_filters',
'storages',
'auditlog',

# Local apps
'users.apps.UsersConfig',
'journal.apps.JournalConfig',
'core.apps.CoreConfig',
'api.apps.ApiConfig',
'payments.apps.PaymentsConfig',
]

MIDDLEWARE = [
'corsheaders.middleware.CorsMiddleware',
'django.middleware.security.SecurityMiddleware',
'django.contrib.sessions.middleware.SessionMiddleware',
'django.middleware.common.CommonMiddleware',
'django.middleware.csrf.CsrfViewMiddleware',
'django.contrib.auth.middleware.AuthenticationMiddleware',
'django.contrib.messages.middleware.MessageMiddleware',
'django.middleware.clickjacking.XFrameOptionsMiddleware',

# Audit log middleware
'auditlog.middleware.AuditlogMiddleware',
]

ROOT_URLCONF = 'nas_gusyanke.urls'

TEMPLATES = [
{
'BACKEND': 'django.template.backends.django.DjangoTemplates',
'DIRS': [BASE_DIR / 'templates'],
'APP_DIRS': True,
'OPTIONS': {
    'context_processors': [
        'django.template.context_processors.debug',
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ],
},
},
]

WSGI_APPLICATION = 'nas_gusyanke.wsgi.application'


# Database
DATABASES = {
'default': {
'ENGINE': 'django.contrib.gis.db.backends.postgis',
'NAME': config('DB_NAME', default='nas_gusyanke_db'),
'USER': config('DB_USER', default='postgres'),
'PASSWORD': config('DB_PASSWORD', default=''),
'HOST': config('DB_HOST', default='localhost'),
'PORT': config('DB_PORT', default='5432'),
'OPTIONS': {
    'sslmode': 'require',
},
}
}


# Password validation
AUTH_PASSWORD_VALIDATORS = [
{
'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
},
{
'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
},
{
'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
},
{
'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
},
]


# Internationalization
LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
BASE_DIR / 'static',
]

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField model
AUTH_USER_MODEL = 'users.User'


# REST Framework
REST_FRAMEWORK = {
'DEFAULT_AUTHENTICATION_CLASSES': [
'rest_framework.authentication.SessionAuthentication',
],
'DEFAULT_PERMISSION_CLASSES': [
'rest_framework.permissions.IsAuthenticated',
],
'DEFAULT_FILTER_BACKENDS': [
'django_filters.rest_framework.DjangoFilterBackend',
],
'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
'PAGE_SIZE': 20
}


# Security settings for compliance with 152-FZ
SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=True, cast=bool)
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

# Yandex Object Storage configuration
if config('USE_S3_STORAGE', default=False, cast=bool):
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME')
AWS_S3_ENDPOINT_URL = 'https://storage.yandexcloud.net'
AWS_S3_REGION_NAME = 'ru-central1'
AWS_S3_FILE_OVERWRITE = False
AWS_DEFAULT_ACL = None
AWS_S3_VERIFY = True


# Redis configuration
REDIS_URL = config('REDIS_URL', default='redis://localhost:6379/0')


# Celery Configuration
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE


# SMS Provider configuration
SMS_PROVIDER_API_KEY = config('SMS_PROVIDER_API_KEY', default='')
SMS_PROVIDER_URL = config('SMS_PROVIDER_URL', default='https://sms.ru/sms/send')


# Audit log configuration
AUDITLOG_INCLUDE_ALL_MODELS = True
AUDITLOG_EXCLUDE_TRACKING_FIELDS = ['updated_at']


# Logging
LOGGING = {
'version': 1,
'disable_existing_loggers': False,
'formatters': {
'verbose': {
    'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
    'style': '{',
},
'json': {
    '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
    'format': '%(asctime)s %(name)s %(levelname)s %(funcName)s %(lineno)d %(message)s',
},
},
'handlers': {
'console': {
    'class': 'logging.StreamHandler',
    'formatter': 'json',
},
},
'root': {
'handlers': ['console'],
'level': 'INFO',
},
}
'''

print("=== nas_gusyanke/settings.py ===")
# print(settings_content)  # временно отключено


# 5. Docker конфигурация
def generate_docker_config():
#"""
#Генерирует Dockerfile и docker-compose.yml
#"""

# Dockerfile
    dockerfile_content = '''FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "nas_gusyanke.wsgi:application"]
'''

# docker-compose.yml
docker_compose_content = '''version: '3.8'

services:
web:
build: .
ports:
- "8000:8000"
environment:
- DEBUG=1
- SECRET_KEY=your-dev-secret-key
- DB_HOST=db
- DB_NAME=nas_gusyanke_db
- DB_USER=postgres
- DB_PASSWORD=postgres
- REDIS_URL=redis://redis:6379/0
- USE_S3_STORAGE=false
depends_on:
- db
- redis
volumes:
- ./staticfiles:/app/staticfiles
- ./media:/app/media

db:
image: postgis/postgis:15-3.3-alpine
environment:
- POSTGRES_DB=nas_gusyanke_db
- POSTGRES_USER=postgres
- POSTGRES_PASSWORD=postgres
volumes:
- postgres_data:/var/lib/postgresql/data
ports:
- "5432:5432"

redis:
image: redis:7-alpine
ports:
- "6379:6379"

celery:
build: .
command: celery -A nas_gusyanke worker --loglevel=info
environment:
- DEBUG=1
- SECRET_KEY=your-dev-secret-key
- DB_HOST=db
- DB_NAME=nas_gusyanke_db
- DB_USER=postgres
- DB_PASSWORD=postgres
- REDIS_URL=redis://redis:6379/0
depends_on:
- db
- redis
volumes:
- .:/app

celery-beat:
build: .
command: celery -A nas_gusyanke beat --loglevel=info
environment:
- DEBUG=1
- SECRET_KEY=your-dev-secret-key
- DB_HOST=db
- DB_NAME=nas_gusyanke_db
- DB_USER=postgres
- DB_PASSWORD=postgres
- REDIS_URL=redis://redis:6379/0
depends_on:
- redis

volumes:
postgres_data:
'''

print("=== Dockerfile ===")
# print(dockerfile_content)  # временно отключено
print("\n=== docker-compose.yml ===")
print(docker_compose_content)


# 6. Management command для справочников
def generate_management_command():
#"""
#Генерирует management command для наполнения справочников
#"""
    management_cmd_content = '''"""
Management command для наполнения справочников оборудования
"""
from django.core.management.base import BaseCommand
from core.models import EquipmentBrand, EquipmentModel, Skill


class Command(BaseCommand):
help = 'Наполняет справочники марками, моделями техники и навыками'

def handle(self, *args, **options):
# Создаем марки техники
brands_data = [
    {'name': 'Komatsu', 'description': 'Японская компания-производитель строительной техники'},
    {'name': 'Caterpillar', 'description': 'Американская компания-производитель строительной техники'},
    {'name': 'Volvo', 'description': 'Шведская компания-производитель строительной техники'},
    {'name': 'Liebherr', 'description': 'Немецкая компания-производитель строительной техники'},
    {'name': 'Hitachi', 'description': 'Японская компания-производитель строительной техники'},
    {'name': 'JCB', 'description': 'Британская компания-производитель строительной техники'},
]

for brand_data in brands_data:
    brand, created = EquipmentBrand.objects.get_or_create(
        name=brand_data['name'],
        defaults={'description': brand_data['description']}
    )
    if created:
        self.stdout.write(f'Создана марка: {brand.name}')
    else:
        self.stdout.write(f'Марка уже существует: {brand.name}')

# Создаем модели техники
models_data = [
    {'brand_name': 'Komatsu', 'name': 'PC200', 'year': 2026},
    {'brand_name': 'Komatsu', 'name': 'PC300', 'year': 2026},
    {'brand_name': 'Komatsu', 'name': 'PC450', 'year': 2026},
    {'brand_name': 'Caterpillar', 'name': '320', 'year': 2026},
    {'brand_name': 'Caterpillar', 'name': '336', 'year': 2026},
    {'brand_name': 'Volvo', 'name': 'EC250', 'year': 2026},
    {'brand_name': 'Volvo', 'name': 'EC380', 'year': 2026},
    {'brand_name': 'Liebherr', 'name': 'R 944', 'year': 2026},
    {'brand_name': 'Hitachi', 'name': 'ZX250', 'year26},
    {'brand_name': 'JCB', 'name': 'JS220', 'year': 2026},
]

for model_data in models_data:
    brand = EquipmentBrand.objects.get(name=model_data['brand_name'])
    model, created = EquipmentModel.objects.get_or_create(
        brand=brand,
        name=model_data['name'],
        defaults={'year': model_data['year']}
    )
    if created:
        self.stdout.write(f'Создана модель: {model}')
    else:
        self.stdout.write(f'Модель уже существует: {model}')

# Создаем навыки
skills_data = [
    {'name': 'Водитель-экскаваторщик', 'category': 'position'},
    {'name': 'Водитель-башенный кран', 'category': 'position'},
    {'name': 'Водитель-автокран', 'category': 'position'},
    {'name': 'Разряд 4', 'category': 'rank'},
    {'name': 'Разряд 5', 'category': 'rank'},
    {'name': 'Разряд 6', 'category': 'rank'},
    {'name': 'Работа с FMS-системами', 'category': 'skill'},
    {'name': 'Эксплуатация в зимних условиях', 'category': 'skill'},
    {'name': 'Работа на сложных грунтах', 'category': 'skill'},
]

for skill_data in skills_data:
    skill, created = Skill.objects.get_or_create(
        name=skill_data['name'],
        category=skill_data['category']
    )
    if created:
        self.stdout.write(f'Создан навык: {skill}')
    else:
        self.stdout.write(f'Навык уже существует: {skill}')

self.stdout.write(
    self.style.SUCCESS('Справочники успешно наполнены!')
)
'''

print("=== core/management/commands/populate_equipment.py ===")
#print(management_cmd_content)  # временно отключено


# 7. Заглушки для микросервисов
def generate_microservice_stubs():
#"""
#Генерирует заглушки для будущих микросервисов
#"""
    flask_service_stub = '''"""
Заглушка для микросервиса обработки видео на Flask
"""
from flask import Flask, request, jsonify
import boto3
from botocore.exceptions import ClientError
import os


app = Flask(__name__)

# Конфигурация для Yandex Object Storage
S3_CLIENT = boto3.client(
's3',
endpoint_url='https://storage.yandexcloud.net',
region_name='ru-central1',
aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)


@app.route('/process-video', methods=['POST'])
def process_video():
"""
Обработка видео: извлечение метаданных, генерация превью
"""
if 'video' not in request.files:
return jsonify({'error': 'No video file provided'}), 400

video_file = request.files['video']

# TODO: Логика обработки видео
# - Извлечение метаданных
# - Генерация превью
# - Проверка на безопасность
# - Загрузка в S3

result = {
'status': 'processed',
'filename': video_file.filename,
'size': len(video_file.read()),
'metadata_extracted': True
}

return jsonify(result), 200


@app.route('/health', methods=['GET'])
def health_check():
"""Health check endpoint"""
return jsonify({'status': 'healthy'}), 200


if __name__ == '__main__':
app.run(host='0.0.0.0', port=5000, debug=os.getenv('DEBUG', False))
'''

fastapi_service_stub = '''"""
Заглушка для микросервиса уведомлений на FastAPI
"""
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import httpx
import asyncio
import os


app = FastAPI(title="Notifications Service")


class NotificationRequest(BaseModel):
user_id: int
message: str
notification_type: str  # sms, email, push, telegram


async def send_sms_notification(phone_number: str, message: str):
"""Отправка SMS уведомления"""
# TODO: Интеграция с провайдером SMS
print(f"Sending SMS to {phone_number}: {message}")


async def send_telegram_notification(chat_id: str, message: str):
"""Отправка уведомления в Telegram"""
# TODO: Интеграция с Telegram Bot API
print(f"Sending Telegram message to {chat_id}: {message}")


@app.post("/send-notification")
async def send_notification(notification: NotificationRequest, background_tasks: BackgroundTasks):
"""Отправка уведомления пользователю"""
# в реальности здесь будет логика выбора канала уведомления
# в зависимости от типа и предпочтений пользователя

if notification.notification_type == 'sms':
background_tasks.add_task(send_sms_notification, "PHONE_NUMBER", notification.message)
elif notification.notification_type == 'telegram':
background_tasks.add_task(send_telegram_notification, "CHAT_ID", notification.message)

return {"status": "notification_queued", "user_id": notification.user_id}


@app.get("/health")
async def health_check():
return {"status": "healthy"}
'''

print("=== Заглушка Flask сервиса обработки видео ===")
# временно отключеноprint(flask_service_stub) # временно отключено
print("\n=== Заглушка FastAPI сервиса уведомлений ===")
print(fastapi_service_stub)


# Запуск генерации
if __name__ == "__main__":
    print("=== ГЕНЕРАЦИЯ КОДА ДЛЯ ПРОЕКТА 'НА ГУСЯНКЕ' ===\n")
    
    generate_project_structure()
    print("\n" + "="*50 + "\n")
    
    generate_models_code()
    print("\n" + "="*50 + "\n")
    
    generate_api_views()
    print("\n" + "="*50 + "\n")
    
    generate_settings()
    print("\n" + "="*50 + "\n")
    
    generate_docker_config()
    print("\n" + "="*50 + "\n")
    
    generate_management_command()
    print("\n" + "="*50 + "\n")
    
    generate_microservice_stubs()