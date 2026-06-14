from django.apps import AppConfig


class PredictionConfig(AppConfig):
    name = "prediction"

    def ready(self):
        import prediction.signals  # noqa: F401
