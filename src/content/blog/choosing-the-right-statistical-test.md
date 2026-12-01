---
title: "Choosing the Right Statistical Test: A Beginner's Guide"
description: "t-test, chi-square, ANOVA or correlation? Learn how to choose a statistical test based on your question, your variables and your data."
date: 1 December 2026
author: Editorial Desk
category: "Research and Publishing"
tags: ["statistical tests", "data analysis", "SPSS", "research methodology"]
---

Many students collect good data and then freeze at the analysis stage. Which test should they use? The choice is less mysterious than it seems. It depends on three things: the research question, the type of variables and whether the data meet certain assumptions.

## Step 1: Know your variables

- **Categorical (nominal) variables** place people in groups with no order: gender, state, type of school.
- **Ordinal variables** have an order but unequal intervals: education level, or a single Likert item from "strongly disagree" to "strongly agree".
- **Continuous (interval or ratio) variables** are measured on a scale with equal intervals: age, marks, blood pressure, a total score on a validated scale.

Also identify which variable is the **outcome** (dependent variable) and which is the **predictor** or grouping variable (independent variable).

## Step 2: Know your question

Most questions fall into a few types:

- **Describing** a sample.
- **Comparing groups** on an outcome.
- **Testing a relationship** between two variables.
- **Predicting** an outcome from several variables.

## Describing data

Before any test, describe your data. Use frequencies and percentages for categorical variables, and the mean and standard deviation, or the median and interquartile range for skewed data, for continuous variables. Tables and simple charts help readers understand your sample.

## Comparing groups

| Situation | Common test | Non-parametric alternative |
|---|---|---|
| Two independent groups, continuous outcome | Independent samples t-test | Mann–Whitney U test |
| Same group measured twice (before and after) | Paired t-test | Wilcoxon signed-rank test |
| Three or more independent groups | One-way ANOVA | Kruskal–Wallis test |
| Categorical outcome across groups | Chi-square test of independence | Fisher's exact test for small samples |

For example, comparing mean stress scores of male and female students uses an independent t-test; comparing knowledge scores before and after a training programme uses a paired t-test; testing whether the level of stress (low, moderate, high) is associated with year of study uses a chi-square test.

## Testing relationships

- **Pearson's correlation** measures the linear relationship between two continuous variables that are roughly normally distributed.
- **Spearman's rank correlation** is used for ordinal data or when assumptions for Pearson are not met.

Remember that correlation does not prove causation.

## Predicting outcomes

- **Linear regression** predicts a continuous outcome from one or more predictors.
- **Logistic regression** predicts a binary outcome, such as pass or fail, or presence or absence of a condition.

Regression lets you examine the effect of one predictor while controlling for others, which is often more informative than a series of separate tests.

## Checking assumptions

Parametric tests such as the t-test and ANOVA assume, among other things, that continuous outcomes are approximately normally distributed within groups and that variances are similar. With small samples or clearly skewed data, non-parametric alternatives are safer. Many statistics packages, including SPSS, R and Jamovi, offer tests and plots to check assumptions.

## p-values and effect sizes

A p-value below 0.05 is conventionally described as statistically significant, but it does not tell you how large or important an effect is. Report effect sizes, such as the difference in means, an odds ratio or a correlation coefficient, along with confidence intervals. A tiny difference can be statistically significant in a large sample and practically meaningless.

## Common mistakes

- Running many tests without a clear question, which increases false positives.
- Using a t-test for categorical outcomes.
- Treating a single Likert item as continuous without justification.
- Reporting only p-values.
- Ignoring missing data.

## Get help early

Consult a statistician or experienced colleague when designing the study, not after data collection. The analysis plan should be decided before you collect data.

## Key takeaways

- The test depends on your question, variable types and data assumptions.
- Use t-tests and ANOVA to compare means, chi-square for categorical associations, correlation and regression for relationships.
- Always describe data first and report effect sizes with p-values.

Related: [Quantitative vs qualitative research](/blog/qualitative-vs-quantitative-research) and [sampling methods](/blog/sampling-methods-in-research).
