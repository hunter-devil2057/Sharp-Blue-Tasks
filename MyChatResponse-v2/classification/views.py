# # classification/views.py
# import logging
# from django.shortcuts import render
# from django.views import View
# from django.contrib import messages

# from classification.forms import ProductClassificationForm
# from classification.services.rag_pipeline import get_retriever
# from classification.services.query_processing import user_query
# from classification.agents.agent_workflow import run_multi_agent_rag

# logger = logging.getLogger(__name__)


# class ProductClassificationView(View):
#     template_name = "classification/classify.html"
#     form_class = ProductClassificationForm

#     def get(self, request):
#         return render(request, self.template_name, {"form": self.form_class()})

#     def post(self, request):
#         form = self.form_class(request.POST)
#         if not form.is_valid():
#             return render(request, self.template_name, {"form": form})

#         try:
#             product = form.save()
#             product_description = (
#                 form.cleaned_data.get("product_description")
#                 or request.POST.get("product_description")
#             )

#             retrieved = user_query(get_retriever(), product_description)
#             result = run_multi_agent_rag(product_description)
#             final_answer = result["final_answer"]
#             # print("+"*60)
#             # print(result)
#             # print("+"*60)
#             print("="*60)
#             print()
#             print("="*60)
#             context = {
#                 "form": self.form_class(),
#                 "product": product,
#                 "product_description": product_description,
#                 "retrieved_documents": retrieved,
#                 "research_notes": result["research_notes"],
#                 "summary": result["summary"],
#                 "fact_check": result["fact_check"],
#                 "final_answer": final_answer,
#                 "classifications": (
#                     final_answer.get("classifications", [])
#                     if isinstance(final_answer, dict)
#                     else []
#                 ),
#                 "sources": result["sources"],
#             }
#             return render(request, self.template_name, context)

#         except Exception as e:
#             logger.exception("Classification failed")
#             text = str(e)
#             if "503" in text or "UNAVAILABLE" in text or "high demand" in text:
#                 messages.error(
#                     request,
#                     "The AI model is busy right now. Please wait a minute and try again.",
#                 )
#             elif "429" in text or "RESOURCE_EXHAUSTED" in text:
#                 messages.error(
#                     request,
#                     "API rate limit reached. Please wait a minute and try again.",
#                 )
#             else:
#                 messages.error(request, f"{type(e).__name__}: {e}")
#             return render(request, self.template_name, {"form": form})

import ast
import json
import logging

from django.shortcuts import render
from django.views import View
from django.contrib import messages

from classification.forms import ProductClassificationForm
from classification.services.rag_pipeline import get_retriever
from classification.services.query_processing import user_query
from classification.agents.agent_workflow import run_multi_agent_rag


logger = logging.getLogger(__name__)


def _parse_answer(value):
    """Parse an answer returned as a dict, JSON string, or Python literal."""
    if isinstance(value, dict):
        return value

    if not isinstance(value, str):
        return None

    for parser in (json.loads, ast.literal_eval):
        try:
            parsed = parser(value)
        except (json.JSONDecodeError, SyntaxError, ValueError):
            continue
        if isinstance(parsed, dict):
            return parsed

    return None


def _normalize_final_answer(value):
    final_answer = _parse_answer(value)
    if final_answer is None:
        logger.warning(
            "Could not parse final answer of type %s",
            type(value).__name__,
        )
        return {"answer": str(value), "classifications": []}

    # Some model responses wrap the actual result in an "answer" string.
    nested_answer = _parse_answer(final_answer.get("answer"))
    if nested_answer is not None:
        if (
            not nested_answer.get("classifications")
            and isinstance(final_answer.get("classifications"), list)
        ):
            nested_answer["classifications"] = final_answer["classifications"]
        final_answer = nested_answer

    if not isinstance(final_answer.get("classifications", []), list):
        logger.warning("Final answer classifications is not a list")
        final_answer["classifications"] = []

    return final_answer


class ProductClassificationView(View):
    template_name = "classification/classify.html"
    form_class = ProductClassificationForm

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": self.form_class()}
        )

    def post(self, request):
        form = self.form_class(request.POST)

        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {"form": form}
            )

        try:
            # Save product
            product = form.save()

            # Get product description
            product_description = (
                form.cleaned_data.get("product_description")
                or request.POST.get("product_description")
            )

            if not product_description:
                messages.error(
                    request,
                    "Please provide a product description."
                )
                return render(
                    request,
                    self.template_name,
                    {"form": form}
                )

            # Step 1: Retrieve relevant documents
            retrieved = user_query(
                get_retriever(),
                product_description
            )

            # Step 2: Run multi-agent RAG workflow
            result = run_multi_agent_rag(product_description)

            # Step 3: Extract final answer
            final_answer = _normalize_final_answer(
                result.get("final_answer", {})
            )

            # Step 6: Prepare classifications
            classifications = final_answer.get("classifications", [])

            # Step 7: Prepare template context
            context = {
                "form": self.form_class(),
                "product": product,
                "product_description": product_description,
                "retrieved_documents": retrieved,
                "research_notes": result.get("research_notes", ""),
                "summary": result.get("summary", ""),
                "fact_check": result.get("fact_check", ""),
                "final_answer": final_answer,
                "classifications": classifications,
                "sources": result.get("sources", []),
            }

            # Step 8: Render results
            return render(
                request,
                self.template_name,
                context
            )

        except Exception as e:
            logger.exception("Classification failed")

            error_text = str(e).upper()

            if (
                "503" in error_text
                or "UNAVAILABLE" in error_text
                or "HIGH DEMAND" in error_text
            ):
                messages.error(
                    request,
                    "The AI model is busy right now. "
                    "Please wait a minute and try again."
                )

            elif (
                "429" in error_text
                or "RESOURCE_EXHAUSTED" in error_text
            ):
                messages.error(
                    request,
                    "API rate limit reached. "
                    "Please wait a minute and try again."
                )

            else:
                messages.error(
                    request,
                    f"{type(e).__name__}: {e}"
                )

            return render(
                request,
                self.template_name,
                {"form": form}
            )