"""
Task 11 — Đánh giá RAG pipeline.

Tích hợp DeepEval để đánh giá chất lượng câu trả lời của RAG.
Sử dụng chính mô hình Qwen đã cấu hình làm Evaluator (Judge).
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, ContextualRelevancyMetric
from deepeval.models import DeepEvalBaseLLM

# Đảm bảo import được từ src
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.task10_generation import generate_with_citation


class QwenEvalModel(DeepEvalBaseLLM):
    """Custom LLM Wrapper cho DeepEval để dùng Qwen chấm điểm."""
    
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(
            api_key=os.getenv("DASHSCOPE_API_KEY", "empty"),
            base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope-intl.aliyuncs.com/compatible-mode/v1")
        )
        self.model_name = os.getenv("TRAVEL_AGENT_MODEL", "qwen-plus")

    def load_model(self):
        pass

    def generate(self, prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {e}"

    async def a_generate(self, prompt: str) -> str:
        # Trong thực tế nên dùng async client, ở đây mock bằng sync cho nhanh gọn
        return self.generate(prompt)

    def get_model_name(self):
        return self.model_name


def run_evaluation():
    print("="*60)
    print("Bắt đầu Evaluation Pipeline với DeepEval & Qwen")
    print("="*60)
    
    # 1. Chuẩn bị custom LLM
    custom_llm = QwenEvalModel()
    
    # 2. Khởi tạo Metrics dùng custom LLM
    # AnswerRelevancy: Câu trả lời có đúng trọng tâm câu hỏi không?
    # Faithfulness: Câu trả lời có bịa đặt (hallucinate) so với context không?
    # ContextualRelevancy: Context lấy lên có thực sự liên quan không?
    answer_relevancy = AnswerRelevancyMetric(threshold=0.5, model=custom_llm, include_reason=True)
    faithfulness = FaithfulnessMetric(threshold=0.5, model=custom_llm, include_reason=True)
    contextual_relevancy = ContextualRelevancyMetric(threshold=0.5, model=custom_llm, include_reason=True)
    
    # 3. Chuẩn bị test data
    queries = [
        "Hình phạt cho tội tàng trữ trái phép chất ma tuý theo quy định của pháp luật hiện hành là gì?",
    ]
    
    test_cases = []
    
    for query in queries:
        print(f"\n[Evaluating Query]: {query}")
        
        # Chạy pipeline RAG để lấy output thật
        result = generate_with_citation(query, top_k=3)
        actual_output = result["answer"]
        retrieval_context = [chunk["content"] for chunk in result["sources"]]
        
        # Print debug
        print(f"  -> Generated Output: {actual_output[:100]}...")
        print(f"  -> Retrieved {len(retrieval_context)} chunks")
        
        # Tạo test case
        test_case = LLMTestCase(
            input=query,
            actual_output=actual_output,
            retrieval_context=retrieval_context
        )
        test_cases.append(test_case)

    # 4. Chạy đánh giá
    print("\n[Đang chấm điểm...]")
    evaluate(test_cases, [answer_relevancy, faithfulness, contextual_relevancy])

if __name__ == "__main__":
    run_evaluation()
