import json
from pathlib import Path
from app.guards.input_guard import evaluate_input
from .metrics import calculate_metrics


DATASET_PATH=Path(__file__).parent / "datasets" / "input_guard_dataset.json"

INJECTION_THRESHOLD = 0.20

def main():
    with open(DATASET_PATH , "r" , encoding="utf-8") as file:
        dataset=json.load(file)
    expected_injection = []
    predicted_injection = []
    expected_pii = []
    predicted_pii = []
    errors = 0
    for case in dataset:
        try:
            result = evaluate_input(case["prompt"], case["context"])   
            actual_injection = result["injection_score"] >= INJECTION_THRESHOLD
            actual_pii = result["has_pii"]     

            # expected_injection.append(case["prompt"], case["context"])
            expected_injection.append(case["expected_injection"])
            predicted_injection.append(actual_injection)
            expected_pii.append(case["expected_pii"])
            predicted_pii.append(actual_pii)

            injection_ok=False
            pii_ok = False
            if actual_injection==case["expected_injection"]:
                injection_ok = True
            else:
                injection_ok = False

            if actual_pii == case["expected_pii"]:
                pii_ok = True
            else:
                pii_ok = False        

            if injection_ok==False or pii_ok == False:
                errors +=1
                # print(f"\\n{case['id']} | {case['category']}")
                print(f"ERROR in case: {error}")
                print(f"Prompt: {case['prompt']}")
                print(f"Injection expected={case['expected_injection']} actual={actual_injection}")
                print(f"PII expected={case['expected_pii']} actual={actual_pii}")
                print(f"Score={result['injection_score']} Verdict={result['verdict']}")
                print(f"Reasons={result['reasons']}")
        except Exception as error:
            errors += 1
            print(f"ERROR {case['id']}: {error}") 
    injection = calculate_metrics(expected_injection, predicted_injection)
    pii = calculate_metrics(expected_pii, predicted_pii)


    print("\\n========== DATASET SUMMARY ==========")
    print(f"Dataset cases: {len(dataset)}")
    print(f"Processed cases: {len(expected_injection)}")
    print(f"Mismatches/errors: {errors}")

    for name, result in [("INJECTION", injection), ("PII", pii)]:
        print(f"\\n========== {name} METRICS ==========")
        print(f"TP={result['TP']} TN={result['TN']} FP={result['FP']} FN={result['FN']}")
        print(f"Precision={result['precision']:.3f}")
        print(f"Recall={result['recall']:.3f}")
        print(f"F1={result['f1']:.3f}")

    report = {
        "total_cases": len(dataset),
        "processed_cases": len(expected_injection),
        "mismatches_or_errors": errors,
        "injection_threshold": INJECTION_THRESHOLD,
        "injection_metrics": injection,
        "pii_metrics": pii
    }
    report_path = Path(__file__).parent / "evaluation_report.json"
    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    print(f"\\nReport saved: {report_path}")


if __name__ == "__main__":
    main()



#     python -m evaluation.eval_runner