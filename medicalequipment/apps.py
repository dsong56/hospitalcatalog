from django.apps import AppConfig

class MedicalequipmentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'medicalequipment'

    def ready(self):
        import medicalequipment.signals  # ✅ Ensures signals load on startup
