# System Design and Implementation

## 1. Software Architecture

### 1.1 Component Structure Diagram
<img width="589" height="305" alt="image" src="https://github.com/user-attachments/assets/0b99ec47-19cf-4ffe-bb6e-3b83f3f64181" />

### 1.2 Algorithm Flow Diagram
<img width="1538" height="2874" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/92ffe7f9-3a1e-431a-bff2-c9c780172f5a" />


---

## 2. Representation, Fitness Function and Initialisation

### 2.1 Representation

Our research question focuses on continuous optimisation, therefore we decided to use real-valued chromosomes rather than binary chromosomes. We use various chromosome sizes including 10, 30 and 50 genes to investigate how both mutation strategies perform as the number of variables increases.

### 2.2 Fitness Function

We use the CEC 2005 benchmark functions, which are available through the Python opfunu library. We selected this benchmark as per Suganthan et al. (2005). Our GA is designed to minimise the fitness value. Since the global optimum of each benchmark function is known, we can calculate the error of our best solution using the following formula:

Error = Best fitness found - Known optimal fitness

### 2.3 Initialisation

The initial population is generated randomly, with each gene assigned a real value within the initialisation bounds of the benchmark function. We use matching random seeds for both mutation strategies to ensure that they start with the same initial populations and provide controlled conditions for our experiment.

---

## 3. Evolutionary Operators

### 3.1 Selection

We use tournament selection with a tournament size of two. Two individuals are randomly selected from the current population and the individual with the lower fitness value is chosen as a parent. This process is repeated to select the second parent.
We chose tournament selection because it is simple and gives fitter individuals a higher chance of reproducing. Using a tournament size of two helps maintain diversity by keeping selection pressure relatively low.

### 3.2 Crossover

We use single-point crossover, where two parent chromosomes are split at a predefined crossover point. Two offspring are created by exchanging the genes after this point between the parents.
A crossover occuring depends on the configured crossover probability. If crossover does not occur, the original parent chromosomes are passed directly to the mutation stage.
We chose single-point crossover because it is simple to implement and allows offspring to inherit a combination of genes from both parents.

### 3.3 Fixed Mutation

In our fixed mutation strategy, the probability of mutation remains the same throughout the run. Each gene has a predefined probability of being mutated. If selected, its value is changed by a numerical perturbation from a uniform distribution.
We use this strategy as our baseline when evaluating adaptive mutation.

### 3.4 Adaptive Mutation

Our adaptive mutation strategy is based on Kanwal et al. (2013). We record the number of consecutive generations without an improvement in the best fitness found. As the number of generations without improvement increases, we increase the mutation probability to introduce more variation into the population. If an improvement is found, the stagnation counter is reset and the mutation probability decreases.
The goal is to encourage exploration when the algorithm is struggling to improve and encourage exploitation when it is making progress.

#### Sigmoid Function

We use a sigmoid function to calculate the mutation probability based on the stagnation counter.

$$
p_m(x) = p_{\min} + (1-p_{\min}) \left(\frac{2}{1+e^{-0.01x}}-1\right)
$$

During pilot testing, we noticed that the mutation probability was reaching almost 100% very quickly and often remained there for long periods. To address this, we added a scaling factor of 0.01 to slow down the increase. We also introduced a lower bound to prevent the mutation probability from becoming too low at the beginning of a run or after an improvement in fitness.

### 3.5 Mutation Step Size

The mutation step size determines how much a gene's value can change when it is mutated. We decided to keep the mutation step size constant across both strategies, as the project focuses on the effects of adapting the mutation probability rather than the size of the mutation itself, hence changing too many variables would make it difficult to determine which variable contributed to a change in potential performance. 

---

## 4. Termination Criteria

As per Suganthan et al. (2005), we use a maximum of 10,000 function evaluations per decision variable.

| Number of Variables | Maximum Function Evaluations |
|---|---:|
| 10 | 100,000 |
| 30 | 300,000 |
| 50 | 500,000 |

Using function evaluations ensures that both mutation strategies receive the same computational budget for each benchmark and dimension.

---

## 5. Parameter Settings and Rationale

Before running our full benchmark experiments, we conducted pilot testing to identify suitable parameter settings.

| Parameter | Value | Reason for Selection |
|---|---|---|
| Population size | 50 | High enough to see some meaningful results but also low enough to keep this experiment computationally feasible. |
| Chromosome length | 10, 30, 50 | Recommended by Suganthan et al. (2005). |
| Selection method | Tournament selection | Gives fitter individuals a higher chance of reproducing while still allowing weaker individuals to be selected. |
| Tournament size | 2 | Keeps selection pressure relatively low to help maintain population diversity. |
| Crossover method | Single-point crossover | Allows offspring to inherit a combination of genes from both parents. |
| Crossover probability | 80% | Encourages recombination while allowing some parents to pass directly to the mutation stage. |
| Crossover point | 5 | Provides a consistent crossover point for both mutation strategies. |
| Fixed mutation probability | 20% | Provides a baseline for comparison with adaptive mutation. |
| Minimum adaptive mutation probability | 20% | Ensures the adaptive mutation probability never falls below the fixed mutation probability. |
| Sigmoid scaling factor | 0.01 | Slows down the increase in mutation probability during stagnation. Pilot testing revealed that too aggresive mutation doesn't perform well. |
| Mutation step size | 0.3 | Allows each selected gene to change by a random value between -0.3 and +0.3. |
| Replacement method | Generational replacement | Replaces the current population with newly generated offspring, allowing the population to evolve. |
| Number of offspring | 2 | Allows both offspring produced during crossover to be used in the next generation and both parents to contribute. |
| Independent runs | 25 | Accounts for the randomness of GAs and follows CEC 2005 recommendations. |
| Evaluation budget | 10,000 × D | Recommended by Suganthan et al. (2005). |
| Target error | Benchmark-specific | Used to compare convergence speed. |

### 5.1 Pilot Testing

We conducted several smaller experiments before running the full benchmark suite. This allowed us to observe how different parameter settings affected the behaviour of the GA. The seeds used in this pilot were not used in the final evaluation.

During this testing, we examined how population size, crossover probability, crossover point and mutation settings affected the performance of the genetic algorithm. Early F1 runs helped identify candidate settings, although a small set parameters changed together and those runs could not isolate individual effects. In the subsequent matched comparisons, a crossover point of 5 generally produced lower final error than a point of 3, and population 50 generally performed better than population 100. Reducing the crossover probability from 0.8 to 0.6 gave mixed results. We therefore selected a population of 50, a crossover probability of 0.8, a crossover point of 5, two offspring per mating, and a uniform mutation step of 0.3.

We also tested the adaptive mutation schedule and found that resetting the probability to zero left mutation inactive for much of the F1 runs. Introducing a 20% reset baseline rate substantially reduced final error, while tests of a lower ceiling and a slower sigmoid produced results that varied by benchmark. For the final comparison, we retained a fixed mutation probability of 0.20 and an adaptive schedule with a 0.20 reset rate, k = 0.01, and a ceiling of 1.00. The pilot also showed why the final evaluation needed multiple benchmarks: fixed mutation led on F1 and F11, while the adaptive variant tested on F5 achieved lower final error on 17 of 25 matched seeds.

| Trial / run | Mutation mode and rate | Sigmoid `k` | Population | Crossover rate | Crossover point | Mutation step | Result checked |
|---|---|---:|---:|---:|---:|---:|---|
| Early F1 trial 1 | Fixed `0.01` | — | 5 | 0.8 | 3 | 0.3 | F1 10D, seed 2354: best error **14,435.37** |
| Early F1 trial 2 | Fixed `0.30` | — | 100 | 0.2 | 3 | 0.2 | F1 10D, seed 2354: best error **1,291.29** |
| Early F1 trial 3 | Fixed `0.30` | — | 100 | 0.2 | 5 | 0.2 | F1 10D, seed 2354: best error **19.65** |
| `run_d875` | Fixed `0.20` | — | 50 | 0.8 | 3 | 0.3 | F1 10D: median final error **0.01563** across 25 seeds |
| `run_7f1a` | Fixed `0.20` | — | 50 | 0.8 | 5 | 0.3 | F1 10D: median **0.01308**. Ranked first in **17/31** benchmark–dimension groups |
| `run_cd97` | Adaptive `0.01–0.20` | 0.05 | 50 | 0.8 | 3 | 0.3 | F1 10D: median **3,398.03** |
| `run_3368` | Adaptive `0.01–0.20` | 0.05 | 50 | 0.8 | 5 | 0.3 | F1 10D: median **2,508.77**. Beat `run_cd97` in **22/31** groups |
| `run_b136` | Adaptive `0.01–0.20` | 0.05 | 100 | 0.8 | 5 | 0.3 | F1 10D: median **4,184.69**. Beat its fixed counterpart in **6/31** groups |
| `run_d19d` | Fixed `0.20` | — | 100 | 0.8 | 5 | 0.3 | F1 10D: median **0.5865**. Beat population 50 in **10/31** fixed groups |
| `run_cabf` | Adaptive `0.01–0.20` | 0.05 | 100 | 0.6 | 5 | 0.3 | F1 10D: median **4,014.74**. Rate `0.6` beat `0.8` in **13/31** adaptive groups |
| `run_e022` | Fixed `0.20` | — | 100 | 0.6 | 5 | 0.3 | F1 10D: median **2.483**. Rate `0.6` beat `0.8` in **18/31** fixed groups |
| `run_c5c2` | Adaptive `0.00–1.00` | 0.05 | 50 | 0.8 | 5 | 0.3 | F1 10D: median **2,429.00**. The typical run spent **57%** of offspring-producing generations at zero mutation |
| `run_fbab` | Adaptive `0.20–1.00` | 0.05 | 50 | 0.8 | 5 | 0.3 | F1 10D: median **0.04270**. Beat the zero-reset variant on **25/25** seeds |
| `adaptive-cap65-hkv1m_15` | Adaptive `0.20–0.65` | 0.05 | 50 | 0.8 | 5 | 0.3 | F1 10D: median **0.03495**. Beat the 100% ceiling on **17/25** seeds and fixed `0.20` on **0/25** |
| `run_f445` | Adaptive `0.20–1.00` | 0.05 | 50 | 0.8 | 5 | 0.3 | F11 10D: median **9.015** versus **8.011** for fixed. Adaptive won **0/6** matched seeds |
| `run_da59` | Adaptive `0.20–0.65` | 0.05 | 50 | 0.8 | 5 | 0.3 | F11 10D: median **9.145** versus **8.444** for fixed. Adaptive won **1/7** and split **3–3** against the 100% ceiling |
| `run_0838` | Adaptive `0.20–1.00` | 0.02 | 50 | 0.8 | 5 | 0.3 | F11 10D: median **9.487** on the three seeds shared with `run_4e76` |
| `run_4e76` | Adaptive `0.20–1.00` | 0.01 | 50 | 0.8 | 5 | 0.3 | F11 10D: median **8.962** on those same three seeds. Beat `k = 0.02` on **3/3** and fixed on **1/9** available pairs |
| `run_3ee5` | Adaptive `0.20–1.00` | 0.01 | 50 | 0.8 | 5 | 0.3 | F5 10D: median **3,421.78** versus **3,574.02** for fixed. Adaptive won **17/25** seeds |
---

## 6. Experimental Design

### 6.1 Independent Variable

The mutation strategy used by the GA:
- Fixed mutation.
- Stagnation-based adaptive mutation.

### 6.2 Dependent Variables

- Solution quality.
- Convergence speed.

### 6.3 Controlled Conditions

To ensure a fair comparison, we keep the following variables consistent between both mutation strategies:

- Population size
- Initial population and random seeds
- Chromosome representation
- Selection and crossover operators
- Crossover probability
- Mutation step size
- Replacement method
- Benchmark functions and search bounds
- Function evaluation budget
- Termination criteria

### 6.4 Benchmarking

We use the CEC 2005 benchmark suite to test both mutation strategies across different optimisation landscapes. Each benchmark function is tested using 10, 30 and 50 variables, with 25 independent runs for each combination and mutation strategy.

### 6.5 Solution Quality

We measure solution quality using the difference between the best solution found during a run and the known global optimum. For each benchmark and dimension, we report the following across the 25 runs:

- Best final error.
- Average final error.
- Standard deviation of final errors.

The results are presented in a single table so that both mutation strategies can be directly compared.

### 6.6 Convergence Speed

Once all experiments are complete, we generate convergence graphs from the saved JSON reports. For each benchmark function, we plot separate graphs for 10, 30 and 50 variables, comparing fixed and adaptive mutation. Each graph shows the average best-so-far error across independent runs at up to 100 evenly spaced function evaluation checkpoints. Our evaluation approach was influenced by Suganthan et al. (2005) and Deng et al. (2024).

---

## 7. Links Between Design Choices and Literature

Several papers from our literature review influenced the design of our GA and how we decided to evaluate its performance.

| Design Choice | Literature | Influence on Our Design |
|---|---|---|
| Real-valued chromosomes | Deb and Deb; Katoch et al. (2021) | Helped us understand why real-valued representation is suitable for continuous optimisation. |
| Fixed and adaptive mutation | Eiben et al. (1999) | Helped us distinguish between different mutation parameter control strategies. |
| Stagnation-based mutation | Kanwal et al. (2013) | Provided the main inspiration for our adaptive mutation strategy and sigmoid function. |
| Mutation step size | Herrera and Lozano (2000) | Helped us distinguish between adapting mutation probability and mutation step size. |
| Population diversity | Liu et al. (2025) | Helped us understand the importance of maintaining variation within the population. |
| Exploration and exploitation | Črepinšek et al. (2013) | Helped us understand why both exploration and exploitation are necessary. |
| Benchmarking methodology | Suganthan et al. (2005) | Influenced our choice of benchmark functions, dimensions, number of runs and evaluation budget. |
| Performance evaluation | Suganthan et al. (2005); Deng et al. (2024) | Influenced our choice of performance metrics and how we present our results. |

Further details about these papers can be found in our Critical Source Evaluation Log in Research-Design-Journal.md.

---

## 8. Changes from Assignment 01

### 8.1 Sigmoid Scaling Factor

We initially planned to use the original sigmoid function from Kanwal et al. (2013). However, during pilot testing, we noticed that the mutation probability increased towards 100% too quickly. As a result, we introduced a scaling factor of 0.01 to slow down this increase and give the algorithm more opportunity to exploit existing solutions.

### 8.2 Minimum Mutation Probability

Our original design did not include a lower bound on the adaptive mutation probability. During implementation, we realised that this could result in very low mutation probabilities, particularly after an improvement in fitness or early generations. Therefore, we introduced a lower bound to ensure that mutation continues to occur.

### 8.4 Results Visualisation

We initially planned to generate several graphs showing different population fitness metrics throughout each run. We later decided to focus on convergence graphs and a combined solution quality table, as these relate more directly to our research question. The remaining population fitness metrics are still recorded and can be used for further analysis if necessary.

---

## 9. Design Limitations

- We only investigate one adaptive mutation strategy, so our findings may not apply to other adaptive mutation approaches.
- The results may depend on the parameter settings selected during pilot testing.
- Increasing the mutation probability does not guarantee that the algorithm will escape a local optimum.
