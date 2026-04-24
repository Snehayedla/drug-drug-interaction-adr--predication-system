#!/usr/bin/env python
"""
Script to load sample data into the ADR Prediction System.
Run with: python manage.py shell < load_sample_data.py
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'adr_project.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from adr_app.models import Drug, ADRType, DrugADR, DrugInteraction, UserProfile
import random

def create_sample_data():
    """Create sample data for demonstration"""
    
    print("Creating sample data...")
    
    # Create sample drugs
    sample_drugs = [
        {
            'drugbank_id': 'DB00945',
            'name': 'Aspirin',
            'generic_name': 'Acetylsalicylic Acid',
            'smiles': 'CC(=O)Oc1ccccc1C(=O)O',
            'molecular_formula': 'C9H8O4',
            'molecular_weight': 180.16,
            'description': 'Nonsteroidal anti-inflammatory drug'
        },
        {
            'drugbank_id': 'DB01050',
            'name': 'Ibuprofen',
            'generic_name': 'Ibuprofen',
            'smiles': 'CC(C)CC1=CC=C(C=C1)C(C)C(=O)O',
            'molecular_formula': 'C13H18O2',
            'molecular_weight': 206.28,
            'description': 'Nonsteroidal anti-inflammatory drug'
        },
        {
            'drugbank_id': 'DB00316',
            'name': 'Paracetamol',
            'generic_name': 'Acetaminophen',
            'smiles': 'CC(=O)Nc1ccc(O)cc1',
            'molecular_formula': 'C8H9NO2',
            'molecular_weight': 151.16,
            'description': 'Analgesic and antipyretic'
        },
        {
            'drugbank_id': 'DB00331',
            'name': 'Metformin',
            'generic_name': 'Metformin',
            'smiles': 'CN(C)C(=N)N=C(N)N',
            'molecular_formula': 'C4H11N5',
            'molecular_weight': 129.16,
            'description': 'Antidiabetic medication'
        },
        {
            'drugbank_id': 'DB01076',
            'name': 'Atorvastatin',
            'generic_name': 'Atorvastatin Calcium',
            'smiles': 'CC(C)C1=CC=C(C=C1)C2=C(C(=C(N2)C(=O)O)C(C)C)CC3=CC=CC=C3',
            'molecular_formula': 'C33H35FN2O5',
            'molecular_weight': 558.64,
            'description': 'Statin medication'
        },
        {
            'drugbank_id': 'DB00722',
            'name': 'Lisinopril',
            'generic_name': 'Lisinopril',
            'smiles': 'CCCCC1C(=O)N2CCCC2C(=O)N1CC3=CC(=C(C=C3)O)CO',
            'molecular_formula': 'C21H31N3O5',
            'molecular_weight': 405.49,
            'description': 'ACE inhibitor'
        },
        {
            'drugbank_id': 'DB00264',
            'name': 'Metoprolol',
            'generic_name': 'Metoprolol Tartrate',
            'smiles': 'CC(C)NCC(COC1=CC=CC=C1)O',
            'molecular_formula': 'C15H25NO3',
            'molecular_weight': 267.36,
            'description': 'Beta blocker'
        },
        {
            'drugbank_id': 'DB00682',
            'name': 'Warfarin',
            'generic_name': 'Warfarin Sodium',
            'smiles': 'CC(=O)CC(C1=CC=CC=C1)C2=C(C=CC=C2)O',
            'molecular_formula': 'C19H16O4',
            'molecular_weight': 308.33,
            'description': 'Anticoagulant'
        },
        {
            'drugbank_id': 'DB00390',
            'name': 'Digoxin',
            'generic_name': 'Digoxin',
            'smiles': 'CC12CCC3C(C1CCC2O)CCC4C3(CCC5C4(CCC(C6)O)C)O',
            'molecular_formula': 'C41H64O14',
            'molecular_weight': 780.95,
            'description': 'Cardiac glycoside'
        },
        {
            'drugbank_id': 'DB00695',
            'name': 'Furosemide',
            'generic_name': 'Furosemide',
            'smiles': 'CC1=CC(=C(C=C1Cl)S(=O)(=O)N)NC2=CC=CC=C2C(=O)O',
            'molecular_formula': 'C12H11ClN2O5S',
            'molecular_weight': 330.74,
            'description': 'Loop diuretic'
        }
    ]
    
    # Create ADR types
    adr_types = [
        {'name': 'Cardiovascular', 'code': 'CV', 'severity_level': 3},
        {'name': 'Neurological', 'code': 'NEURO', 'severity_level': 4},
        {'name': 'Gastrointestinal', 'code': 'GI', 'severity_level': 2},
        {'name': 'Hematological', 'code': 'HEMA', 'severity_level': 4},
        {'name': 'Hepatic', 'code': 'HEP', 'severity_level': 5},
        {'name': 'Renal', 'code': 'RENAL', 'severity_level': 4},
        {'name': 'Dermatological', 'code': 'DERM', 'severity_level': 1},
        {'name': 'Endocrine', 'code': 'ENDO', 'severity_level': 3},
        {'name': 'Respiratory', 'code': 'RESP', 'severity_level': 3},
        {'name': 'Musculoskeletal', 'code': 'MSK', 'severity_level': 2}
    ]
    
    # Create drugs
    drug_objects = []
    for drug_data in sample_drugs:
        drug, created = Drug.objects.get_or_create(
            drugbank_id=drug_data['drugbank_id'],
            defaults=drug_data
        )
        drug_objects.append(drug)
        print(f"Created drug: {drug.name}")
    
    # Create ADR types
    adr_type_objects = []
    for adr_data in adr_types:
        adr_type, created = ADRType.objects.get_or_create(
            code=adr_data['code'],
            defaults=adr_data
        )
        adr_type_objects.append(adr_type)
        print(f"Created ADR type: {adr_type.name}")
    
    # Create drug-ADR associations
    for drug in drug_objects:
        for adr_type in adr_type_objects:
            # Random frequency and confidence
            frequency = random.uniform(0.01, 0.5)
            confidence = random.uniform(0.6, 0.95)
            evidence = random.randint(1, 100)
            
            drug_adr, created = DrugADR.objects.get_or_create(
                drug=drug,
                adr_type=adr_type,
                defaults={
                    'frequency': frequency,
                    'confidence_score': confidence,
                    'evidence_count': evidence
                }
            )
    
    print("Created drug-ADR associations")
    
    # Create drug interactions
    interaction_types = ['synergistic', 'antagonistic', 'additive', 'potentiating', 'inhibitory']
    
    for i in range(len(drug_objects)):
        for j in range(i+1, len(drug_objects)):
            if random.random() < 0.3:  # 30% chance of interaction
                interaction = DrugInteraction.objects.create(
                    drug1=drug_objects[i],
                    drug2=drug_objects[j],
                    interaction_type=random.choice(interaction_types),
                    severity_score=random.uniform(0.1, 0.9),
                    description=f"Interaction between {drug_objects[i].name} and {drug_objects[j].name}",
                    evidence_level=random.randint(1, 5)
                )
                print(f"Created interaction: {drug_objects[i].name} + {drug_objects[j].name}")
    
    # Create sample user if not exists
    if not User.objects.filter(username='demo').exists():
        user = User.objects.create_user(
            username='demo',
            email='demo@example.com',
            password='demo123'
        )
        UserProfile.objects.create(
            user=user,
            role='doctor',
            specialization='Cardiology',
            institution='Demo Hospital',
            phone='+1-555-123-4567'
        )
        print("Created demo user: demo/demo123")
    
    print("\nSample data loaded successfully!")
    print("\nAccess the system at: http://localhost:8000")
    print("Admin interface: http://localhost:8000/admin")
    print("Demo credentials: demo/demo123")

if __name__ == '__main__':
    create_sample_data()