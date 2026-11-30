from django.shortcuts import redirect, render
from django.views import View
from django.contrib import messages
from google.genai import errors


from classification.forms import *
from classification.services.tarrif_retriever import *
from classification.services.gemini_service import *

# Create your views here.
class ProductClassificationView(View):
    template_name = 'classification/classify.html'
    form_class = ProductClassificationForm
    def get(self, request):
        tariff_data = load_tariff_data()
        # print(tariff_data)
        print("JSON successfully loaded!")
        print(type(tariff_data))
        # Print a small part to inspect the structure
        if isinstance(tariff_data, dict):
            print(tariff_data.keys())
        elif isinstance(tariff_data, list):
            print(len(tariff_data))
        form = self.form_class()
        context = {"form": form}
        return render(request, self.template_name, context)

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            product = form.save()

            # directly reads the submitted data.
            product_description = request.POST.get("product_description")

            # gives you the validated data after form.is_valid() succeeds.
            # product_description = form.cleaned_data['product_description']
            print(product_description)
            try:
                # Loading JSON Data ...
                tariff_data = load_tariff_data()
                print("JSON successfully loaded!")
                print("Data type:", type(tariff_data))

                # Passing Arguments to Gemini
                result = classify_product(product_description, tariff_data)
                print("+"*60)
                print(result)
                print("+"*60)
                messages.success(request, "Your product description has been submittted successfully...")
            except errors.APIError as ex:
                if ex.code == 503:
                    messages.warning(request, "Gemini is temporarily unavailable. ""Your product was saved. Please try again later.")
                else:
                    messages.error(request, "Something went wrong during AI classification.")
            return redirect("classification:classifier")
        context = {"form": form}
        return render(request, self.template_name, context)