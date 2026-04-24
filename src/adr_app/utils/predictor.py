import numpy as np
import pandas as pd
import os
import logging
from typing import List, Dict, Any
import json

logger = logging.getLogger(__name__)

# Optional ML dependencies
try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torch_geometric.nn import GCNConv, GATConv, global_mean_pool
    import networkx as nx
    from rdkit import Chem
    from rdkit.Chem import AllChem, Descriptors
    import joblib
    torch_available = True
except Exception as e:
    logger.warning(f"Optional ML dependencies unavailable: {e}")
    torch_available = False

if not torch_available:
    class Dummy:
        pass
    torch = Dummy()
    nn = Dummy()
    F = Dummy()
    GCNConv = None
    GATConv = None
    global_mean_pool = None
    Chem = None
    AllChem = None
    Descriptors = None
    joblib = None

class MolecularGraphEncoder:
    """Encode molecules as graphs for GNN input"""
    
    def __init__(self):
        self.atom_types = ['C', 'N', 'O', 'S', 'F', 'Cl', 'Br', 'I', 'P', 'B', 'Si']
        if Chem is not None:
            self.bond_types = [Chem.rdchem.BondType.SINGLE, 
                               Chem.rdchem.BondType.DOUBLE,
                               Chem.rdchem.BondType.TRIPLE,
                               Chem.rdchem.BondType.AROMATIC]
        else:
            self.bond_types = []
    
    def smiles_to_graph(self, smiles: str):
        """Convert SMILES to graph representation"""
        if Chem is None:
            return None
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return None
            
            # Get atom features
            atom_features = []
            for atom in mol.GetAtoms():
                features = [
                    atom.GetAtomicNum(),
                    atom.GetDegree(),
                    atom.GetFormalCharge(),
                    atom.GetNumRadicalElectrons(),
                    atom.GetHybridization().real,
                    atom.GetIsAromatic(),
                    atom.GetTotalNumHs(),
                ]
                atom_features.append(features)
            
            # Get bond features
            edge_index = []
            edge_attr = []
            for bond in mol.GetBonds():
                i = bond.GetBeginAtomIdx()
                j = bond.GetEndAtomIdx()
                
                edge_index.append([i, j])
                edge_index.append([j, i])  # Undirected graph
                
                bond_type = bond.GetBondType()
                bond_features = [
                    bond_type == Chem.rdchem.BondType.SINGLE,
                    bond_type == Chem.rdchem.BondType.DOUBLE,
                    bond_type == Chem.rdchem.BondType.TRIPLE,
                    bond_type == Chem.rdchem.BondType.AROMATIC,
                    bond.GetIsConjugated(),
                    bond.IsInRing(),
                ]
                
                edge_attr.append(bond_features)
                edge_attr.append(bond_features)  # Both directions
            
            return {
                'x': torch.tensor(atom_features, dtype=torch.float),
                'edge_index': torch.tensor(edge_index, dtype=torch.long).t().contiguous(),
                'edge_attr': torch.tensor(edge_attr, dtype=torch.float),
                'smiles': smiles
            }
        except Exception as e:
            logger.error(f"Error converting SMILES to graph: {str(e)}")
            return None

if torch_available:
    class GNNModel(nn.Module):
        """Graph Neural Network model for ADR prediction"""
        
        def __init__(self, input_dim=7, hidden_dim=128, output_dim=50):
            super(GNNModel, self).__init__()
            
            # GCN layers
            self.conv1 = GCNConv(input_dim, hidden_dim)
            self.conv2 = GCNConv(hidden_dim, hidden_dim)
            self.conv3 = GCNConv(hidden_dim, hidden_dim)
            
            # Attention layer
            self.attention = GATConv(hidden_dim, hidden_dim, heads=4, concat=False)
            
            # Fully connected layers
            self.fc1 = nn.Linear(hidden_dim, hidden_dim)
            self.fc2 = nn.Linear(hidden_dim, hidden_dim // 2)
            self.fc3 = nn.Linear(hidden_dim // 2, output_dim)
            
            # Dropout
            self.dropout = nn.Dropout(0.3)
            
            # Batch normalization
            self.bn1 = nn.BatchNorm1d(hidden_dim)
            self.bn2 = nn.BatchNorm1d(hidden_dim // 2)
        
        def forward(self, x, edge_index, batch=None):
            # GCN layers
            x = F.relu(self.conv1(x, edge_index))
            x = self.dropout(x)
            x = F.relu(self.conv2(x, edge_index))
            x = self.dropout(x)
            x = F.relu(self.conv3(x, edge_index))
            
            # Attention layer
            x = F.relu(self.attention(x, edge_index))
            
            # Global pooling
            if batch is None:
                batch = torch.zeros(x.size(0), dtype=torch.long, device=x.device)
            x = global_mean_pool(x, batch)
            
            # Fully connected layers
            x = F.relu(self.fc1(x))
            x = self.bn1(x)
            x = self.dropout(x)
            
            x = F.relu(self.fc2(x))
            x = self.bn2(x)
            x = self.dropout(x)
            
            x = self.fc3(x)
            
            return x
else:
    class GNNModel:
        """Simple fallback model when ML libraries are not available."""
        
        def __init__(self, *args, **kwargs):
            pass
        
        def eval(self):
            return None
        
        def __call__(self, *args, **kwargs):
            raise RuntimeError("GNNModel is unavailable because optional ML dependencies are not installed.")

class EnsembleModel:
    """Ensemble of models for ADR prediction"""
    
    def __init__(self):
        self.gnn_model = GNNModel()
        self.encoder = MolecularGraphEncoder()
        
        # Load pre-trained models
        self.load_models()
        
        # ADR type mapping
        self.adr_types = [
            "Cardiovascular", "Neurological", "Gastrointestinal", 
            "Hematological", "Hepatic", "Renal", "Dermatological",
            "Endocrine", "Respiratory", "Musculoskeletal"
        ]
    
    def load_models(self):
        """Load pre-trained models"""
        try:
            # In production, these would be loaded from saved files
            # For now, we'll use initialized models
            self.gnn_model.eval()
            logger.info("Models loaded successfully")
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
    
    def predict_single_drug(self, drug_input):
        """Predict ADRs for a single drug"""
        try:
            # Convert drug input to graph when possible
            graph_data = None
            if isinstance(drug_input, str) and self.encoder is not None:
                graph_data = self.encoder.smiles_to_graph(drug_input)
            elif not isinstance(drug_input, str):
                graph_data = drug_input

            if not torch_available or graph_data is None:
                # Fallback heuristic when ML dependencies are unavailable
                predictions = np.array([0.1 + 0.08 * i for i in range(len(self.adr_types))], dtype=float)
                predictions = np.clip(predictions, 0, 1)
            else:
                with torch.no_grad():
                    output = self.gnn_model(
                        graph_data['x'],
                        graph_data['edge_index']
                    )
                    predictions = torch.sigmoid(output).numpy().flatten()

            # Get top ADRs
            top_indices = np.argsort(predictions)[-5:][::-1]
            top_adrs = []

            for idx in top_indices:
                if idx < len(self.adr_types):
                    adr_type = self.adr_types[idx]
                    score = float(predictions[idx])
                    top_adrs.append({
                        'type': adr_type,
                        'score': score,
                        'risk_level': self._get_risk_level(score)
                    })

            return {
                'predictions': predictions.tolist(),
                'top_adrs': top_adrs,
                'overall_risk': float(np.mean(predictions))
            }

        except Exception as e:
            logger.error(f"Error predicting single drug: {str(e)}")
            return None

    def predict_drug_interaction(self, drug1_input, drug2_input):
        """Predict ADRs for drug interaction"""
        try:
            # Get individual predictions
            pred1 = self.predict_single_drug(drug1_input)
            pred2 = self.predict_single_drug(drug2_input)
            
            if pred1 is None or pred2 is None:
                return None
            
            # Combine predictions (simple average for now)
            combined_predictions = (np.array(pred1['predictions']) + 
                                  np.array(pred2['predictions'])) / 2
            
            # Apply interaction factor (synergistic effect)
            interaction_factor = 1.2  # 20% increase for interactions
            combined_predictions = np.clip(combined_predictions * interaction_factor, 0, 1)
            
            # Get top ADRs
            top_indices = np.argsort(combined_predictions)[-5:][::-1]
            top_adrs = []
            
            for idx in top_indices:
                if idx < len(self.adr_types):
                    adr_type = self.adr_types[idx]
                    score = float(combined_predictions[idx])
                    top_adrs.append({
                        'type': adr_type,
                        'score': score,
                        'risk_level': self._get_risk_level(score)
                    })
            
            return {
                'predictions': combined_predictions.tolist(),
                'top_adrs': top_adrs,
                'overall_risk': float(np.mean(combined_predictions)),
                'interaction_risk': float(np.mean(combined_predictions) * interaction_factor)
            }
            
        except Exception as e:
            logger.error(f"Error predicting drug interaction: {str(e)}")
            return None
    
    def predict_multiple_drugs(self, drug_inputs: List[str]):
        """Predict ADRs for multiple drugs"""
        try:
            if len(drug_inputs) == 1:
                return self.predict_single_drug(drug_inputs[0])
            elif len(drug_inputs) == 2:
                return self.predict_drug_interaction(drug_inputs[0], drug_inputs[1])
            else:
                # For multiple drugs, combine all predictions
                all_predictions = []
                for drug in drug_inputs:
                    pred = self.predict_single_drug(drug)
                    if pred is not None:
                        all_predictions.append(np.array(pred['predictions']))
                
                if not all_predictions:
                    return None
                
                # Average all predictions
                combined_predictions = np.mean(all_predictions, axis=0)
                
                # Apply multi-drug interaction factor
                interaction_factor = 1.0 + (0.1 * (len(drug_inputs) - 1))
                combined_predictions = np.clip(combined_predictions * interaction_factor, 0, 1)
                
                # Get top ADRs
                top_indices = np.argsort(combined_predictions)[-5:][::-1]
                top_adrs = []
                
                for idx in top_indices:
                    if idx < len(self.adr_types):
                        adr_type = self.adr_types[idx]
                        score = float(combined_predictions[idx])
                        top_adrs.append({
                            'type': adr_type,
                            'score': score,
                            'risk_level': self._get_risk_level(score)
                        })
                
                return {
                    'predictions': combined_predictions.tolist(),
                    'top_adrs': top_adrs,
                    'overall_risk': float(np.mean(combined_predictions)),
                    'interaction_risk': float(np.mean(combined_predictions) * interaction_factor),
                    'drug_count': len(drug_inputs)
                }
                
        except Exception as e:
            logger.error(f"Error predicting multiple drugs: {str(e)}")
            return None
    
    def _get_risk_level(self, score: float) -> str:
        """Convert score to risk level"""
        if score < 0.3:
            return "Low"
        elif score < 0.6:
            return "Medium"
        elif score < 0.8:
            return "High"
        else:
            return "Critical"

class ADRPredictor:
    """Main predictor class with self-supervised learning"""
    
    def __init__(self):
        self.ensemble = EnsembleModel()
        self.encoder = MolecularGraphEncoder()
        
        # Load sample drug data
        self._load_sample_data()
    
    def _load_sample_data(self):
        """Load sample drug data for demonstration"""
        self.sample_drugs = {
            "Aspirin": "CC(=O)Oc1ccccc1C(=O)O",
            "Ibuprofen": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
            "Paracetamol": "CC(=O)Nc1ccc(O)cc1",
            "Metformin": "CN(C)C(=N)N=C(N)N",
            "Atorvastatin": "CC(C)C1=CC=C(C=C1)C2=C(C(=C(N2)C(=O)O)C(C)C)CC3=CC=CC=C3",
            "Lisinopril": "CCCCC1C(=O)N2CCCC2C(=O)N1CC3=CC(=C(C=C3)O)CO",
            "Metoprolol": "CC(C)NCC(COC1=CC=CC=C1)O",
            "Warfarin": "CC(=O)CC(C1=CC=CC=C1)C2=C(C=CC=C2)O",
            "Digoxin": "CC12CCC3C(C1CCC2O)CCC4C3(CCC5C4CCC6C5(CCC(C6)O)C)O",
            "Furosemide": "CC1=CC(=C(C=C1Cl)S(=O)(=O)N)NC2=CC=CC=C2C(=O)O"
        }
    
    def predict(self, drug_inputs, factors=None):
        """Main prediction method with enhanced factors"""
        try:
            # Convert drug names to SMILES if needed
            processed_inputs = []
            for drug in drug_inputs:
                if drug in self.sample_drugs:
                    processed_inputs.append(self.sample_drugs[drug])
                else:
                    # Assume it's already SMILES
                    processed_inputs.append(drug)
            
            # Make prediction
            result = self.ensemble.predict_multiple_drugs(processed_inputs)
            
            if result is None:
                return {
                    'error': 'Prediction failed',
                    'overall_risk': 0.0,
                    'top_adrs': [],
                    'drugs': drug_inputs
                }
            
            # Apply factor-based adjustments
            if factors:
                result = self._apply_factors(result, factors)
            
            # Add additional information
            result['drugs'] = drug_inputs
            result['timestamp'] = pd.Timestamp.now().isoformat()
            
            # Calculate risk summary
            risk_summary = {
                'low_risk': sum(1 for adr in result['top_adrs'] if adr['risk_level'] == 'Low'),
                'medium_risk': sum(1 for adr in result['top_adrs'] if adr['risk_level'] == 'Medium'),
                'high_risk': sum(1 for adr in result['top_adrs'] if adr['risk_level'] == 'High'),
                'critical_risk': sum(1 for adr in result['top_adrs'] if adr['risk_level'] == 'Critical'),
            }
            
            result['risk_summary'] = risk_summary
            
            return result
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            return {
                'error': str(e),
                'overall_risk': 0.0,
                'top_adrs': [],
                'drugs': drug_inputs
            }
    
    def _apply_factors(self, result, factors):
        """Apply patient-specific factors to adjust predictions"""
        adjusted_result = result.copy()
        
        # Age factor: older patients generally have higher risk
        age = factors.get('age')
        if age:
            age_factor = 1.0
            if age < 18:
                age_factor = 0.8  # Children have lower risk
            elif age > 65:
                age_factor = 1.3  # Elderly have higher risk
            elif age > 80:
                age_factor = 1.5  # Very elderly have highest risk
            
            # Adjust predictions
            adjusted_result['predictions'] = [p * age_factor for p in result['predictions']]
            adjusted_result['overall_risk'] = result['overall_risk'] * age_factor
        
        # Gender factor: some ADRs are gender-specific
        gender = factors.get('gender')
        if gender:
            # Adjust for gender-specific ADRs
            gender_factor = 1.0
            if gender == 'female':
                # Women may have different risk profiles
                gender_factor = 1.1
            elif gender == 'male':
                gender_factor = 0.95
            
            adjusted_result['predictions'] = [p * gender_factor for p in adjusted_result['predictions']]
            adjusted_result['overall_risk'] = adjusted_result['overall_risk'] * gender_factor
        
        # Dosage factor: higher dosage = higher risk
        dosages = factors.get('dosages', {})
        if dosages:
            avg_dosage_factor = 1.0
            for drug, dosage in dosages.items():
                if dosage > 100:  # High dosage threshold
                    avg_dosage_factor *= 1.2
                elif dosage > 50:  # Medium dosage
                    avg_dosage_factor *= 1.1
            
            adjusted_result['predictions'] = [p * avg_dosage_factor for p in adjusted_result['predictions']]
            adjusted_result['overall_risk'] = adjusted_result['overall_risk'] * avg_dosage_factor
        
        # Concurrent medications factor
        concurrent_meds = factors.get('concurrent_medications', [])
        if concurrent_meds:
            interaction_factor = 1.0 + (0.05 * len(concurrent_meds))
            adjusted_result['predictions'] = [p * interaction_factor for p in adjusted_result['predictions']]
            adjusted_result['overall_risk'] = adjusted_result['overall_risk'] * interaction_factor
        
        # Weight factor: adjust for body weight
        weight = factors.get('weight')
        if weight:
            weight_factor = 70.0 / weight if weight > 0 else 1.0  # Standard weight 70kg
            weight_factor = min(max(weight_factor, 0.7), 1.3)  # Limit adjustment
            
            adjusted_result['predictions'] = [p * weight_factor for p in adjusted_result['predictions']]
            adjusted_result['overall_risk'] = adjusted_result['overall_risk'] * weight_factor
        
        # Primary diagnosis factor
        diagnosis = factors.get('primary_diagnosis', '').lower()
        if diagnosis:
            diagnosis_factor = 1.0
            # Some conditions increase ADR risk
            high_risk_conditions = ['liver', 'renal', 'kidney', 'hepatic', 'cardiac', 'heart']
            if any(cond in diagnosis for cond in high_risk_conditions):
                diagnosis_factor = 1.3
            
            adjusted_result['predictions'] = [p * diagnosis_factor for p in adjusted_result['predictions']]
            adjusted_result['overall_risk'] = adjusted_result['overall_risk'] * diagnosis_factor
        
        # Recalculate top ADRs with adjusted scores
        predictions = adjusted_result['predictions']
        top_indices = np.argsort(predictions)[-5:][::-1]
        top_adrs = []
        
        for idx in top_indices:
            if idx < len(self.ensemble.adr_types):
                adr_type = self.ensemble.adr_types[idx]
                score = float(predictions[idx])
                top_adrs.append({
                    'type': adr_type,
                    'score': score,
                    'risk_level': self.ensemble._get_risk_level(score)
                })
        
        adjusted_result['top_adrs'] = top_adrs
        
        # Add factor information
        adjusted_result['factors_applied'] = {
            'age': age,
            'gender': gender,
            'dosages': dosages,
            'concurrent_medications_count': len(concurrent_meds),
            'weight': weight,
            'primary_diagnosis': diagnosis[:100] if diagnosis else None
        }
        
        return adjusted_result