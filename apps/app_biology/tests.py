"""apps/app_biology/tests.py"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from .services import DnaMolecularService, CellularBiologyService, InfectionSimulationService


class BiologyServiceTests(TestCase):
    def setUp(self):
        self.dna_service = DnaMolecularService()
        self.cell_service = CellularBiologyService()
        self.infection_service = InfectionSimulationService()

    def test_dna_transcription_and_translation(self):
        # ATG GGC TAA -> Met Gly STOP
        dna = 'ATGGGCTAA'
        res = self.dna_service.analyze_dna(dna)
        self.assertEqual(res['mrna_sequence'], 'AUGGGCUAA')
        self.assertEqual(res['amino_acid_count'], 2) # Met, Gly
        self.assertEqual(res['polypeptide_3letter'], 'Met-Gly-STOP')
        self.assertGreater(res['protein_mass_da'], 0)

    def test_invalid_dna_raises_error(self):
        with self.assertRaises(ValueError):
            self.dna_service.analyze_dna('XYZ123')

    def test_cellular_structures_data(self):
        self.assertGreater(len(self.cell_service.ANIMAL_CELL_ORGANELLES), 0)
        self.assertGreater(len(self.cell_service.PLANT_CELL_ORGANELLES), 0)
        self.assertIn('virus_bacteriophage', self.cell_service.MICROBES_DATABASE)

    def test_infection_simulation(self):
        res = self.infection_service.simulate_infection(
            scenario='virus_animal',
            initial_load=50,
            immune_defense_level=50,
            treatment='antiviral_protease',
            duration_steps=20
        )
        self.assertEqual(len(res['timeline']), 20)
        self.assertIn('outcome', res)

    def test_infection_scenarios_have_distinct_kinetics(self):
        common = dict(initial_load=50, immune_defense_level=30, treatment='none', duration_steps=25)
        phage = self.infection_service.simulate_infection(scenario='bacteriophage_bacteria', **common)
        virus = self.infection_service.simulate_infection(scenario='virus_animal', **common)
        plant = self.infection_service.simulate_infection(scenario='pathogen_plant', **common)

        # Phage lytic cycle replicates faster and harms host more than animal virus;
        # plant cell wall + silencing slows pathogen expansion compared to animal virus.
        self.assertGreater(phage['max_pathogen_count'], virus['max_pathogen_count'])
        self.assertGreater(virus['max_pathogen_count'], plant['max_pathogen_count'])
        self.assertGreaterEqual(plant['final_cell_health'], virus['final_cell_health'])
        self.assertNotEqual(
            [p['pathogen_count'] for p in phage['timeline']],
            [v['pathogen_count'] for v in virus['timeline']],
        )


class BiologyAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_page_view(self):
        res = self.client.get('/biology/')
        self.assertEqual(res.status_code, 200)

    def test_dna_analyze_api(self):
        url = reverse('biology:dna_analyze')
        res = self.client.post(url, {'sequence': 'ATGGCCATTTAA'}, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['status'], 'success')
        self.assertEqual(res.data['data']['dna_sequence'], 'ATGGCCATTTAA')

    def test_dna_analyze_api_invalid_returns_400(self):
        url = reverse('biology:dna_analyze')
        for payload in [{}, {'sequence': ''}, {'sequence': 'XYZ123'}]:
            res = self.client.post(url, payload, format='json')
            self.assertEqual(res.status_code, 400)
            self.assertEqual(res.data['status'], 'error')
            self.assertEqual(res.data['code'], 'validation_error')
            self.assertIn('sequence', res.data['errors'])

    def test_infection_simulate_api(self):
        url = reverse('biology:infection_simulate')
        res = self.client.post(url, {
            'scenario': 'virus_animal',
            'initial_load': 40,
            'immune_defense_level': 60,
            'treatment': 'none'
        }, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['status'], 'success')
        self.assertIn('timeline', res.data['data'])

    def test_infection_simulate_api_invalid_returns_400(self):
        url = reverse('biology:infection_simulate')
        invalid_payloads = [
            ({'initial_load': 'not-an-int'}, 'initial_load'),
            ({'initial_load': 0}, 'initial_load'),
            ({'immune_defense_level': 150}, 'immune_defense_level'),
            ({'duration_steps': 0}, 'duration_steps'),
            ({'scenario': 'unknown_host'}, 'scenario'),
            ({'treatment': 'magic_potion'}, 'treatment'),
        ]
        for payload, bad_field in invalid_payloads:
            res = self.client.post(url, payload, format='json')
            self.assertEqual(res.status_code, 400)
            self.assertEqual(res.data['status'], 'error')
            self.assertEqual(res.data['code'], 'validation_error')
            self.assertIn(bad_field, res.data['errors'])

    def test_biology_schema_endpoints(self):
        for route in ('biology:dna_schema', 'biology:infection_schema'):
            res = self.client.get(reverse(route))
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.data['status'], 'success')
            self.assertTrue(res.data['data']['fields'])
