# from django.shortcuts import redirect, render
# from django.views import View
# from django.contrib import messages
# from google.genai import errors


# from classification.forms import *
# from classification.services.llm_config import get_llm
# from classification.services.load_json import load_json_data
# from classification.services.document_ingestion import json_to_documents, document_chunking, chunk_embeddings_creation, faiss_vectorstore_creation
# from classification.services.query_processing import user_query

# # Loading Agents
# from .agents.research_agent import research_agent
# from .agents.summarizer_agent import summarizer_agent
# from .agents.fact_checker_agent import fact_checker_agent
# from .agents.final_writer_agent import final_writer_agent

# # Create your views here.
# class ProductClassificationView(View):

#     template_name = 'classification/classify.html'
#     form_class = ProductClassificationForm

#     def get(self, request):
#         tariff_data = load_json_data()
#         # print(type(tariff_data))
#         # Print a small part to inspect the structure
#         if isinstance(tariff_data, dict):
#             print(tariff_data.keys())
#         elif isinstance(tariff_data, list):
#             print(len(tariff_data))
#         form = self.form_class()
#         context = {"form": form}
#         return render(request, self.template_name, context)

#     def post(self, request):
#         form = self.form_class(request.POST)
#         if form.is_valid():
#             try:
#                 product = form.save()

#                 # directly reads the submitted data.
#                 product_description = request.POST.get("product_description")
#                 # print(product_description)

#                 # Load JSON Data
#                 json_data = load_json_data()

#                 # Convert JSON into Documents
#                 documents = json_to_documents(json_data)

#                 # Split Documents into Chunks
#                 chunks = document_chunking(documents)
#                 for index, chunk in enumerate(chunks):
#                     print("+"*60)
#                     print("Chunk No: ", index+1)
#                     print(chunk)
#                     print("+"*60)

#                 # Create Chunk Embeddings
#                 vectors, embeddings = chunk_embeddings_creation(chunks)
#                 print(vectors)
#                 print(embeddings)

#                 # Create FAISS Vector Database
#                 vectorstore, retriever = faiss_vectorstore_creation(chunks, embeddings, k=6)

#                 # Loading LLM
#                 llm = get_llm()

                
#                 # Retrieve relevant chunks
#                 relevant_chunks = retriever.invoke(product_description)
#                 print("="*20, " This is relevant Chunks ", "="*30)
#                 print(relevant_chunks)

#                 # Retrieving and Invoking User Query
#                 query_result = user_query(retriever=retriever, question=product_description)


#                 # 1. Research Agent
#                 print("Research Agent Loading...")
#                 research_result = research_agent(question=product_description, retriever=retriever, llm=llm)
#                 print("Research Agent Loaded Successfully...")
#                 # Preparing Shared State
#                 state = {
#                     "question": product_description,
#                     "documents": research_result["documents"],
#                     "sources": research_result["sources"],
#                     "research_notes": research_result["research_notes"]
#                 }

#                 # 2. Summarizer Agent
#                 print("Summarizer Agent Loading....")
#                 summarizer_result = summarizer_agent(state, llm)
#                 state.update(summarizer_result)
#                 print("Summarizer Agent Completed...")

#                 # 3. Fact-Checker Agent
#                 print("Fact-Checker Agent Working...")
#                 fact_checker_result = fact_checker_agent(state, llm)
#                 state.update(fact_checker_result)
#                 print("Fact-Checker Agent Completed...")

#                  # 4. Final Writer Agent
#                 print("Final Writer Agent Working...")
#                 final_writer_result = final_writer_agent(state, llm)
#                 state.update(final_writer_result)
#                 print("Final Writer Agent Completed...")

#                  # Preparing Final Results
#                 context = {
#                     "form": self.form_class(),
#                     "product": product,
#                     "product_description": product_description,
#                     "retrieved_documents": research_result["retrieved_documents"],
#                     "research_notes": state["research_notes"],
#                     "summary": state["summary"],
#                     "fact_check": state["fact_check"],
#                     "final_answer": state["final_answer"],
#                     "sources": state["sources"],
#                     "query_result": query_result
#                 }
#                 print(context)
#                 return redirect("classification:classifier")
#             except Exception as e:
#                 messages.error(request, f"An error occurred during classification: {str(e)}")
#         context = {"form": form}
#         return render(request, self.template_name, context)
# classification/views.py
import logging
from django.shortcuts import render
from django.views import View
from django.contrib import messages

from classification.forms import ProductClassificationForm
from classification.services.rag_pipeline import get_retriever
from classification.services.query_processing import user_query
from classification.agents.agent_workflow import run_multi_agent_rag

logger = logging.getLogger(__name__)


class ProductClassificationView(View):
    template_name = "classification/classify.html"
    form_class = ProductClassificationForm

    def get(self, request):
        return render(request, self.template_name, {"form": self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {"form": form})

        try:
            product = form.save()
            product_description = (
                form.cleaned_data.get("product_description")
                or request.POST.get("product_description")
            )

            retrieved = user_query(get_retriever(), product_description)
            result = run_multi_agent_rag(product_description)
            print("+"*60)
            print(result)
            print("+"*60)
            context = {
                "form": self.form_class(),
                "product": product,
                "product_description": product_description,
                "retrieved_documents": retrieved,
                "research_notes": result["research_notes"],
                "summary": result["summary"],
                "fact_check": result["fact_check"],
                "final_answer": result["final_answer"],
                "sources": result["sources"],
            }
            return render(request, self.template_name, context)

        except Exception as e:
            logger.exception("Classification failed")
            text = str(e)
            if "503" in text or "UNAVAILABLE" in text or "high demand" in text:
                messages.error(
                    request,
                    "The AI model is busy right now. Please wait a minute and try again.",
                )
            elif "429" in text or "RESOURCE_EXHAUSTED" in text:
                messages.error(
                    request,
                    "API rate limit reached. Please wait a minute and try again.",
                )
            else:
                messages.error(request, f"{type(e).__name__}: {e}")
            return render(request, self.template_name, {"form": form})