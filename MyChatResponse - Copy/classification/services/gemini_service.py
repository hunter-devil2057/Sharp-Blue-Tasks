
import json

from google import genai
from django.conf import settings


def classify_product(product_description, tariff_data):

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    print("API Key received Successfully...")

    # Convert Python JSON data into text
    tariff_information = json.dumps(tariff_data, ensure_ascii=False, indent=2)
    print("Tarrif Information Received Successfully")
    print("Your Tarrif Information is: ")
    # print(tariff_information)
    print("Trying to access the prompt....")
    prompt = f"""
    You are a customs tariff classification assistant.

    PRODUCT DESCRIPTION:
    {product_description}

    OFFICIAL TARIFF DATA:
    {tariff_information}

    YOUR TASK:

    1. Read the provided tariff data carefully.
    2. Identify relevant sections and chapters.
    3. Examine relevant headings and subheadings.
    4. Consider applicable Section Notes and Chapter Notes
       if they are included in the provided data.
    5. Apply the General Interpretative Rules (GIR 1-6)
       where the provided information supports their application.
    6. Suggest the top 3 possible HS codes.
    7. Explain the reasoning for each suggestion.

    IMPORTANT:
    - Use the provided tariff data as your source.
    - Do not invent HS codes or tariff rates.
    - Do not claim that a note or rule was examined if it
      is not present in the supplied data.
    - If the information is insufficient, explain what
      additional product details are required.

    Return the result in JSON format.
    """
    print("Prompt received Successfully")
    print(" Your Prompt is: ")
    # print(prompt)
    print("Waiting for Response.........")
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    print("Hurray!, Response Received Successfully")
    print(response)
    return response
