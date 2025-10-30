from datetime import date, timedelta
from .models import VaccinationSchedule, Vaccine


def generate_vaccination_schedule(child):
    """
    Automatically generate vaccination schedules based on child's age
    """
    schedules_created = 0
    today = date.today()
    
    # Get all active vaccines
    vaccines = Vaccine.objects.filter(is_active=True).order_by('recommended_age_days')
    
    for vaccine in vaccines:
        try:
            # Calculate scheduled date based on child's birth date and vaccine's recommended age
            birth_date = child.date_of_birth
            
            # Add recommended age days to birth date
            scheduled_date = birth_date + timedelta(days=vaccine.recommended_age_days)
            
            # Calculate due date window (±14 days)
            due_date_start = scheduled_date - timedelta(days=14)
            due_date_end = scheduled_date + timedelta(days=14)
            
            # Check if schedule already exists
            if not VaccinationSchedule.objects.filter(child=child, vaccine=vaccine).exists():
                schedule = VaccinationSchedule.objects.create(
                    child=child,
                    vaccine=vaccine,
                    scheduled_date=scheduled_date,
                    due_date_start=due_date_start,
                    due_date_end=due_date_end,
                    status='upcoming',
                    priority=0
                )
                
                # Update status based on current date
                schedule.update_status()
                schedules_created += 1
        
        except Exception as e:
            print(f"Error creating schedule for {vaccine.name}: {str(e)}")
            continue
    
    return schedules_created
