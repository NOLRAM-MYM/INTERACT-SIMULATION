"""apps/app_biology/views.py"""
import logging
from django.views.generic import TemplateView
from rest_framework.views import APIView
from rest_framework import status
from apps.core.responses import (
    computation_error_response,
    success_response,
    error_response,
)
from apps.core.schema import SerializerSchemaView
from .serializers import DnaAnalyzeSerializer, InfectionSimulateSerializer
from .services import (
    DnaMolecularService,
    CellularBiologyService,
    InfectionSimulationService,
)

logger = logging.getLogger(__name__)


class BiologyPageView(TemplateView):
    """Render the main Biology Simulation HTML template."""
    template_name = 'app_biology/index.html'


class DnaAnalyzeView(APIView):
    """POST /api/biology/dna/analyze/ — Transcribes and translates DNA sequence."""

    def post(self, request, *args, **kwargs):
        serializer = DnaAnalyzeSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                message="Invalid DNA sequence input.",
                code="validation_error",
                errors=serializer.errors,
                http_status=status.HTTP_400_BAD_REQUEST,
            )

        seq = serializer.validated_data['sequence']
        try:
            service = DnaMolecularService()
            result = service.analyze_dna(seq)
            return success_response(result)
        except Exception as exc:
            return computation_error_response(
                exc,
                view_name="DnaAnalyzeView",
                view_logger=logger,
            )


class DnaAnalyzeSchemaView(SerializerSchemaView):
    """GET /api/biology/dna/schema/ — Form schema for DNA sequence analysis."""
    serializer_class = DnaAnalyzeSerializer


class DnaPresetsView(APIView):
    """GET /api/biology/dna/presets/ — Return preconfigured biological DNA sequences."""

    def get(self, request, *args, **kwargs):
        service = DnaMolecularService()
        return success_response(service.PRESETS)


class CellularStructuresView(APIView):
    """GET /api/biology/cells/structures/ — Organelles and morphology data."""

    def get(self, request, *args, **kwargs):
        service = CellularBiologyService()
        return success_response({
            'animal_cell': service.ANIMAL_CELL_ORGANELLES,
            'plant_cell': service.PLANT_CELL_ORGANELLES,
            'microbes': service.MICROBES_DATABASE,
        })


class InfectionSimulateView(APIView):
    """POST /api/biology/infection/simulate/ — Runs pathogen-host cellular infection simulation."""

    def post(self, request, *args, **kwargs):
        serializer = InfectionSimulateSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                message="Invalid infection simulation parameters.",
                code="validation_error",
                errors=serializer.errors,
                http_status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        try:
            service = InfectionSimulationService()
            result = service.simulate_infection(
                scenario=data['scenario'],
                initial_load=data['initial_load'],
                immune_defense_level=data['immune_defense_level'],
                treatment=data['treatment'],
                duration_steps=data['duration_steps'],
            )
            return success_response(result)
        except Exception as exc:
            return computation_error_response(
                exc,
                view_name="InfectionSimulateView",
                view_logger=logger,
            )


class InfectionSimulateSchemaView(SerializerSchemaView):
    """GET /api/biology/infection/schema/ — Form schema for cellular infection simulation."""
    serializer_class = InfectionSimulateSerializer
