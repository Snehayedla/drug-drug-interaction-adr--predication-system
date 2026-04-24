from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from adr_app.models import Drug, ADRType, DrugADR, DrugInteraction, UserProfile
import random
import csv
import os

class Command(BaseCommand):
    help = 'Load sample data into the database'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Loading sample data...')
        
        # Load drugs from CSV
        sample_drugs = []
        csv_path = os.path.join('data', 'drugs.csv')
        if os.path.exists(csv_path):
            with open(csv_path, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    sample_drugs.append({
                        'drugbank_id': f"CID_{row['CID']}",
                        'name': f"Drug {row['CID']}",
                        'generic_name': f"Drug {row['CID']}",
                        'smiles': row['SMILES'],
                        'molecular_formula': '',
                        'molecular_weight': 0.0,
                        'description': 'Drug from PubChem database'
                    })
        else:
            # Fallback to hardcoded samples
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
            ]
        
        # Create ADR types
        adr_types = [
            {'name': 'Cardiovascular', 'code': 'CV', 'severity_level': 3},
            {'name': 'Neurological', 'code': 'NEURO', 'severity_level': 4},
            {'name': 'Gastrointestinal', 'code': 'GI', 'severity_level': 2},
            {'name': 'Hematological', 'code': 'HEMA', 'severity_level': 4},
            {'name': 'Hepatic', 'code': 'HEP', 'severity_level': 5},
        ]
        
        # Create drugs
        drug_objects = []
        for drug_data in sample_drugs:
            drug, created = Drug.objects.get_or_create(
                drugbank_id=drug_data['drugbank_id'],
                defaults=drug_data
            )
            drug_objects.append(drug)
            self.stdout.write(self.style.SUCCESS(f'Created drug: {drug.name}'))
        
        # Create ADR types
        adr_type_objects = []
        for adr_data in adr_types:
            adr_type, created = ADRType.objects.get_or_create(
                code=adr_data['code'],
                defaults=adr_data
            )
            adr_type_objects.append(adr_type)
            self.stdout.write(self.style.SUCCESS(f'Created ADR type: {adr_type.name}'))
        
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
        
        self.stdout.write(self.style.SUCCESS('Created drug-ADR associations'))
        
        # Create drug interactions
        interaction_types = ['synergistic', 'antagonistic', 'additive', 'potentiating']
        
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
                    self.stdout.write(self.style.SUCCESS(f'Created interaction: {drug_objects[i].name} + {drug_objects[j].name}'))
        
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
            self.stdout.write(self.style.SUCCESS('Created demo user: demo/demo123'))
        
        self.stdout.write(self.style.SUCCESS('\nSample data loaded successfully!'))
        self.stdout.write(self.style.SUCCESS('\nAccess the system at: http://localhost:8000'))
        self.stdout.write(self.style.SUCCESS('Admin interface: http://localhost:8000/admin'))
        self.stdout.write(self.style.SUCCESS('Demo credentials: demo/demo123'))