---
title: Class Imbalance
tags: [concept, cs, ml]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Class Imbalance

Class imbalance occurs when one class heavily outnumbers another in training data - common in fraud detection, medical diagnosis, rare event prediction, and many real-world classification tasks.

## Why It's a Problem

A model trained on 99% negative / 1% positive examples can achieve 99% accuracy by predicting negative for everything. Accuracy is a misleading metric. The model learns to ignore the minority class entirely.

## Evaluation Metrics That Actually Work

- **Precision / Recall / F1**: focus on the minority class performance
- **ROC-AUC**: area under the receiver operating characteristic curve - measures discriminability across all thresholds
- **PR-AUC** (Average Precision): area under precision-recall curve; preferred over ROC-AUC when imbalance is severe, since ROC can look misleadingly good
- **Matthews Correlation Coefficient (MCC)**: single balanced metric that accounts for all four cells of the confusion matrix

## Mitigation Strategies

### Data-Level Methods

**Oversampling (minority class)**:
- Random oversampling: duplicate minority examples. Simple but risks overfitting.
- **SMOTE** (Synthetic Minority Oversampling Technique): creates synthetic minority examples by interpolating between existing ones in feature space. More robust than duplication.

**Undersampling (majority class)**:
- Random undersampling: discard majority examples. Can throw away useful information.
- Tomek Links / ENN: remove majority examples near class boundaries (cleaner decision boundary).

**Combined**: use both together (e.g., SMOTE + Tomek Links).

### Algorithm-Level Methods

**Cost-sensitive learning**: assign higher misclassification cost to the minority class. Most sklearn classifiers accept `class_weight='balanced'`, which scales loss contributions inversely proportional to class frequency.

**Threshold adjustment**: move the classification threshold (default 0.5) to trade precision for recall, without retraining. Useful when you have a specific operating point requirement.

**Ensemble methods**: bagging and boosting naturally help because they resample data (bagging) or reweight misclassified examples (AdaBoost, gradient boosting). EasyEnsemble and BalancedBaggingClassifier are purpose-built variants.

### Loss Function Methods

**Focal Loss** (Lin et al., 2017, from RetinaNet): modifies cross-entropy to down-weight easy (well-classified) examples and focus learning on hard examples. The modulating factor (1 - pₜ)^γ reduces the loss contribution of confidently correct predictions. γ=2 is the standard choice. Widely used in object detection and extended to NLP classification tasks.

```
FL(pₜ) = -(1 - pₜ)^γ log(pₜ)
```

## Decision Tree

1. First: check if the problem truly has imbalanced classes or just hard examples (different problem)
2. Fix evaluation metrics first - use PR-AUC or F1 instead of accuracy
3. Try `class_weight='balanced'` - lowest cost, often sufficient
4. If not: try SMOTE or undersmapling
5. If not: try focal loss or threshold tuning
6. Only collect more minority data if all else fails and resources allow

## Related Concepts

- [[Classical ML Algorithms]] - ensemble methods (boosting/bagging) are natural partial mitigations
- [[Neural Networks]] - focal loss is a training objective modification
- [[Dataset Engineering]] - data collection strategies for minority classes
- [[Statistics Fundamentals]] - confusion matrix, precision/recall tradeoffs

## Sources

- [[Source: AI Interview Primer]]
