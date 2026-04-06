---
title: Classical ML Algorithms
tags: [concept, cs, ml]
created: 2026-04-06
updated: 2026-04-06
sources: 1
---

# Classical ML Algorithms

The pre-deep-learning toolkit that still dominates tabular data, interpretability-required domains, and low-data regimes. Every ML interview expects fluency in these.

## Supervised: Regression

**Linear Regression** - fits a hyperplane by minimizing mean squared error. Closed-form solution (normal equation) or gradient descent. Assumes linear relationship, homoscedasticity, no multicollinearity.

**Logistic Regression** - linear model with sigmoid output, trained via cross-entropy loss. Despite the name, it is a classifier. Outputs calibrated probabilities. Easily interpretable coefficients.

## Supervised: Classification / Regression

**Support Vector Machine (SVM)** - finds the maximum-margin hyperplane between classes. The kernel trick (RBF, polynomial) projects data to higher-dimensional space implicitly, enabling nonlinear boundaries without computing the transformation explicitly. Support vectors (the boundary points) fully determine the hyperplane. Scales poorly to very large datasets.

**Decision Trees** - recursive binary splits using information gain (entropy reduction) or Gini impurity. Highly interpretable. Prone to overfitting without depth limits or pruning. Fast inference.

**k-Nearest Neighbors (k-NN)** - lazy learner: no training phase, just stores data. At inference, finds k closest points (Euclidean, cosine, etc.) and uses majority vote or average. Sensitive to feature scale - normalize first. O(n) inference cost.

## Unsupervised

**k-Means Clustering** - iterates between assigning each point to its nearest centroid and recomputing centroids. Converges to a local minimum, not global. Requires k specified upfront. Sensitive to initialization (use k-means++ to mitigate). Assumes spherical, equally-sized clusters.

## Ensemble Methods

Ensembles combine weak learners to produce a stronger learner. Three main paradigms:

**Bagging (Bootstrap Aggregating)** - train multiple models on bootstrapped samples, average predictions. Reduces variance. **Random Forest** is bagging over decision trees with an additional trick: each split considers only a random subset of features, decorrelating the trees.

**Boosting** - trains models sequentially, each correcting the errors of the prior.
- **AdaBoost**: reweights misclassified samples so the next learner focuses on them. Final prediction is a weighted vote.
- **Gradient Boosting**: fits each new tree to the residuals (gradient of loss) of the ensemble so far. XGBoost and LightGBM are the dominant implementations - XGBoost adds second-order gradient terms and regularization.

**Stacking** - trains a meta-model on the outputs of base models. More flexible but harder to tune.

## When to Use What

| Algorithm | Strengths | Weaknesses |
|-----------|-----------|------------|
| Linear/Logistic Regression | Interpretable, fast, baseline | Assumes linearity |
| SVM | High-dimensional, kernel flexibility | Slow on large n, no probabilities natively |
| Decision Tree | Interpretable, handles mixed types | Overfits easily |
| Random Forest | Robust, feature importance | Slow for real-time, large memory |
| Gradient Boosting | Often best tabular performance | Slow to train, many hyperparams |
| k-NN | Simple, no assumptions | Slow inference, sensitive to scale/irrelevant features |
| k-Means | Fast clustering | Assumes spherical clusters, needs k upfront |

## Related Concepts

- [[Regularization]] - essential for preventing overfitting in linear models and trees
- [[Bias-Variance Tradeoff]] - bagging reduces variance; boosting reduces bias
- [[Neural Networks]] - deep learning alternative for unstructured data
- [[Dataset Engineering]] - feature quality matters more than algorithm choice in practice
- [[Class Imbalance]] - affects training of all supervised methods

## Sources

- [[Source: AI Interview Primer]]
