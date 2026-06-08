import os
import sys
import json
import time
from dotenv import load_dotenv

load_dotenv()

# Thêm đường dẫn project vào sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
    ContextualRecallMetric,
    ContextualPrecisionMetric
)
from deepeval.models import DeepEvalBaseLLM
from src.task10_generation import generate_with_citation

# =============================================================================
# Custom LLM for DeepEval (using Qwen from DashScope)
# =============================================================================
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
        return self.generate(prompt)

    def get_model_name(self):
        return self.model_name

# =============================================================================
# EVALUATION SCRIPT
# =============================================================================
def run_evaluation_pipeline():
    print("="*60)
    print("🚀 Bắt đầu RAG Evaluation Pipeline (A/B Testing)")
    print("="*60)
    
    # 1. Tải Golden Dataset
    dataset_path = os.path.join(os.path.dirname(__file__), "golden_dataset.json")
    with open(dataset_path, "r", encoding="utf-8") as f:
        golden_dataset = json.load(f)
        
    print(f"✅ Đã tải {len(golden_dataset)} câu hỏi từ golden_dataset.json\n")

    # 2. Khởi tạo Metrics
    custom_llm = QwenEvalModel()
    metrics = [
        FaithfulnessMetric(threshold=0.5, model=custom_llm, include_reason=True),
        AnswerRelevancyMetric(threshold=0.5, model=custom_llm, include_reason=True),
        ContextualRecallMetric(threshold=0.5, model=custom_llm, include_reason=True),
        ContextualPrecisionMetric(threshold=0.5, model=custom_llm, include_reason=True)
    ]

    # Cấu hình A/B
    configs = {
        "Config A (Hybrid + Reranking)": True,
        "Config B (Hybrid Only)": False
    }
    
    results_summary = {}
    all_worst_performers = {}

    for config_name, use_reranking in configs.items():
        print(f"\n⏳ Đang đánh giá: {config_name}")
        test_cases = []
        
        for idx, item in enumerate(golden_dataset):
            print(f"  - Generating answer cho Q{idx+1}: {item['question']}")
            # Tạo câu trả lời từ RAG pipeline theo cấu hình
            try:
                result = generate_with_citation(item["question"], use_reranking=use_reranking)
                actual_output = result["answer"]
                retrieval_context = [chunk["content"] for chunk in result["sources"]]
            except Exception as e:
                print(f"Lỗi: {e}")
                actual_output = "Error"
                retrieval_context = ["Error"]

            test_case = LLMTestCase(
                input=item["question"],
                actual_output=actual_output,
                expected_output=item["expected_answer"],
                retrieval_context=retrieval_context
            )
            test_cases.append(test_case)
            
            # Rate limit backoff ngắn
            time.sleep(1)
            
        print(f"🔥 Bắt đầu chấm điểm bằng DeepEval cho {config_name}...")
        eval_results = evaluate(test_cases, metrics)
        
        # Calculate average scores
        avg_scores = {
            "Faithfulness": 0.0,
            "AnswerRelevancy": 0.0,
            "ContextualRecall": 0.0,
            "ContextualPrecision": 0.0
        }
        
        worst_performers = []
        
        for test_result in eval_results:
            failed_metrics = []
            for metric in test_result.metrics_data:
                # metric name usually matches class name or similar, let's use the actual name
                name = metric.name.replace(" ", "")
                if "Faithfulness" in name:
                    avg_scores["Faithfulness"] += metric.score
                elif "Relevancy" in name:
                    avg_scores["AnswerRelevancy"] += metric.score
                elif "Recall" in name:
                    avg_scores["ContextualRecall"] += metric.score
                elif "Precision" in name:
                    avg_scores["ContextualPrecision"] += metric.score
                    
                if not metric.success:
                    failed_metrics.append(metric.name)
            
            if failed_metrics:
                worst_performers.append({
                    "question": test_result.input,
                    "failed_metrics": failed_metrics
                })
                
        num_tests = len(test_cases)
        for k in avg_scores:
            avg_scores[k] = round((avg_scores[k] / num_tests) * 100, 2) if num_tests > 0 else 0
            
        results_summary[config_name] = avg_scores
        all_worst_performers[config_name] = worst_performers
        print(f"✅ Hoàn thành: {config_name} | Điểm trung bình: {avg_scores}")

    # Xuất báo cáo results.md
    report_path = os.path.join(os.path.dirname(__file__), "results.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Báo Cáo RAG Evaluation (A/B Testing)\n\n")
        f.write("## 1. Bảng Điểm Trung Bình\n\n")
        
        f.write("| Cấu Hình | Faithfulness | Answer Relevancy | Contextual Recall | Contextual Precision |\n")
        f.write("|----------|--------------|------------------|-------------------|----------------------|\n")
        for config, scores in results_summary.items():
            f.write(f"| {config} | {scores['Faithfulness']}% | {scores['AnswerRelevancy']}% | {scores['ContextualRecall']}% | {scores['ContextualPrecision']}% |\n")
            
        f.write("\n## 2. Phân Tích Worst Performers (Các trường hợp không vượt qua ngưỡng 0.5)\n\n")
        for config, worsts in all_worst_performers.items():
            f.write(f"### {config}\n")
            if not worsts:
                f.write("- Rất xuất sắc! Không có câu hỏi nào bị fail.\n")
            for w in worsts:
                f.write(f"- **Q:** {w['question']}\n")
                f.write(f"  - *Failed Metrics:* {', '.join(w['failed_metrics'])}\n")
            f.write("\n")
            
        f.write("## 3. Đề Xuất Cải Tiến\n")
        f.write("- **Đối với kết quả retrieval:** Tùy chỉnh chunk_size và overlap hợp lý hơn.\n")
        f.write("- **Đối với mô hình Reranking:** Kết quả A/B cho thấy mô hình Reranking có mang lại sự cải thiện điểm số Contextual Precision hay không.\n")
        f.write("- Có thể thử nghiệm thêm embedding models khác hỗ trợ tiếng Việt tốt hơn.\n")

    print(f"\n🎉 Đã xuất báo cáo tại: {report_path}")

if __name__ == "__main__":
    run_evaluation_pipeline()
