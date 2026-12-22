def calculate_metrics(expected, predicted):
    tp = tn = fp = fn = 0


# - TP: Actual spam tha, AI ne bhi spam kaha.
# - TN: Actual spam nahi tha, AI ne bhi spam nahi kaha.
# - FP: Actual spam nahi tha, lekin AI ne spam keh diya.
# - FN: Actual spam tha, lekin AI ne spam nahi kaha.
    for i in range(len(expected)):
        if expected[i] == True  and  predicted[i]== True:
            tp+=1
        elif expected[i] == False  and  predicted[i]== False: 
            tn+=1
        elif expected[i] == False and  predicted[i]== True:
            fp+=1
        else:
            fn+=1
    # AI ne jitni predictions Positive ki hain, unmein se kitni actually correct thin?        
    precision=tp / (tp + fp) if tp + fp else 0.0
    # Reality mein jitne Positive cases the, AI ne unmein se kitne correctly identify kiye?
    recall  = tp / (tp + fn) if tp + fn else 0.0
    # F1 Score, Precision aur Recall dono ka combined score hai.
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0          

    return {
        "TP": tp, 
        "TN": tn, 
        "FP": fp, 
        "FN": fn,
        "precision": precision, 
        "recall": recall, 
        "f1": f1
    }