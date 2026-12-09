from django.test import TestCase

from classification.views import _normalize_final_answer


class FinalAnswerNormalizationTests(TestCase):
    def test_unwraps_python_literal_answer_and_classifications(self):
        inner_answer = (
            "{'classifications': [{'rank': 1, 'hs_code': '0901.11'}], "
            "'insufficient_information': True}"
        )
        response = {
            "answer": inner_answer,
            "classifications": [],
        }

        normalized = _normalize_final_answer(response)

        self.assertEqual(normalized["classifications"][0]["hs_code"], "0901.11")
        self.assertTrue(normalized["insufficient_information"])

    def test_rejects_non_list_classifications(self):
        normalized = _normalize_final_answer(
            {"classifications": "not a list"}
        )

        self.assertEqual(normalized["classifications"], [])
