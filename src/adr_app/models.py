from django.db import models
from django.contrib.auth.models import User
import uuid


class Drug(models.Model):
    """Drug model representing pharmaceutical compounds"""
    drugbank_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200, blank=True)
    smiles = models.TextField(blank=True)  # SMILES representation
    molecular_formula = models.CharField(max_length=100, blank=True)
    molecular_weight = models.FloatField(null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.drugbank_id})"


class ADRType(models.Model):
    """Adverse Drug Reaction Type classification"""
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    severity_level = models.IntegerField(default=1)  # 1-5 scale
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class DrugADR(models.Model):
    """Association between drugs and ADR types"""
    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, related_name='adrs')
    adr_type = models.ForeignKey(ADRType, on_delete=models.CASCADE)
    frequency = models.FloatField(default=0.0)  # Frequency of occurrence
    confidence_score = models.FloatField(default=0.0)  # Model confidence
    evidence_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('drug', 'adr_type')
    
    def __str__(self):
        return f"{self.drug.name} -> {self.adr_type.name} ({self.confidence_score:.2f})"


class DrugInteraction(models.Model):
    """Drug-Drug Interaction model"""
    drug1 = models.ForeignKey(Drug, on_delete=models.CASCADE, related_name='interactions_as_drug1')
    drug2 = models.ForeignKey(Drug, on_delete=models.CASCADE, related_name='interactions_as_drug2')
    interaction_type = models.CharField(max_length=100)  # e.g., 'synergistic', 'antagonistic', 'additive'
    severity_score = models.FloatField(default=0.0)
    description = models.TextField(blank=True)
    evidence_level = models.IntegerField(default=1)  # 1-5 scale
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('drug1', 'drug2')
    
    def __str__(self):
        return f"{self.drug1.name} + {self.drug2.name} -> {self.interaction_type}"


class PredictionRequest(models.Model):
    """Store prediction requests from users"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    drug_names = models.JSONField()  # List of drug names/SMILES
    prediction_result = models.JSONField(null=True, blank=True)  # Full prediction results
    risk_score = models.FloatField(default=0.0)
    top_adrs = models.JSONField(null=True, blank=True)  # Top predicted ADRs
    
    # Enhanced prediction factors
    patient_age = models.IntegerField(null=True, blank=True)
    patient_gender = models.CharField(max_length=10, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], blank=True)
    drug_dosages = models.JSONField(default=dict, blank=True)  # {drug_name: dosage}
    primary_diagnosis = models.TextField(blank=True)
    concurrent_medications = models.JSONField(default=list, blank=True)
    weight = models.FloatField(null=True, blank=True)  # in kg
    height = models.FloatField(null=True, blank=True)  # in cm
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Prediction {self.id} - Risk: {self.risk_score:.2f}"
    
    def get_factors_summary(self):
        """Get summary of prediction factors"""
        factors = []
        if self.patient_age:
            factors.append(f"Age: {self.patient_age}")
        if self.patient_gender:
            factors.append(f"Gender: {self.patient_gender}")
        if self.drug_dosages:
            factors.append(f"Dosages: {len(self.drug_dosages)} drugs")
        if self.primary_diagnosis:
            factors.append(f"Diagnosis: {self.primary_diagnosis[:50]}...")
        if self.concurrent_medications:
            factors.append(f"Concurrent meds: {len(self.concurrent_medications)}")
        return factors


class UserProfile(models.Model):
    """Extended user profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, choices=[
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('pharmacist', 'Pharmacist'),
        ('researcher', 'Researcher'),
        ('admin', 'Administrator')
    ], default='patient')
    specialization = models.CharField(max_length=200, blank=True)
    institution = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    
    # Patient-specific fields
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], blank=True)
    weight = models.FloatField(null=True, blank=True)  # in kg
    height = models.FloatField(null=True, blank=True)  # in cm
    
    # Medical history
    primary_diagnosis = models.TextField(blank=True)
    medical_history = models.JSONField(default=dict, blank=True)
    allergies = models.TextField(blank=True)
    current_medications = models.JSONField(default=list, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.role}"
    
    def is_service_provider(self):
        return self.role in ['doctor', 'pharmacist', 'researcher', 'admin']