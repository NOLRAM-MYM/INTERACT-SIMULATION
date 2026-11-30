"""apps/app_biology/urls.py"""
from django.urls import path
from .views import (
    BiologyPageView,
    DnaAnalyzeView,
    DnaAnalyzeSchemaView,
    DnaPresetsView,
    CellularStructuresView,
    InfectionSimulateView,
    InfectionSimulateSchemaView,
)

app_name = 'biology'

urlpatterns = [
    # Page view
    path('', BiologyPageView.as_view(), name='index'),

    # REST APIs
    path('dna/analyze/', DnaAnalyzeView.as_view(), name='dna_analyze'),
    path('dna/schema/', DnaAnalyzeSchemaView.as_view(), name='dna_schema'),
    path('dna/presets/', DnaPresetsView.as_view(), name='dna_presets'),
    path('cells/structures/', CellularStructuresView.as_view(), name='cell_structures'),
    path('infection/simulate/', InfectionSimulateView.as_view(), name='infection_simulate'),
    path('infection/schema/', InfectionSimulateSchemaView.as_view(), name='infection_schema'),
]
