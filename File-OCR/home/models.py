from django.db import models
from django.core.validators import FileExtensionValidator

# Create your models here.
class DocumentBatch(models.Model):
    title = models.CharField(max_length=100)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class UploadedFile(models.Model):
    batch = models.ForeignKey(DocumentBatch, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(
        upload_to='uploads/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'jpg', 'jpeg', 'png'])]
    )