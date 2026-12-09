import uuid

from django.db import models

# Create your models here.
class ClassificationRole(models.TextChoices):
    AUSTRALIA = "australia", "Australia"
    INTERNATIONAL = "international", "International"

class ProductClassification(models.Model):
    product_description = models.CharField(max_length=1000)
    classification_type = models.CharField(ClassificationRole.choices, default=ClassificationRole.INTERNATIONAL)
    created_at = models.DateTimeField(auto_now_add=True)

    # Temporary nullable field for the first migration.
    # The second migration fills existing records and makes this required.
    uuid = models.UUIDField(
        null=True,
        editable=False,
        unique=True,
    )


    def __str__(self):
        return self.product_description
