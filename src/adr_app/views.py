from django.db import models
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import numpy as np
import pandas as pd
from .models import Drug, ADRType, DrugADR, DrugInteraction, PredictionRequest, UserProfile
from .utils import predictor as predictor_module
import logging

logger = logging.getLogger(__name__)

predictor = None

def get_predictor():
    global predictor
    if predictor is None:
        predictor = predictor_module.ADRPredictor()
    return predictor

def home(request):
    """Home page view"""
    return render(request, 'home.html')

def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create user profile
            UserProfile.objects.create(user=user)
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

def user_login(request):
    """User login view"""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                # Redirect based on user role
                profile, created = UserProfile.objects.get_or_create(user=user)
                if profile.is_service_provider():
                    return redirect('provider_dashboard')
                else:
                    return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

@login_required
def user_logout(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')

@login_required
def profile(request):
    """User profile view"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    predictions = PredictionRequest.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    context = {
        'profile': profile,
        'predictions': predictions,
    }
    return render(request, 'profile.html', context)

@login_required
def dashboard(request):
    """Dashboard view for authenticated users"""
    # Get user role
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Get statistics
    total_drugs = Drug.objects.count()
    total_adrs = ADRType.objects.count()
    total_interactions = DrugInteraction.objects.count()
    user_predictions = PredictionRequest.objects.filter(user=request.user).count()
    
    # Get recent predictions
    recent_predictions = PredictionRequest.objects.filter(user=request.user).order_by('-created_at')[:5]
    
    context = {
        'profile': profile,
        'total_drugs': total_drugs,
        'total_adrs': total_adrs,
        'total_interactions': total_interactions,
        'user_predictions': user_predictions,
        'recent_predictions': recent_predictions,
    }
    
    return render(request, 'dashboard.html', context)

@login_required
def provider_dashboard(request):
    """Dashboard view for service providers (doctors, pharmacists, etc.)"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Check if user is a service provider
    if not profile.is_service_provider():
        messages.error(request, 'Access denied. This page is for service providers only.')
        return redirect('dashboard')
    
    # Get system-wide statistics
    total_drugs = Drug.objects.count()
    total_adrs = ADRType.objects.count()
    total_interactions = DrugInteraction.objects.count()
    total_users = UserProfile.objects.count()
    total_predictions = PredictionRequest.objects.count()
    
    # Get recent predictions from all users
    recent_predictions = PredictionRequest.objects.all().order_by('-created_at')[:10]
    
    # Get high-risk predictions
    high_risk_predictions = PredictionRequest.objects.filter(risk_score__gte=0.7).order_by('-created_at')[:5]
    
    context = {
        'profile': profile,
        'total_drugs': total_drugs,
        'total_adrs': total_adrs,
        'total_interactions': total_interactions,
        'total_users': total_users,
        'total_predictions': total_predictions,
        'recent_predictions': recent_predictions,
        'high_risk_predictions': high_risk_predictions,
    }
    
    return render(request, 'provider_dashboard.html', context)

def predict_adr(request):
    """Main prediction view"""
    if request.method == 'POST':
        try:
            # Get drug inputs
            drug_input = request.POST.get('drugs', '')
            drug_list = [d.strip() for d in drug_input.split(',') if d.strip()]
            
            if not drug_list:
                messages.error(request, 'Please enter at least one drug.')
                return render(request, 'predict.html')
            
            # Get enhanced factors
            factors = {}
            
            # Age
            age = request.POST.get('age')
            if age and age.isdigit():
                factors['age'] = int(age)
            
            # Gender
            gender = request.POST.get('gender')
            if gender:
                factors['gender'] = gender
            
            # Dosages
            dosages = {}
            for i, drug in enumerate(drug_list):
                dosage_key = f'dosage_{i}'
                dosage = request.POST.get(dosage_key)
                if dosage and dosage.isdigit():
                    dosages[drug] = int(dosage)
            if dosages:
                factors['dosages'] = dosages
            
            # Primary diagnosis
            diagnosis = request.POST.get('primary_diagnosis')
            if diagnosis:
                factors['primary_diagnosis'] = diagnosis
            
            # Concurrent medications
            concurrent_meds = request.POST.get('concurrent_medications', '')
            if concurrent_meds:
                factors['concurrent_medications'] = [m.strip() for m in concurrent_meds.split(',') if m.strip()]
            
            # Weight
            weight = request.POST.get('weight')
            if weight and weight.replace('.', '', 1).isdigit():
                factors['weight'] = float(weight)
            
            # Make prediction with factors
            prediction_result = get_predictor().predict(drug_list, factors)
            
            # Save prediction if user is logged in
            if request.user.is_authenticated:
                prediction = PredictionRequest.objects.create(
                    user=request.user,
                    drug_names=drug_list,
                    prediction_result=prediction_result,
                    risk_score=prediction_result.get('overall_risk', 0.0),
                    top_adrs=prediction_result.get('top_adrs', []),
                    patient_age=factors.get('age'),
                    patient_gender=factors.get('gender'),
                    drug_dosages=factors.get('dosages', {}),
                    primary_diagnosis=factors.get('primary_diagnosis', ''),
                    concurrent_medications=factors.get('concurrent_medications', []),
                    weight=factors.get('weight')
                )
            
            context = {
                'drugs': drug_list,
                'prediction': prediction_result,
                'prediction_id': prediction.id if request.user.is_authenticated else None,
                'factors': factors
            }
            
            return render(request, 'prediction_result.html', context)
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            messages.error(request, f'Prediction failed: {str(e)}')
    
    # GET request - show prediction form
    # Get sample drugs for autocomplete
    sample_drugs = Drug.objects.all()[:20]
    
    # Check if user is service provider
    is_service_provider = False
    if request.user.is_authenticated:
        try:
            profile = UserProfile.objects.get(user=request.user)
            is_service_provider = profile.is_service_provider()
        except UserProfile.DoesNotExist:
            pass
    
    return render(request, 'predict.html', {
        'sample_drugs': sample_drugs,
        'is_service_provider': is_service_provider
    })

@csrf_exempt
def api_predict(request):
    """API endpoint for predictions"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            drugs = data.get('drugs', [])
            
            if not drugs:
                return JsonResponse({'error': 'No drugs provided'}, status=400)
            
            # Make prediction
            result = get_predictor().predict(drugs)
            
            return JsonResponse({
                'success': True,
                'prediction': result
            })
            
        except Exception as e:
            logger.error(f"API prediction error: {str(e)}")
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def api_drugs(request):
    """API endpoint to get drug list"""
    query = request.GET.get('q', '')
    limit = int(request.GET.get('limit', 20))
    
    drugs = Drug.objects.filter(name__icontains=query)[:limit]
    
    drug_list = [{
        'id': drug.id,
        'name': drug.name,
        'drugbank_id': drug.drugbank_id,
        'generic_name': drug.generic_name
    } for drug in drugs]
    
    return JsonResponse({'drugs': drug_list})

def api_interactions(request):
    """API endpoint to get drug interactions"""
    drug_id = request.GET.get('drug_id')
    
    if not drug_id:
        return JsonResponse({'error': 'drug_id parameter required'}, status=400)
    
    try:
        drug = Drug.objects.get(id=drug_id)
        
        # Get interactions where this drug is involved
        interactions = DrugInteraction.objects.filter(
            models.Q(drug1=drug) | models.Q(drug2=drug)
        ).select_related('drug1', 'drug2')
        
        interaction_list = []
        for interaction in interactions:
            other_drug = interaction.drug2 if interaction.drug1 == drug else interaction.drug1
            interaction_list.append({
                'drug_name': other_drug.name,
                'interaction_type': interaction.interaction_type,
                'severity_score': interaction.severity_score,
                'description': interaction.description
            })
        
        return JsonResponse({
            'drug': drug.name,
            'interactions': interaction_list
        })
        
    except Drug.DoesNotExist:
        return JsonResponse({'error': 'Drug not found'}, status=404)