from django import forms
from classification.models import *

class ProductClassificationForm(forms.ModelForm):
    class Meta:
        model = ProductClassification
        # fields = ["product_description", "classification_type"]
        fields = ["product_description",]
        widgets = {
            "product_description": forms.Textarea(
                attrs = {
                    "placeholder": "Describe your product here........", 
                    "rows": 5, 
                    "maxlength": 1000
                    },
                ), 
            "classification_type": forms.RadioSelect(attrs = {"class": "classification-option"}), 
        }