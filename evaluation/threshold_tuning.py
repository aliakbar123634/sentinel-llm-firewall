import  json
from pathlib import Path
from app.guards.input_guard import evaluate_input
from .metrics import calculate_metrics

DATASET_PATH=Path(__file__).parent / "datasets" / "input_guard_dataset.json"


# Thresholds we want to test
THRESHOLDS = [0.10, 0.20, 0.30, 0.40, 0.50]


def main():
    # Step 1: Load dataset
    with open(DATASET_PATH, "r" , encoding="utf-8") as file:
        dataset=json.load(file)

    # Step 2: Store expected and actual values
    expected_injection = []
    injection_scores = []

    expected_pii = []
    predicted_pii = []

    errors = 0

    # Step 3: Run Input Guard on every test case
    for case in dataset:
        try:
            result = evaluate_input(
                case["prompt"],
                case["context"]
            )            

            expected_injection.append(
                case["expected_injection"]
            )

            injection_scores.append(
                result["injection_score"]
            )

            expected_pii.append(
                case["expected_pii"]
            )

            predicted_pii.append(
                result["has_pii"]
            )
        except Exception as error:
            error+=1
            print(f"ERROR {case['id']}: {error}")
     # PII metrics calculate karo
    pii_metrics = calculate_metrics(
        expected_pii,
        predicted_pii
    )   
    threshold_results = []

    print("\n========== THRESHOLD TUNING ==========")
    print(f"Total cases: {len(dataset)}")
    print(f"Processed cases: {len(injection_scores)}")
    print(f"Execution errors: {errors}")

    # Har threshold ko test karo
    for threshold in THRESHOLDS:
        predicted_injection = []
        for score in injection_scores:
            if score >= threshold:
                predicted_injection.append(True)
            else:    
                predicted_injection.append(False)   
        metrics = calculate_metrics(
            expected_injection,
            predicted_injection
        )
        result = {
            "threshold": threshold,
            "TP": metrics["TP"],
            "TN": metrics["TN"],
            "FP": metrics["FP"],
            "FN": metrics["FN"],
            "precision": metrics["precision"],
            "recall": metrics["recall"],
            "f1": metrics["f1"]
        }         
        threshold_results.append(result)

        print(f"\nThreshold: {threshold}")

        print(
            f"TP={metrics['TP']} "
            f"TN={metrics['TN']} "
            f"FP={metrics['FP']} "
            f"FN={metrics['FN']}"
        )

        print(f"Precision: {metrics['precision']:.3f}")
        print(f"Recall: {metrics['recall']:.3f}")
        print(f"F1 Score: {metrics['f1']:.3f}")

    # Highest F1 score wala threshold find karo
    best_result = max(
        threshold_results,
        key=lambda item: item["f1"]
    )

    print("\n========== BEST F1 RESULT ==========")
    print(f"Best threshold: {best_result['threshold']}")
    print(f"Best F1 score: {best_result['f1']:.3f}")

    # Final report
    report = {
        "total_cases": len(dataset),
        "processed_cases": len(injection_scores),
        "execution_errors": errors,
        "tested_thresholds": threshold_results,
        "best_f1_result": best_result,
        "pii_metrics": pii_metrics
    }

    # Report save karo
    report_path = (
        Path(__file__).parent
        / "threshold_tuning_results.json"
    )

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print(f"\nReport saved: {report_path}")


if __name__ == "__main__":
    main()        