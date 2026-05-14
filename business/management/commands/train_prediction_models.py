from django.core.management.base import BaseCommand

from business.prediction_models import (
    CITY_MODEL_PATH,
    PURCHASE_MODEL_PATH,
    train_all_prediction_models,
)


class Command(BaseCommand):
    help = 'Train offline prediction models and save them as joblib artifacts.'

    def handle(self, *args, **options):
        artifacts = train_all_prediction_models()
        purchase = artifacts['purchase']
        city = artifacts['city']

        self.stdout.write(
            self.style.SUCCESS(
                f"purchase model saved: {PURCHASE_MODEL_PATH}; trained={purchase.get('trained')}"
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"city model saved: {CITY_MODEL_PATH}; trained={city.get('trained')}"
            )
        )
