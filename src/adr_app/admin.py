from django.contrib import admin
from .models import Drug, ADRType, DrugADR, DrugInteraction, PredictionRequest, UserProfile

@admin.register(Drug)
class DrugAdmin(admin.ModelAdmin):
    list_display = ('name', 'drugbank_id', 'generic_name', 'molecular_weight', 'created_at')
    search_fields = ('name', 'drugbank_id', 'generic_name')
    list_filter = ('created_at',)
    ordering = ('name',)

@admin.register(ADRType)
class ADRTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'severity_level')
    search_fields = ('name', 'code')
    list_filter = ('severity_level',)

@admin.register(DrugADR)
class DrugADRAdmin(admin.ModelAdmin):
    list_display = ('drug', 'adr_type', 'frequency', 'confidence_score', 'evidence_count')
    search_fields = ('drug__name', 'adr_type__name')
    list_filter = ('adr_type',)
    raw_id_fields = ('drug', 'adr_type')

@admin.register(DrugInteraction)
class DrugInteractionAdmin(admin.ModelAdmin):
    list_display = ('drug1', 'drug2', 'interaction_type', 'severity_score', 'evidence_level')
    search_fields = ('drug1__name', 'drug2__name', 'interaction_type')
    list_filter = ('interaction_type', 'evidence_level')
    raw_id_fields = ('drug1', 'drug2')

@admin.register(PredictionRequest)
class PredictionRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'risk_score', 'created_at')
    search_fields = ('user__username', 'drug_names')
    list_filter = ('created_at', 'risk_score')
    readonly_fields = ('id', 'created_at')
    date_hierarchy = 'created_at'

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'specialization', 'institution')
    search_fields = ('user__username', 'specialization', 'institution')
    list_filter = ('role',)
    raw_id_fields = ('user',)