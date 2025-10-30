from django.core.management.base import BaseCommand
from vaccination.models import Vaccine

class Command(BaseCommand):
    help = 'Load initial vaccine data'

    def handle(self, *args, **kwargs):
        vaccines_data = [
            {'name': 'BCG', 'short_name': 'BCG', 'description': 'Bacillus Calmette-Guérin vaccine for tuberculosis', 
             'manufacturer': 'Generic', 'recommended_age_days': 0, 'dose_number': 1, 'total_doses': 1},
            
            {'name': 'Hepatitis B - Birth Dose', 'short_name': 'Hep B', 'description': 'Hepatitis B vaccine', 
             'manufacturer': 'Generic', 'recommended_age_days': 0, 'dose_number': 1, 'total_doses': 3},
            
            {'name': 'OPV - Dose 1', 'short_name': 'OPV-1', 'description': 'Oral Polio Vaccine', 
             'manufacturer': 'Generic', 'recommended_age_days': 42, 'dose_number': 1, 'total_doses': 4},
            
            {'name': 'DPT - Dose 1', 'short_name': 'DPT-1', 'description': 'Diphtheria, Pertussis, Tetanus', 
             'manufacturer': 'Generic', 'recommended_age_days': 42, 'dose_number': 1, 'total_doses': 3},
            
            {'name': 'OPV - Dose 2', 'short_name': 'OPV-2', 'description': 'Oral Polio Vaccine', 
             'manufacturer': 'Generic', 'recommended_age_days': 70, 'dose_number': 2, 'total_doses': 4},
            
            {'name': 'DPT - Dose 2', 'short_name': 'DPT-2', 'description': 'Diphtheria, Pertussis, Tetanus', 
             'manufacturer': 'Generic', 'recommended_age_days': 70, 'dose_number': 2, 'total_doses': 3},
            
            {'name': 'OPV - Dose 3', 'short_name': 'OPV-3', 'description': 'Oral Polio Vaccine', 
             'manufacturer': 'Generic', 'recommended_age_days': 98, 'dose_number': 3, 'total_doses': 4},
            
            {'name': 'DPT - Dose 3', 'short_name': 'DPT-3', 'description': 'Diphtheria, Pertussis, Tetanus', 
             'manufacturer': 'Generic', 'recommended_age_days': 98, 'dose_number': 3, 'total_doses': 3},
            
            {'name': 'MMR - Dose 1', 'short_name': 'MMR-1', 'description': 'Measles, Mumps, Rubella', 
             'manufacturer': 'Generic', 'recommended_age_days': 270, 'dose_number': 1, 'total_doses': 2},
        ]
        
        for vaccine_data in vaccines_data:
            vaccine, created = Vaccine.objects.get_or_create(
                name=vaccine_data['name'],
                defaults=vaccine_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created vaccine: {vaccine.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Vaccine already exists: {vaccine.name}'))
        
        self.stdout.write(self.style.SUCCESS('Successfully loaded vaccines!'))

