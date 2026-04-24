"""
Tests for ADR Prediction System models
"""

from django.test import TestCase
from django.contrib.auth.models import User
from adr_app.models import Drug, ADRType, DrugADR, DrugInteraction, PredictionRequest, UserProfile
import json

class DrugModelTest(TestCase):
    """Test Drug model"""
    
    def setUp(self):
        self.drug = Drug.objects.create(
            drugbank_id='DB00945',
            name='Aspirin',
            generic_name='Acetylsalicylic Acid',
            smiles='CC(=O)Oc1ccccc1C(=O)O',
            molecular_formula='C9H8O4',
            molecular_weight=180.16
        )
    
    def test_drug_creation(self):
        """Test drug creation"""
        self.assertEqual(self.drug.name, 'Aspirin')
        self.assertEqual(self.drug.drugbank_id, 'DB00945')
        self.assertEqual(self.drug.molecular_weight, 180.16)
    
    def test_drug_str_representation(self):
        """Test string representation"""
        self.assertEqual(str(self.drug), 'Aspirin (DB00945)')

class ADRTypeModelTest(TestCase):
    """Test ADRType model"""
    
    def setUp(self):
        self.adr_type = ADRType.objects.create(
            name='Cardiovascular',
            code='CV',
            severity_level=3
        )
    
    def test_adr_type_creation(self):
        """Test ADR type creation"""
        self.assertEqual(self.adr_type.name, 'Cardiovascular')
        self.assertEqual(self.adr_type.code, 'CV')
        self.assertEqual(self.adr_type.severity_level, 3)
    
    def test_adr_type_str_representation(self):
        """Test string representation"""
        self.assertEqual(str(self.adr_type), 'Cardiovascular (CV)')

class DrugADRModelTest(TestCase):
    """Test DrugADR model"""
    
    def setUp(self):
        self.drug = Drug.objects.create(
            drugbank_id='DB00945',
            name='Aspirin',
            smiles='CC(=O)Oc1ccccc1C(=O)O'
        )
        
        self.adr_type = ADRType.objects.create(
            name='Gastrointestinal',
            code='GI',
            severity_level=2
        )
        
        self.drug_adr = DrugADR.objects.create(
            drug=self.drug,
            adr_type=self.adr_type,
            frequency=0.15,
            confidence_score=0.85,
            evidence_count=50
        )
    
    def test_drug_adr_creation(self):
        """Test drug-ADR association creation"""
        self.assertEqual(self.drug_adr.drug, self.drug)
        self.assertEqual(self.drug_adr.adr_type, self.adr_type)
        self.assertEqual(self.drug_adr.frequency, 0.15)
        self.assertEqual(self.drug_adr.confidence_score, 0.85)
        self.assertEqual(self.drug_adr.evidence_count, 50)
    
    def test_drug_adr_str_representation(self):
        """Test string representation"""
        expected_str = f'Aspirin -> Gastrointestinal (0.85)'
        self.assertEqual(str(self.drug_adr), expected_str)

class DrugInteractionModelTest(TestCase):
    """Test DrugInteraction model"""
    
    def setUp(self):
        self.drug1 = Drug.objects.create(
            drugbank_id='DB00945',
            name='Aspirin',
            smiles='CC(=O)Oc1ccccc1C(=O)O'
        )
        
        self.drug2 = Drug.objects.create(
            drugbank_id='DB01050',
            name='Ibuprofen',
            smiles='CC(C)CC1=CC=C(C=C1)C(C)C(=O)O'
        )
        
        self.interaction = DrugInteraction.objects.create(
            drug1=self.drug1,
            drug2=self.drug2,
            interaction_type='synergistic',
            severity_score=0.7,
            description='Increased risk of gastrointestinal bleeding',
            evidence_level=3
        )
    
    def test_interaction_creation(self):
        """Test drug interaction creation"""
        self.assertEqual(self.interaction.drug1, self.drug1)
        self.assertEqual(self.interaction.drug2, self.drug2)
        self.assertEqual(self.interaction.interaction_type, 'synergistic')
        self.assertEqual(self.interaction.severity_score, 0.7)
        self.assertEqual(self.interaction.evidence_level, 3)
    
    def test_interaction_str_representation(self):
        """Test string representation"""
        expected_str = 'Aspirin + Ibuprofen -> synergistic'
        self.assertEqual(str(self.interaction), expected_str)

class PredictionRequestModelTest(TestCase):
    """Test PredictionRequest model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.prediction = PredictionRequest.objects.create(
            user=self.user,
            drug_names=['Aspirin', 'Ibuprofen'],
            prediction_result={'overall_risk': 0.65, 'top_adrs': []},
            risk_score=0.65
        )
    
    def test_prediction_creation(self):
        """Test prediction request creation"""
        self.assertEqual(self.prediction.user, self.user)
        self.assertEqual(self.prediction.drug_names, ['Aspirin', 'Ibuprofen'])
        self.assertEqual(self.prediction.risk_score, 0.65)
        self.assertIsNotNone(self.prediction.id)
    
    def test_prediction_str_representation(self):
        """Test string representation"""
        expected_str = f'Prediction {self.prediction.id} - Risk: 0.65'
        self.assertEqual(str(self.prediction), expected_str)

class UserProfileModelTest(TestCase):
    """Test UserProfile model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='doctoruser',
            password='doctorpass123'
        )
        
        self.profile = UserProfile.objects.create(
            user=self.user,
            role='doctor',
            specialization='Cardiology',
            institution='Test Hospital',
            phone='+1-555-123-4567'
        )
    
    def test_profile_creation(self):
        """Test user profile creation"""
        self.assertEqual(self.profile.user, self.user)
        self.assertEqual(self.profile.role, 'doctor')
        self.assertEqual(self.profile.specialization, 'Cardiology')
        self.assertEqual(self.profile.institution, 'Test Hospital')
    
    def test_profile_str_representation(self):
        """Test string representation"""
        self.assertEqual(str(self.profile), 'doctoruser - doctor')

class ModelRelationshipsTest(TestCase):
    """Test model relationships"""
    
    def setUp(self):
        # Create test data
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.drug1 = Drug.objects.create(
            drugbank_id='DB00945',
            name='Aspirin',
            smiles='CC(=O)Oc1ccccc1C(=O)O'
        )
        
        self.drug2 = Drug.objects.create(
            drugbank_id='DB01050',
            name='Ibuprofen',
            smiles='CC(C)CC1=CC=C(C=C1)C(C)C(=O)O'
        )
        
        self.adr_type = ADRType.objects.create(
            name='Gastrointestinal',
            code='GI',
            severity_level=2
        )
    
    def test_drug_adr_relationship(self):
        """Test drug-ADR relationship"""
        drug_adr = DrugADR.objects.create(
            drug=self.drug1,
            adr_type=self.adr_type,
            frequency=0.2,
            confidence_score=0.9
        )
        
        # Test forward relationship
        self.assertEqual(drug_adr.drug, self.drug1)
        self.assertEqual(drug_adr.adr_type, self.adr_type)
        
        # Test reverse relationship
        self.assertIn(drug_adr, self.drug1.adrs.all())
    
    def test_drug_interaction_relationship(self):
        """Test drug interaction relationship"""
        interaction = DrugInteraction.objects.create(
            drug1=self.drug1,
            drug2=self.drug2,
            interaction_type='synergistic',
            severity_score=0.8
        )
        
        # Test relationships
        self.assertEqual(interaction.drug1, self.drug1)
        self.assertEqual(interaction.drug2, self.drug2)
        
        # Test reverse relationships
        self.assertIn(interaction, self.drug1.interactions_as_drug1.all())
        self.assertIn(interaction, self.drug2.interactions_as_drug2.all())
    
    def test_prediction_user_relationship(self):
        """Test prediction-user relationship"""
        prediction = PredictionRequest.objects.create(
            user=self.user,
            drug_names=['Aspirin'],
            risk_score=0.5
        )
        
        self.assertEqual(prediction.user, self.user)
        self.assertIn(prediction, PredictionRequest.objects.filter(user=self.user))

class ModelValidationTest(TestCase):
    """Test model validation and constraints"""
    
    def test_unique_drug_drugbank_id(self):
        """Test unique constraint on drugbank_id"""
        Drug.objects.create(
            drugbank_id='DB00945',
            name='Aspirin',
            smiles='CC(=O)Oc1ccccc1C(=O)O'
        )
        
        # Try to create another drug with same drugbank_id
        with self.assertRaises(Exception):
            Drug.objects.create(
                drugbank_id='DB00945',
                name='Another Aspirin',
                smiles='CC(=O)Oc1ccccc1C(=O)O'
            )
    
    def test_unique_drug_adr_pair(self):
        """Test unique constraint on drug-ADR pair"""
        drug = Drug.objects.create(
            drugbank_id='DB00945',
            name='Aspirin',
            smiles='CC(=O)Oc1ccccc1C(=O)O'
        )
        
        adr_type = ADRType.objects.create(
            name='Gastrointestinal',
            code='GI',
            severity_level=2
        )
        
        # Create first association
        DrugADR.objects.create(
            drug=drug,
            adr_type=adr_type,
            frequency=0.2
        )
        
        # Try to create duplicate association
        with self.assertRaises(Exception):
            DrugADR.objects.create(
                drug=drug,
                adr_type=adr_type,
                frequency=0.3
            )
    
    def test_unique_drug_interaction_pair(self):
        """Test unique constraint on drug interaction pair"""
        drug1 = Drug.objects.create(
            drugbank_id='DB00945',
            name='Aspirin',
            smiles='CC(=O)Oc1ccccc1C(=O)O'
        )
        
        drug2 = Drug.objects.create(
            drugbank_id='DB01050',
            name='Ibuprofen',
            smiles='CC(C)CC1=CC=C(C=C1)C(C)C(=O)O'
        )
        
        # Create first interaction
        DrugInteraction.objects.create(
            drug1=drug1,
            drug2=drug2,
            interaction_type='synergistic',
            severity_score=0.7
        )
        
        # Try to create duplicate interaction
        with self.assertRaises(Exception):
            DrugInteraction.objects.create(
                drug1=drug1,
                drug2=drug2,
                interaction_type='antagonistic',
                severity_score=0.5
            )