# Plan




Introduction:

Methods:

- Exact score equation and dataset (talk about development vs final data accross 3 seeds)
- Reporting rare rate, Monte Carlo uncertainty, contridiction cases
- How to solve, schedulers used (talk about uniform, quadratic, and how we learned scheduler using NN) 

- Ahmed's part
- Anas' part
- Umar's part

Results:

- First we talk about Ahmed's part on factor sweep 
    - There are different factors that influence rare outcome (shown on gaussian model)
        - Like schedule order
    - Why fewer steps & schedule result in overrepresentation of rare outcomes
        - fewer steps makes individual gaussian variance bigger => more rare outcomes
        - For close seperations, this explanation doesn't work since hard to statistically disntiguish between two gaussians
    - The variance of error for a fixed scheduler does not depend on geometry of data (variance of variance is low)
        - Evidence for this is the fact that shared scheduler (doesn't know geometry) performs comperably to NN scheduler (which does know/learn geometry)


- Know that we know what factors are influential and what they influece, we optimize for it

- Second we talk about Anas' part
    - Learned step scheduler
        - Ahmed wants to include that learned scheduler matches factor sweep trends
        - "We do the same experiments in factor sweep and observer they do better than hand designed ones"
    - Do these results generalize to non-exact models and non-toy datasets?
    - Learned score network (non-exact models)
        - Compare exact vs learned score (see if perfomance stays consistent & factor sweep findings matches)
        - Include [](/figures/learned_score_error_vs_steps.png)
    - ~~5 gaussian and~~ MNIST (non-toy datasets)

- Now that we've optmized for factors and know that it generalizes, can we come up with a good diagnostic to predict rare outcomes (no we cannot...)
    - Sensitivity score
        - Tried on exact, learned network, and weak network
    - THis is a negative result (we know this **doesn't** work)