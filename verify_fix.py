from llm_explain import validate_security_integrity
import json

def test_threshold_alignment():
    print("Testing Threshold Alignment (Target: 75%)...")
    
    # Test cases
    test_scores = [0.65, 0.72, 0.76, 0.85]
    
    for score in test_scores:
        report_raw = validate_security_integrity(score, "test_user")
        report = json.loads(report_raw)
        is_anomaly = report.get('is_anomaly', False)
        
        # Following app.py logic:
        access_granted = score >= 0.75 and not is_anomaly
        
        print(f"Score: {score:.2f} | Anomaly: {is_anomaly:<5} | Access: {access_granted}")
        
        if score >= 0.75 and is_anomaly:
            print("  [FAIL] Legitimate score flagged as anomaly!")
        elif score >= 0.75 and not access_granted:
            print("  [FAIL] Legitimate score denied access!")
        elif score < 0.75 and access_granted:
            print("  [FAIL] Low score granted access!")
        else:
            print("  [PASS]")

if __name__ == "__main__":
    test_threshold_alignment()
