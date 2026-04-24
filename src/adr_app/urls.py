from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('predict/', views.predict_adr, name='predict'),
    path('profile/', views.profile, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('provider-dashboard/', views.provider_dashboard, name='provider_dashboard'),
    path('api/predict/', views.api_predict, name='api_predict'),
    path('api/drugs/', views.api_drugs, name='api_drugs'),
    path('api/interactions/', views.api_interactions, name='api_interactions'),
]