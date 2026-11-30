"""
apps/app_biology/serializers.py
================================
DRF serializers for the Biology simulation API endpoints.
"""

import re

from rest_framework import serializers


class DnaAnalyzeSerializer(serializers.Serializer):
    """Validates DNA sequence input for central dogma transcription and translation."""

    schema_title = "DNA & Central Dogma Analysis"
    schema_description = (
        "Transcribes a DNA coding sequence into mRNA and translates it "
        "into a polypeptide with physicochemical properties."
    )
    schema_field_meta = {
        'sequence': {'label': "DNA Sequence (5' → 3')", 'unit': "bp"},
    }

    sequence = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        max_length=50_000,
        help_text="DNA sequence using nucleotide bases A, T, C, G.",
    )

    def validate_sequence(self, value: str) -> str:
        """Ensure the input contains at least one valid DNA base (A, T, C, G)."""
        if not re.sub(r'[^ATCGatcg]', '', value):
            raise serializers.ValidationError(
                "Sequência de DNA inválida. Utilize apenas as bases A, T, C, G."
            )
        return value


class InfectionSimulateSerializer(serializers.Serializer):
    """Validates parameters for pathogen-host cellular infection kinetics."""

    schema_title = "Cellular Infection Kinetics"
    schema_description = (
        "Simulates pathogen replication, host cell viability, ATP depletion, "
        "and immune/pharmacological clearance over discrete time steps."
    )
    schema_field_meta = {
        'scenario':             {'label': "Infection Scenario",    'unit': None},
        'initial_load':         {'label': "Initial Pathogen Load", 'step': 5, 'unit': "particles"},
        'immune_defense_level': {'label': "Immune Defense Level",  'step': 5, 'unit': "%"},
        'treatment':            {'label': "Pharmacological Treatment", 'unit': None},
        'duration_steps':       {'label': "Duration Steps",        'step': 1, 'unit': "steps"},
    }

    SCENARIO_CHOICES = [
        ('virus_animal', 'Vírus vs Célula Animal'),
        ('bacteriophage_bacteria', 'Bacteriófago T4 vs Bactéria'),
        ('pathogen_plant', 'Fitovírus / Bactéria vs Célula Vegetal'),
    ]

    TREATMENT_CHOICES = [
        ('none', 'Nenhum'),
        ('antiviral_protease', 'Inibidor de Protease / Polimerase'),
        ('antibiotic_penicillin', 'Antibiótico Betalactâmico'),
        ('plant_phytoalexin', 'Fitoalexina / Hipersensibilidade'),
    ]

    scenario = serializers.ChoiceField(
        choices=SCENARIO_CHOICES,
        default='virus_animal',
        help_text="Host-pathogen infection scenario.",
    )
    initial_load = serializers.IntegerField(
        default=50,
        min_value=1,
        max_value=1000,
        help_text="Initial pathogen particle count.",
    )
    immune_defense_level = serializers.IntegerField(
        default=40,
        min_value=0,
        max_value=100,
        help_text="Baseline host immune defense level [%].",
    )
    treatment = serializers.ChoiceField(
        choices=TREATMENT_CHOICES,
        default='none',
        help_text="Pharmacological or innate treatment applied.",
    )
    duration_steps = serializers.IntegerField(
        default=30,
        min_value=1,
        max_value=500,
        help_text="Number of discrete simulation steps.",
    )
