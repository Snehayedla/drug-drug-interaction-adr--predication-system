# ADR Prediction System

Detecting Side Effects of Adverse Drug Reactions Through Drug-Drug Interactions Using Graph Neural Networks and Self-Supervised Learning

## Overview

This system leverages advanced machine learning techniques, particularly Graph Neural Networks (GNNs) and self-supervised learning, to predict Adverse Drug Reactions (ADRs) resulting from drug-drug interactions. The system provides a user-friendly web interface for healthcare professionals, researchers, and patients to assess potential risks associated with drug combinations.

## Features

### Core Features
- **Molecular Graph Representation**: Converts drug molecules into graph structures for GNN analysis
- **Self-Supervised Pre-training**: Learns molecular representations without labeled data
- **Ensemble Learning**: Combines GCN and Spectral Graph Convolution models
- **Real-time Risk Prediction**: Instant ADR risk assessment for drug combinations
- **Multi-source Data Integration**: Integrates data from DrugBank, SIDER, and PubChem

### User Features
- **User Registration & Authentication**: Secure login system with role-based access
- **Drug Interaction Prediction**: Predict ADRs for single drugs or drug combinations
- **Risk Visualization**: Interactive charts and graphs for risk assessment
- **Prediction History**: Save and review past predictions
- **Report Generation**: Download detailed PDF reports
- **API Access**: RESTful API for programmatic access

## Technology Stack

### Backend
- **Framework**: Django 4.2
- **Database**: SQLite (development), PostgreSQL (production)
- **Machine Learning**: PyTorch, PyTorch Geometric
- **Graph Processing**: NetworkX, RDKit
- **Data Processing**: NumPy, Pandas, Scikit-learn

### Frontend
- **HTML/CSS**: Bootstrap 5, Custom CSS
- **JavaScript**: Chart.js for visualizations
- **Templates**: Django Template Language

### Machine Learning Models
1. **Graph Neural Network (GNN)**: For molecular graph analysis
2. **Graph Convolutional Network (GCN)**: For spatial feature extraction
3. **Graph Attention Network (GAT)**: For attention-based feature weighting
4. **Ensemble Model**: Combines multiple GNN architectures

## Installation

### Prerequisites
- Python 3.8+
- pip package manager
- Virtual environment (recommended)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd adr-prediction-system
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up database**
   ```bash
   cd src
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. **Load sample data**
   ```bash
   python manage.py load_sample_data
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open browser: http://localhost:8000
   - Admin interface: http://localhost:8000/admin

## Project Structure

```
adr-prediction-system/
├── src/                    # Django project
│   ├── adr_project/       # Project settings
│   ├── adr_app/           # Main application
│   │   ├── models.py      # Database models
│   │   ├── views.py       # View functions
│   │   ├── urls.py        # URL routing
│   │   ├── admin.py       # Admin interface
│   │   └── utils/         # Utility modules
│   │       └── predictor.py # ML prediction engine
│   ├── templates/         # HTML templates
│   ├── static/           # Static files
│   ├── media/            # Uploaded files
│   └── manage.py         # Django management script
├── notebooks/             # Jupyter notebooks for analysis
├── tests/                # Test files
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Usage Guide

### For Healthcare Professionals
1. **Register/Login**: Create an account with healthcare professional role
2. **Enter Drugs**: Input drug names or SMILES notation
3. **Get Predictions**: View ADR risk scores and recommendations
4. **Save Reports**: Download PDF reports for patient records

### For Researchers
1. **Access API**: Use REST API for batch predictions
2. **Analyze Data**: Use Jupyter notebooks for data analysis
3. **Export Data**: Download datasets for further research

### For Patients
1. **Consult Healthcare Provider**: Use predictions under medical supervision
2. **Understand Risks**: Visualize potential side effects
3. **Track Medications**: Maintain medication history

## Machine Learning Pipeline

1. **Data Collection**: Gather drug data from multiple sources
2. **Graph Conversion**: Convert SMILES to molecular graphs
3. **Feature Extraction**: Extract molecular features using RDKit
4. **Model Training**: Train GNN models with self-supervised learning
5. **Prediction**: Generate ADR risk predictions
6. **Evaluation**: Validate predictions with test data

## API Documentation

### Endpoints

#### POST /api/predict/
Predict ADRs for drug combinations
```json
{
  "drugs": ["Aspirin", "Ibuprofen"]
}
```

#### GET /api/drugs/
Search for drugs
```json
{
  "q": "aspirin",
  "limit": 10
}
```

#### GET /api/interactions/
Get drug interactions
```json
{
  "drug_id": 1
}
```

## Testing

Run tests with:
```bash
python manage.py test
```

Test categories:
- Unit tests for models and utilities
- Integration tests for views
- API endpoint tests
- ML model validation tests

## Deployment

### Production Checklist
1. Set `DEBUG = False` in settings.py
2. Configure production database (PostgreSQL)
3. Set up static file serving (WhiteNoise)
4. Configure HTTPS with SSL certificate
5. Set up monitoring and logging
6. Configure backup strategy

### Deployment Options
- **Docker**: Containerized deployment
- **Heroku**: Platform-as-a-Service
- **AWS**: Elastic Beanstalk or EC2
- **Azure**: App Service

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- DrugBank, SIDER, and PubChem for drug data
- PyTorch Geometric team for GNN libraries
- RDKit team for cheminformatics tools
- Django team for the web framework

## Contact

For questions or support, please contact:
- Email: support@adr-prediction.com
- Website: https://adr-prediction.com
- Documentation: https://docs.adr-prediction.com

## Disclaimer

This system provides computational predictions and should not replace professional medical advice. Always consult with healthcare providers for medical decisions.