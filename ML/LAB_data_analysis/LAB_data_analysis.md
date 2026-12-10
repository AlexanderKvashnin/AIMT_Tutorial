# 🔬 Data Analysis and Statistics in Materials Science
## Predicting Material Hardness with Machine Learning

Welcome to this laboratory tutorial! In this lab, you will walk through a complete data science pipeline applied to a materials science dataset. The dataset contains mechanical, structural and elemental descriptors of **61 materials**, along with their measured **Vickers hardness**. Your goal is to learn how to analyse the data and build machine learning (ML) models that predict hardness from these descriptors.

> **📓 Ready-to-run notebook**
> All the code from this tutorial is collected in [`LAB_data_analysis.ipynb`](LAB_data_analysis.ipynb) in the same folder, together with the data file [`train_hardness.txt`](train_hardness.txt). Open the notebook in Jupyter and run the cells **from top to bottom**. If you are new to the command line or to Python, first look through [`Reminder_linux.md`](../../Reminder_linux.md) and [`Reminder_python.md`](../../Reminder_python.md).

## 📋 Table of Contents

- [0. How to Run This Lab](#0-how-to-run-this-lab)
- [1. Importing Libraries](#1-importing-libraries)
- [2. Loading the Dataset](#2-loading-the-dataset-train_hardnesstxt)
- [3. Basic Dataset Analysis](#3-basic-dataset-analysis)
- [4. Exploratory Data Analysis (EDA)](#4-exploratory-data-analysis-eda)
- [5. Machine-Learning Models for Predicting Hardness](#5-machine-learning-models-for-predicting-hardness)
- [6. Conclusions](#6-conclusions)
- [Exercises](#-exercises) and [Solutions](#-solutions-to-the-exercises)

## 📚 Learning Objectives

By the end of this tutorial, you will be able to:

1. Perform **primary data analysis**: load data, inspect structure, identify feature types, check for missing values and outliers.
2. Perform **correlation analysis** using Pearson and Spearman coefficients.
3. Look at **distributions** of features and apply a simple **statistical test** (Shapiro–Wilk test for normality).
4. Prepare data for **machine learning models** (feature/target separation, train/test split, scaling).
5. Build and evaluate several ML models (Ridge, Decision Tree, KNN, Random Forest, XGBoost) and compare them with a trivial baseline.
6. Interpret model results with **feature importance** and **SHAP**.

### The dataset

The file `train_hardness.txt` contains **61 materials** (rows) and **22 columns**: one identifier, one target and 20 descriptors. The descriptors with the letters `x`, `n` and `W` are computed from the chemical elements in the formula: `x` = maximum over the elements, `n` = minimum, `W` = average weighted by the number of atoms in the formula. For example, for NaCl `Ax = 35.45` (Cl), `An = 22.99` (Na) and `AW = (35.45 + 22.99)/2 = 29.22`.

| Column | Meaning | Units |
|---|---|---|
| `materials` | Material identifier (chemical formula, e.g. `NaCl`, `SiC`, `TiN`) | — |
| `Hardness` | **Target variable**: Vickers hardness | GPa |
| `Density` | Density | g/cm³ |
| `Bulk_voigt`, `Bulk_reuss`, `Bulk_vrh` | Bulk modulus K (Voigt, Reuss and Voigt–Reuss–Hill averages) | GPa |
| `Shear_voig`, `Shear_reuss`, `Shear_vrh` | Shear modulus G (same three averaging schemes) | GPa |
| `elasticity` | Elastic anisotropy index (0 = perfectly isotropic crystal) | — |
| `poisson` | Poisson's ratio | — |
| `Youngs` | Young's modulus E | GPa |
| `Fr` | Additional mechanical descriptor supplied with the dataset (most likely an estimate of fracture toughness). Note the extreme value for BC2N (≈185, all others ≤ 18) | — |
| `Rx`, `Rn`, `RW` | Atomic radius of the elements: max / min / weighted average | Å |
| `Ax`, `An`, `AW` | Atomic mass of the elements: max / min / weighted average | g/mol |
| `IEx`, `IEn`, `IEW` | First ionization energy of the elements: max / min / weighted average | kJ/mol |

> 💡 **Why do we have three values for each modulus?** A single crystal has a whole tensor of elastic constants. To get one number for a polycrystal we average it. The **Voigt** average assumes uniform strain and gives an upper bound, the **Reuss** average assumes uniform stress and gives a lower bound, and **Voigt–Reuss–Hill (VRH)** is simply their mean. For most materials the three numbers are almost the same, which we will see in the correlation analysis.

---

## 0. How to Run This Lab

1. Install [Anaconda](https://www.anaconda.com/download) (Python 3.10–3.12 is recommended). It already contains Python, Jupyter and most libraries.
2. Put `LAB_data_analysis.ipynb` and `train_hardness.txt` **in the same folder** (they are already together in this repository folder).
3. Open a terminal (or **Anaconda Prompt** on Windows), go to that folder with `cd` and start Jupyter with `jupyter notebook` or `jupyter lab`.
4. Run the cells **in order, from top to bottom** with `Shift + Enter`. Later cells use variables created in earlier cells. If you get a `NameError`, you most likely skipped a cell above.
5. If something breaks, use **Kernel → Restart & Run All** to rerun everything from scratch.

> 💡 **Working in Google Colab?** You do not need to upload the data file: if `train_hardness.txt` is not found next to the notebook, the loading cell downloads it from GitHub automatically.

### Installing the required libraries

Run the following command once in a terminal (or in a notebook cell, with a `!` at the start). If a library is already installed, `pip` will simply say so.

```bash
pip install pandas numpy scipy seaborn matplotlib scikit-learn xgboost shap
```

| Library | Purpose |
|---|---|
| `pandas` | Tabular data (DataFrames) |
| `numpy` | Numerical computations |
| `scipy` | Statistical tests |
| `seaborn`, `matplotlib` | Data visualisation |
| `scikit-learn` | Machine-learning algorithms and utilities |
| `xgboost` | Gradient boosting model |
| `shap` | Model interpretability |

### Environment check

Run this cell first. It checks that all libraries are installed and prints their versions. If a library is missing, install it with the command above and restart the kernel (**Kernel → Restart**).

```python
import importlib
import warnings
warnings.filterwarnings("ignore")   # hide technical messages printed while importing

for lib in ["pandas", "numpy", "scipy", "seaborn", "matplotlib", "sklearn", "xgboost", "shap"]:
    try:
        module = importlib.import_module(lib)
        print(f"✅ {lib:12s} {module.__version__}")
    except ImportError:
        print(f"❌ {lib:12s} NOT INSTALLED -> run: pip install {lib if lib != 'sklearn' else 'scikit-learn'}")
```

---

## 1. Importing Libraries

We import all the modules that we will use throughout the notebook. A short reminder of the syntax: `import pandas as pd` imports the library under a short name `pd`, so we write `pd.read_csv(...)` instead of `pandas.read_csv(...)`; `from sklearn.linear_model import Ridge` imports a single class.

```python
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from scipy import stats

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, KFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from xgboost import XGBRegressor
import shap

# Nicer plots
sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 100

# Hide harmless warnings so that the output stays readable
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# One fixed number for all random operations -> everybody gets the same results
RANDOM_STATE = 42
```

---

## 2. Loading the Dataset `train_hardness.txt`

Let us first look at how the file looks inside (you can also open it in any text editor or run `head -5 train_hardness.txt` in a Linux terminal):

```
materials     Hardness       Density        Bulk_voigt  Bulk_reuss  ...
NaCl          0.28            2.105306084     23          23         ...
ZnTe          1               5.418813343     46          46         ...
```

The columns are separated by **a mixture of spaces and tab characters**. If we told pandas that the separator is a tab (`sep='\t'`), the whole line would end up in a single column. Instead we use `sep=r'\s+'`, which means "one or more whitespace characters (spaces or tabs)". This is a *regular expression*; `\s` stands for any whitespace and `+` for "one or more".

> ⚠️ **Common error:** if after loading you see a DataFrame with **1 column** and a very long column name, the separator is wrong.

```python
DATA_FILE = Path("train_hardness.txt")
DATA_URL = ("https://raw.githubusercontent.com/AlexanderKvashnin/AIMT_Tutorial/"
            "main/ML/LAB_data_analysis/train_hardness.txt")

if DATA_FILE.exists():
    source = DATA_FILE
    print("Reading the local file:", DATA_FILE.resolve())
else:
    source = DATA_URL
    print("Local file not found -> downloading from GitHub:", DATA_URL)

# sep=r"\s+"  ->  columns are separated by any number of spaces and/or tabs
amo_set = pd.read_csv(source, sep=r"\s+")

# Safety check: we expect 61 rows and 22 columns
print("Shape:", amo_set.shape)
assert amo_set.shape[1] == 22, "Wrong number of columns: check the separator!"

amo_set.head()
```

---

## 3. Basic Dataset Analysis

In this block we get to know the dataset: its size, its structure, the data types, and its cleanliness.

### **Task 1.** Output the number of rows and columns using `df.shape`.

`df.shape` is a pair of numbers `(rows, columns)`. We can "unpack" it into two variables at once.

```python
n_rows, n_cols = amo_set.shape
print(f"Rows (materials):  {n_rows}")
print(f"Columns (features): {n_cols}")
```

### **Task 2.** Show the first and the last rows of the dataset.

`head(n)` shows the first `n` rows, `tail(n)` the last `n` rows. Notice that the file is sorted by hardness: soft materials (NaCl, ZnTe) are at the top, superhard ones (B6O, BC2N) at the bottom.

```python
amo_set.head(10)
```

```python
amo_set.tail(5)
```

### **Task 3.** What types of data are found?

We distinguish:
- **Numeric** — `Hardness`, `Density`, all moduli, `elasticity`, `poisson`, `Youngs`, `Fr` and the elemental descriptors `Rx` … `IEW` (21 columns).
- **Categorical / text / identifier** — `materials` (1 column).

There are no binary (yes/no) features in this dataset.

The cell below counts the columns of each type. `select_dtypes(include="number")` keeps only the numeric columns.

```python
numeric_cols = amo_set.select_dtypes(include="number").columns.tolist()
text_cols = amo_set.select_dtypes(exclude="number").columns.tolist()

print(f"Numeric columns ({len(numeric_cols)}):", numeric_cols)
print(f"Text columns    ({len(text_cols)}):", text_cols)
```

### **Task 4.** Print the names of all columns and rename the target.

The target column `Hardness` already has a clear name, but in formulas and plots a short name is more convenient. We rename it to **`H`**. `rename` returns a new DataFrame, so we assign the result back to `amo_set`.

```python
print(list(amo_set.columns))

amo_set = amo_set.rename(columns={"Hardness": "H"})
amo_set.head(3)
```

> 💡 From this point on, the target variable is called **`H`** (hardness, GPa).

### **Task 5.** Identify feature groups.

| Group | Features |
|---|---|
| Identifier (name) | `materials` |
| Target feature | `H` (hardness) |
| Elastic / mechanical properties | `Bulk_voigt`, `Bulk_reuss`, `Bulk_vrh`, `Shear_voig`, `Shear_reuss`, `Shear_vrh`, `elasticity`, `poisson`, `Youngs`, `Fr` |
| Structural / mass properties | `Density` |
| Atomic radius descriptors | `Rx`, `Rn`, `RW` |
| Atomic mass descriptors | `Ax`, `An`, `AW` |
| Ionization-energy descriptors | `IEx`, `IEn`, `IEW` |

### **Task 6.** Define data types using `df.info()`.

`info()` prints, for each column, how many non-empty values it has and its type: `int64` = integer, `float64` = real number, `object`/`str` = text.

```python
amo_set.info()
```

### **Task 7.** Count the number of missing (`NaN`) values in each column.

`isna()` returns a table of `True`/`False` (is the value missing?), and `.sum()` counts the `True` values in each column (Python treats `True` as 1 and `False` as 0).

```python
missing = amo_set.isna().sum()
print(missing)
print("\nTotal number of missing values:", missing.sum())
```

> 📝 The sum is `0` for every column, so the dataset is **complete**: no missing values. Real-world datasets are rarely this clean, so always check.

### **Task 8.** Analyse the zero values.

Sometimes missing values are hidden as zeros. For physically positive quantities (density, moduli, atomic mass, ionization energy) a `0` would indicate an error or a "missing" marker.

```python
zeros = (amo_set.drop(columns=["materials"]) == 0).sum()
print(zeros)
print("\nTotal number of zeros:", zeros.sum())
```

> 📝 There are **no zeros** in this dataset, so there are no hidden missing values either.

### **Task 9.** Check the uniqueness of the identifier column.

```python
print("Number of unique materials:", amo_set["materials"].nunique())
print("Total rows:                ", len(amo_set))
```

> 💡 `nunique()` equals the number of rows, so every row is a different material. Such a column is an **identifier**: it must **not** be used as a model feature (the model would just memorise names). We keep the names in a separate variable to label points on plots later.

```python
material_names = amo_set["materials"].copy()
```

### **Task 10.** General conclusion on data quality.

- ✅ 61 materials, 22 columns.
- ✅ No missing values and no suspicious zeros.
- ✅ All descriptors are numerical.
- ✅ `materials` is an identifier (to be dropped before modelling).
- ⚠️ The dataset is **small** (61 materials). This limits the choice of ML models and calls for careful cross-validation.
- ⚠️ One material (BC2N) has a very unusual value of `Fr`; we will look at it again in the outlier analysis.

The data is **ready for EDA** and modelling.

---

## 4. Exploratory Data Analysis (EDA)

**EDA** is the stage of research during which we:

- examine the structure of the dataset;
- discover hidden relationships between features;
- detect patterns and anomalies;
- test hypotheses (normality, distributions, outliers);
- identify highly correlated features;
- determine which variables influence the target value.

**Why EDA matters:** it helps pick the appropriate statistical methods, build correct ML models, and avoid errors related to noise, outliers or false assumptions.

Before the analysis, we drop the identifier column (it is not a number, so it cannot be used in correlations or in the model).

```python
amo_set = amo_set.drop(columns=["materials"])
amo_set.head()
```

## 4.1 Correlation Analysis (Pearson & Spearman)

Correlation analysis quantifies the **strength** and **direction** of the relationship between two features.

- The **Pearson** coefficient *r* measures how well the points lie on a **straight line**. *r* = +1: perfect increasing line, *r* = −1: perfect decreasing line, *r* ≈ 0: no linear relation.
- The **Spearman** coefficient ρ is the Pearson coefficient computed on the **ranks** (1st, 2nd, 3rd … value) instead of the values themselves. It measures whether the relation is **monotonic** (always increasing or always decreasing, not necessarily along a line) and is much less sensitive to outliers.

A rough guide: |r| < 0.3 — weak, 0.3–0.7 — moderate, > 0.7 — strong. Remember: **correlation is not causation**.

In materials science correlation analysis is very useful: many physical properties (moduli, density, elemental descriptors) are mutually correlated, and they jointly affect hardness.

### **Task 1.** Build a **full** Pearson correlation matrix and visualise it with `seaborn.heatmap`.

We hide the upper triangle of the matrix because it is a mirror copy of the lower one.

```python
plt.figure(figsize=(14, 10))

# Pearson correlation matrix for all numerical features
corr_matrix = amo_set.corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))   # hide the upper triangle

sns.heatmap(
    corr_matrix,
    mask=mask,
    annot=True,
    fmt=".2f",
    annot_kws={"size": 7},
    cmap="coolwarm",
    vmin=-1, vmax=1,
    square=True,
    linewidths=0.5,
    linecolor="white",
    cbar_kws={"shrink": 0.8, "label": "Correlation coefficient"}
)

plt.title("Features correlation (Pearson)", pad=20)
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)
plt.tight_layout()
plt.show()
```

> 🔍 **What to look for:**
> - The three bulk moduli (`Bulk_voigt`, `Bulk_reuss`, `Bulk_vrh`) are correlated with each other with *r* ≈ 1.00 — they are three approximations of the same quantity. The same is true for `Shear_voig`, `Shear_reuss`, `Shear_vrh`.
> - `Youngs` is strongly correlated with the shear and bulk moduli. They are physically linked: *E* = 9*KG* / (3*K* + *G*).
> - Hardness `H` correlates most strongly with the **shear modulus** (*r* ≈ 0.87) and Young's modulus (*r* ≈ 0.85), and less with the bulk modulus (*r* ≈ 0.71). This is a known result: hardness is resistance to plastic deformation (shear), so *G* is a better predictor than *K*.
> - The elemental descriptors with the same root (e.g. `Ax`, `An`, `AW`) are also correlated with each other.

### **Task 2.** Show only the significant correlations (|r| ≥ 0.25).

To make the picture easier to read, we hide all weak correlations (|r| < 0.25) and sort the features by their correlation with `H`.

```python
corr_matrix = amo_set.corr()
strong = (corr_matrix >= 0.25) | (corr_matrix <= -0.25)
filtered_corr = corr_matrix.where(strong)        # weak values become NaN (empty cells)

# Sort rows and columns by the correlation with H
order = corr_matrix["H"].sort_values(ascending=False).index
filtered_corr = filtered_corr.loc[order, order]

plt.figure(figsize=(13, 9))
sns.heatmap(
    filtered_corr,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    vmin=-1, vmax=1,
    linewidths=0.5,
    linecolor="lightgray",
    annot_kws={"size": 7},
    cbar_kws={"shrink": 0.8}
)
plt.title("Significant correlations between features (|r| ≥ 0.25)",
          pad=20, fontsize=14, fontweight="bold")
plt.xticks(rotation=45, ha="right", fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.show()
```

### **Task 3.** Find the features most strongly related to hardness.

```python
target_corr = amo_set.corr()[["H"]].drop(index="H").sort_values(by="H", ascending=False)

plt.figure(figsize=(4, 7))
sns.heatmap(target_corr, annot=True, fmt=".2f", cmap="coolwarm",
            vmin=-1, vmax=1, cbar_kws={"shrink": 0.8})
plt.title("Correlation of features with H", pad=20)
plt.tight_layout()
plt.show()
```

**Questions to answer:**

- Which features have the strongest **positive** correlation with `H`?
  → The shear moduli (≈ 0.87), `Youngs` (≈ 0.85), the bulk moduli (≈ 0.71) and `Fr` (≈ 0.66).
- Which features have the strongest **negative** correlation with `H`?
  → `poisson` (≈ −0.60), `An` (≈ −0.53) and `elasticity` (≈ −0.37).
- Is there a physical meaning behind these correlations?
  - Stiffer materials (large *G*, *E*) resist deformation better and are therefore harder.
  - A low **Poisson's ratio** is typical of materials with strong directional **covalent** bonds (diamond-like B–C–N compounds, SiC), which are hard. A high Poisson's ratio is typical of metallic/ionic bonding and softer materials.
  - A small `An` (the lightest element in the formula) means the compound contains light elements such as B, C, N or O. These elements form short, strong covalent bonds, which is why most superhard materials are borides, carbides and nitrides.
- Are there features with **|r| < 0.1**? (`Rx`, `IEn`, `Ax`, `IEx`, `RW`.) They may still be useful in non-linear models: tree-based algorithms can find interactions that a single Pearson coefficient cannot see.
- Which features should be included first in an ML model? → Those with the highest |correlation|.
- Could they cause problems because they are correlated with each other? → Yes. For example, `Bulk_voigt`, `Bulk_reuss`, `Bulk_vrh` carry almost the same information (**multicollinearity**). For linear models this makes the coefficients unstable; regularised models (Ridge, Lasso) help here.

> ⚠️ The correlation of `Fr` with `H` (0.66) is driven mostly by **one point** — BC2N, which is both the hardest material and has an extreme `Fr` value. We will check this in section 4.3. This is a good example of why you should always look at the plots, not only at the numbers.

---

## 4.2 Statistical Analysis

### **Task 1.** Summary table of descriptive statistics.

`describe()` computes for each numeric column:

| Row | Meaning |
|---|---|
| `count` | number of non-missing values |
| `mean` | average |
| `std` | standard deviation (typical spread around the mean) |
| `min`, `max` | smallest and largest value |
| `25%`, `50%`, `75%` | quartiles: 25 %, 50 % (the **median**) and 75 % of the values lie below this number |

We transpose the table (`.T`) so that each feature is a row — this is easier to read with 21 features — and format it with **pandas Styler** (light background, outlined cells, dark header with white text).

```python
print("DESCRIPTIVE STATISTICS amo_set")
print("=" * 60)

stats_table = amo_set.describe().T.round(3)

styled_stats = (
    stats_table.style
    .set_properties(**{"background-color": "#f8f9fa", "border": "1px solid #dee2e6"})
    .set_table_styles([{
        "selector": "th",
        "props": [("background-color", "#440154"), ("color", "white"), ("font-weight", "bold")]
    }])
    .format("{:.3f}")
)

# display() shows a nicely formatted table in Jupyter
display(styled_stats)
```

> 🔍 **How to read it.** For `H` the mean (≈ 20.1 GPa) and the median (≈ 21.5 GPa) are close, and half of the materials lie between 11 and 26 GPa (Q1 and Q3). But the maximum (76.9 GPa, BC2N) is very far above Q3 — a sign of a single extreme value. For `Fr` the picture is more dramatic: the mean (≈ 11.3) is much larger than the median (≈ 7.9) and the standard deviation (≈ 23) is twice the mean, because one value (≈ 185) pulls them up. A mean much larger than the median, or a std larger than the mean, is a warning sign of a skewed distribution or of outliers.

### **Task 2.** Distributions of the features.

A **histogram** shows how many materials fall into each range of values. The smooth line (KDE) is an estimate of the distribution shape. We also print the **skewness**: 0 means a symmetric distribution, > 0 a long tail to the right, < 0 a long tail to the left. |skew| > 1 is usually considered strongly skewed.

```python
features_to_plot = ["H", "Density", "Bulk_vrh", "Shear_vrh", "Youngs",
                    "poisson", "elasticity", "Fr", "RW", "AW", "IEW", "An"]

fig, axes = plt.subplots(3, 4, figsize=(16, 10))
for ax, col in zip(axes.ravel(), features_to_plot):
    sns.histplot(amo_set[col], kde=True, ax=ax, color="steelblue", bins=15)
    ax.set_title(f"{col}  (skew = {amo_set[col].skew():.2f})")
    ax.set_xlabel("")
plt.tight_layout()
plt.show()
```

### **Task 3.** Statistical test: is the distribution normal?

Many classical statistical methods assume that the data follow a **normal (Gaussian)** distribution. The **Shapiro–Wilk test** checks this assumption.

- **Null hypothesis H₀:** the data come from a normal distribution.
- The test returns a **p-value**: the probability of seeing data at least this far from normal *if H₀ were true*.
- Usual rule: if **p < 0.05**, we **reject** H₀ and say the distribution is *not normal*. If p ≥ 0.05, we have no evidence against normality (this does not prove normality!).

We use `scipy.stats.shapiro`, which returns the test statistic W and the p-value.

```python
rows = []
for col in amo_set.columns:
    w_stat, p_value = stats.shapiro(amo_set[col])
    rows.append({
        "feature": col,
        "skewness": amo_set[col].skew(),
        "Shapiro W": w_stat,
        "p-value": p_value,
        "normal? (p ≥ 0.05)": "yes" if p_value >= 0.05 else "no",
    })

normality = pd.DataFrame(rows).sort_values("p-value", ascending=False)
normality.round(4)
```

> 📝 **Interpretation.** Most features, including the target `H`, are **not normally distributed** (p < 0.05). This is very common for materials data. Practical consequences:
> - Prefer **Spearman** correlation (rank-based, no normality assumption) as a check of Pearson.
> - Tree-based models (Decision Tree, Random Forest, XGBoost) do not need normally distributed features.
> - With a small sample the test has low power, so always look at the histogram as well.

### **Task 4.** Outliers: box plots and the IQR rule.

A **box plot** shows the median (line), the quartiles Q1 and Q3 (box) and the "whiskers". The **interquartile range** is IQR = Q3 − Q1. A common rule calls a value an **outlier** if it is below Q1 − 1.5·IQR or above Q3 + 1.5·IQR. Points outside the whiskers are drawn individually.

Because features have very different units, we first **standardise** them (subtract the mean, divide by the standard deviation) so that they fit on one plot.

```python
standardised = (amo_set - amo_set.mean()) / amo_set.std()

plt.figure(figsize=(14, 5))
sns.boxplot(data=standardised, color="lightsteelblue")
plt.xticks(rotation=45, ha="right")
plt.ylabel("standardised value (z-score)")
plt.title("Box plots of all features (standardised)")
plt.tight_layout()
plt.show()
```

```python
def iqr_outliers(series):
    # Return the positions of the values outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR]
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    return series[(series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)].index

for col in amo_set.columns:
    idx = iqr_outliers(amo_set[col])
    if len(idx) > 0:
        print(f"{col:12s}: {', '.join(material_names[idx])}")
```

> 📝 **What do we see?** Most "outliers" are real, physically meaningful materials: tungsten compounds (WC, BW, BW2) are simply very dense, the `An` "outliers" are the semiconductors (ZnTe, GaAs, Si, …) that contain no light elements at all, and superhard BC2N has extreme hardness and shear moduli. We should **not** delete them automatically — they are exactly the interesting materials. The only really suspicious value is `Fr` for BC2N (≈ 185 while all other materials have `Fr` ≤ 18), which is probably an error or a different definition. In a real project you would go back to the original data source and check it.

### **Task 5.** Compare Pearson vs Spearman correlations with the target.

We build a table where for each feature we show:

1. Pearson's correlation with `H`;
2. Spearman's correlation with `H`;
3. The absolute difference |Spearman − Pearson|.

A large difference indicates a **non-linear** relation, the presence of **outliers**, or a **monotone-but-not-linear** relationship.

```python
pearson_corr = amo_set.corr(method="pearson")["H"]
spearman_corr = amo_set.corr(method="spearman")["H"]

corr_compare = pd.DataFrame({
    "Pearson": pearson_corr,
    "Spearman": spearman_corr,
})
corr_compare["|Pearson - Spearman|"] = (corr_compare["Pearson"] - corr_compare["Spearman"]).abs()

corr_compare = (corr_compare
                .drop(index="H")                                  # drop H itself
                .sort_values("|Pearson - Spearman|", ascending=False)
                .round(3))
corr_compare
```

**Interpretation:**

- Features at the top of the table have the largest mismatch between Pearson and Spearman.
- If |Spearman| is much larger than |Pearson| → the relation is **monotone but non-linear**, or a few outliers hide it. Example: `An` (Pearson ≈ −0.53, Spearman ≈ −0.71).
- If |Pearson| is much larger than |Spearman| → a few extreme points create an apparent linear relation. Example: `Fr` (Pearson ≈ 0.66, Spearman ≈ 0.50), which is inflated by BC2N.
- `Rx` has the largest difference (Pearson ≈ 0.01, Spearman ≈ 0.23), but both values are weak, so the relation is weak in any case.
- If both are close to zero → probably neither a linear nor a monotone relationship.

---

## 4.3 Scatter Plots of Top Features vs Hardness

Visual inspection is essential for detecting the **shape** of the relationship (linear, non-linear, clusters, outliers).

If we simply took the four features with the largest |r|, we would get `Shear_voig`, `Shear_vrh`, `Shear_reuss` and `Youngs` — four almost identical plots. So we print the ranking and then choose **one representative from each group**: shear modulus, Young's modulus, bulk modulus and Poisson's ratio. We also label the three hardest materials.

```python
target_corr_series = amo_set.corr()["H"].drop("H").sort_values(key=abs, ascending=False)
print("Features ranked by |r| with H:")
print(target_corr_series.round(2).head(8))

top_features = ["Shear_vrh", "Youngs", "Bulk_vrh", "poisson"]
units = {"Shear_vrh": "GPa", "Youngs": "GPa", "Bulk_vrh": "GPa", "poisson": "dimensionless"}

hardest = amo_set["H"].nlargest(3).index      # positions of the 3 hardest materials

fig, axes = plt.subplots(2, 2, figsize=(12, 10))
for ax, feature in zip(axes.ravel(), top_features):
    ax.scatter(amo_set[feature], amo_set["H"], alpha=0.7, edgecolor="k")
    for i in hardest:
        ax.annotate(material_names[i], (amo_set.loc[i, feature], amo_set.loc[i, "H"]),
                    textcoords="offset points", xytext=(5, -10), fontsize=9)
    ax.set_xlabel(f"{feature} ({units[feature]})")
    ax.set_ylabel("H (GPa)")
    ax.set_title(f"{feature} vs H (r = {target_corr_series[feature]:.2f})")
plt.tight_layout()
plt.show()
```

Now let us look at the two "suspicious" features from the Pearson/Spearman table: `Fr` and `An`.

```python
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
for ax, feature in zip(axes, ["Fr", "An"]):
    ax.scatter(amo_set[feature], amo_set["H"], alpha=0.7, edgecolor="k")
    ax.set_xlabel(feature)
    ax.set_ylabel("H (GPa)")
    ax.set_title(f"{feature} vs H  (Pearson {pearson_corr[feature]:.2f}, "
                 f"Spearman {spearman_corr[feature]:.2f})")
axes[0].annotate("BC2N", (amo_set["Fr"].max(), amo_set["H"].max()),
                 textcoords="offset points", xytext=(-40, -5))
plt.tight_layout()
plt.show()

# What happens to the correlation of Fr with H without BC2N?
without_bc2n = amo_set[material_names != "BC2N"]
print("Pearson r(Fr, H) with BC2N:   ", round(amo_set["Fr"].corr(amo_set["H"]), 2))
print("Pearson r(Fr, H) without BC2N:", round(without_bc2n["Fr"].corr(without_bc2n["H"]), 2))
```

**Analyse the graphs:**

- Does the relationship appear linear or non-linear? → For the shear and Young's moduli it is roughly linear, but the spread grows for large values. For the bulk modulus the cloud is wider (weaker correlation). For Poisson's ratio the trend is decreasing.
- Without BC2N the plots would look much less "perfect": a single extreme point visibly stretches every plot.
- Does the plot match the numerical value of the correlation? → For the moduli yes. For `Fr`, almost all points are squeezed on the left and **one point** (BC2N) creates most of the correlation. Without BC2N the correlation changes noticeably.
- For `An` the relation is clearly non-linear: all hard materials have a light element (An ≈ 10–16, i.e. B, C, N, O), but not every material with a light element is hard.

### 4.4 Physical Feature: Pugh's Ratio *K/G*

Pugh's ratio *K/G* (bulk modulus divided by shear modulus) is a classical indicator of **ductility**: *K/G* > 1.75 — ductile materials, *K/G* < 1.75 — brittle materials. Hard materials are usually brittle, so we expect a negative relation with hardness. Creating new features from existing ones using physical knowledge is called **feature engineering**.

```python
pugh = amo_set["Bulk_vrh"] / amo_set["Shear_vrh"]

plt.figure(figsize=(6, 4.5))
plt.scatter(pugh, amo_set["H"], alpha=0.7, edgecolor="k")
plt.axvline(1.75, color="red", linestyle="--", label="K/G = 1.75")
plt.xlabel("Pugh's ratio K/G")
plt.ylabel("H (GPa)")
plt.title(f"Pugh's ratio vs H (r = {pugh.corr(amo_set['H']):.2f})")
plt.legend()
plt.tight_layout()
plt.show()
```

> 📝 All superhard materials have *K/G* well below 1.75, and almost all soft ones have higher values. We will use this feature in Exercise 5.

---

## 5. Machine-Learning Models for Predicting Hardness

We now build predictive models. Our goal: given mechanical and elemental descriptors, predict the hardness of a new material.

### 5.0 How do we measure the quality of a model?

We compare the true values *y* with the predictions *ŷ* using three metrics:

| Metric | Formula (in words) | Meaning | Better |
|---|---|---|---|
| **MAE** | mean of \|*y* − *ŷ*\| | average error, in GPa | smaller |
| **RMSE** | square root of the mean of (*y* − *ŷ*)² | like MAE, but punishes large errors more, in GPa | smaller |
| **R²** | 1 − (sum of squared errors) / (sum of squared deviations from the mean) | share of the variance explained by the model. 1 = perfect, 0 = no better than always predicting the mean, < 0 = worse than the mean | closer to 1 |

### 5.1 Preparing the Data

Steps:

1. Separate features (`X`) from the target (`y`).
2. There are no text features left (the identifier has been dropped), so no encoding is needed.
3. Split into a **training set** (80 %) used to fit the models and a **test set** (20 %) that the models never see during training. The test set imitates "new materials".

```python
X = amo_set.drop(columns=["H"])
y = amo_set["H"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=RANDOM_STATE
)

print("Train size:", X_train.shape)
print("Test size :", X_test.shape)
print("Test materials:", ", ".join(material_names[X_test.index]))
```

> ⚠️ The test set contains only **13 materials**. The metrics on such a small set depend strongly on *which* materials ended up there (try changing `random_state`!). That is why we will also use cross-validation in section 5.3.

### 5.2 Scaling and Pipelines

The features have very different scales (ionization energy ~1000 kJ/mol, Poisson's ratio ~0.2). Models based on **distances** (KNN) or on **coefficient sizes** (Ridge) are sensitive to this, so we **standardise** each feature: subtract its mean and divide by its standard deviation (`StandardScaler`). Tree-based models (Decision Tree, Random Forest, XGBoost) split on one feature at a time, so scaling does not change them.

**Important rule:** the scaler must learn the means and standard deviations **only from the training data**; otherwise information from the test set "leaks" into the model. The simplest way to do this correctly is a **pipeline**: `make_pipeline(StandardScaler(), Ridge())` creates one object that first scales and then fits the model, and always does it in the right order.

### 5.3 Training Several Models

We compare five algorithms and a **baseline**. The baseline (`DummyRegressor`) ignores the features and always predicts the mean hardness of the training set. Any useful model must beat it.

| Model | Idea |
|---|---|
| **Baseline (mean)** | Always predicts the same number |
| **Ridge** | Linear regression with a penalty on large coefficients (regularisation); copes with correlated features |
| **Decision Tree** | A sequence of yes/no questions ("is Shear_vrh > 150?"); non-linear and interpretable |
| **KNN** | Predicts the average hardness of the *k* most similar materials |
| **Random Forest** | Average of many decision trees, each trained on a random part of the data; robust |
| **XGBoost** | Gradient boosting: trees are added one by one, each correcting the errors of the previous ones |

```python
models = {
    "Baseline (mean)": DummyRegressor(strategy="mean"),
    "Ridge":           make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
    "DecisionTree":    DecisionTreeRegressor(random_state=RANDOM_STATE),
    "KNN":             make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=5)),
    "RandomForest":    RandomForestRegressor(n_estimators=300, random_state=RANDOM_STATE),
    "XGBoost":         XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=4,
                                    random_state=RANDOM_STATE, n_jobs=-1),
}

results = []
for name, model in models.items():
    model.fit(X_train, y_train)        # learn from the training set
    y_pred = model.predict(X_test)     # predict hardness of the unseen test materials

    results.append({
        "Model": name,
        "MAE (GPa)": mean_absolute_error(y_test, y_pred),
        "RMSE (GPa)": np.sqrt(mean_squared_error(y_test, y_pred)),
        "R²": r2_score(y_test, y_pred),
    })

results_df = pd.DataFrame(results).sort_values("R²", ascending=False).round(3)
results_df
```

> 🔍 All real models are much better than the baseline (whose R² is ≈ 0 by construction). Do not over-interpret small differences between the models: with 13 test materials one or two badly predicted compounds can change R² a lot. Cross-validation gives a more reliable picture.

### 5.4 Cross-Validation

In **K-fold cross-validation** the training data is split into *K* parts (folds). The model is trained *K* times, each time on *K* − 1 folds, and evaluated on the remaining fold. We get *K* scores and report their mean and standard deviation. Every material is used for evaluation exactly once.

```
Fold 1: [TEST ][train][train][train][train]
Fold 2: [train][TEST ][train][train][train]
 ...
Fold 5: [train][train][train][train][TEST ]
```

Because the scalers are inside the pipelines, they are re-fitted on the training part of every fold — no leakage.

```python
cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

cv_results = []
for name, model in models.items():
    scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="r2")
    cv_results.append({
        "Model": name,
        "CV R² mean": scores.mean(),
        "CV R² std": scores.std(),
        "R² per fold": np.round(scores, 2),
    })

cv_results_df = pd.DataFrame(cv_results).sort_values("CV R² mean", ascending=False)
cv_results_df.round(3)
```

> 📝 A large `CV R² std` means that the quality depends strongly on which materials are in the fold, i.e. the estimate is **unstable**. Expect this on small datasets. Look at "R² per fold": the **first fold is much harder** for every model — it contains BC2N, whose hardness (76.9 GPa) is far outside the range of all other materials.
>
> ⚠️ **Why is Ridge so bad here (one fold with R² ≈ −3.7)?** A linear model *extrapolates*: when BC2N is in the validation fold, the model was trained without it and sees `Fr` ≈ 185 for the first time, while all training values were ≤ 18. The linear term for `Fr` then produces an absurd prediction. Tree models cannot extrapolate (they predict at most the largest hardness they have seen), so they fail more gently. This is a nice illustration that **one wrong or extreme value can break a linear model**. In Exercise 4 you will see what happens without BC2N.

### 5.5 Hyperparameter Tuning (Example with XGBoost)

**Hyperparameters** are settings that we choose *before* training (number of trees, tree depth, learning rate). `GridSearchCV` tries every combination from a grid and selects the one with the best cross-validation score. Here: 3 × 3 × 3 = 27 combinations × 5 folds = 135 trainings (takes a few seconds).

```python
param_grid = {
    "n_estimators":  [200, 400, 800],
    "max_depth":     [2, 3, 4],
    "learning_rate": [0.03, 0.05, 0.1],
}

grid = GridSearchCV(
    XGBRegressor(random_state=RANDOM_STATE, n_jobs=-1),
    param_grid,
    cv=cv,
    scoring="r2",
)
grid.fit(X_train, y_train)

print("Best params:", grid.best_params_)
print("Best CV R² :", round(grid.best_score_, 3))

best_model = grid.best_estimator_
y_pred_best = best_model.predict(X_test)
print("Test R² of the tuned model :", round(r2_score(y_test, y_pred_best), 3))
print("Test MAE of the tuned model:", round(mean_absolute_error(y_test, y_pred_best), 2), "GPa")
```

> 💡 The tuned model (smaller trees, `max_depth=3`) has a better cross-validation score than the default XGBoost from section 5.3. But it is not guaranteed to be better on the test set: the grid search optimises the *cross-validation* score on the training data. On small datasets the gain from tuning is often small compared with the noise.

### 5.6 Predicted vs True Hardness

The most intuitive way to judge a regression model is a **parity plot**: true values on the x-axis, predictions on the y-axis. A perfect model puts all points on the diagonal *y* = *x*.

```python
plt.figure(figsize=(6, 6))
plt.scatter(y_test, y_pred_best, s=60, edgecolor="k", alpha=0.8)
for i, true, pred in zip(X_test.index, y_test, y_pred_best):
    if abs(pred - true) < 3:      # label only the materials with a noticeable error
        continue
    plt.annotate(material_names[i], (true, pred), textcoords="offset points",
                 xytext=(5, 5), fontsize=8)

lims = [0, max(y_test.max(), y_pred_best.max()) * 1.1]
plt.plot(lims, lims, "r--", label="perfect prediction")
plt.xlim(lims); plt.ylim(lims)
plt.xlabel("True hardness (GPa)")
plt.ylabel("Predicted hardness (GPa)")
plt.title("XGBoost (tuned): test set")
plt.legend()
plt.tight_layout()
plt.show()

# Table of the errors for each test material
errors = pd.DataFrame({
    "material": material_names[X_test.index].values,
    "true H": y_test.values,
    "predicted H": y_pred_best.round(1),
})
errors["error"] = (errors["predicted H"] - errors["true H"]).round(1)
errors.sort_values("error", key=abs, ascending=False)
```

> 🔍 Most test materials lie close to the diagonal. The largest error is for **HfB2** (45.5 GPa): it is the second-hardest material in the whole dataset and harder than anything in the training set except BC2N, so the model underestimates it. Again, tree models cannot predict values far outside the training range.

### 5.7 Feature Importance

Tree-based models can report how much each feature was used to reduce the prediction error (**feature importance**). The values sum to 1.

```python
importances = pd.Series(best_model.feature_importances_, index=X.columns).sort_values(ascending=False)

plt.figure(figsize=(8, 6))
sns.barplot(x=importances.values, y=importances.index,
            hue=importances.index, palette="viridis", legend=False)
plt.title("Feature importances (tuned XGBoost)")
plt.xlabel("Importance")
plt.tight_layout()
plt.show()

importances.round(3)
```

Because the importance is split between almost identical columns, it is more informative to **sum it over physical groups** of features:

```python
feature_groups = {
    "Bulk modulus (3 variants)":  ["Bulk_voigt", "Bulk_reuss", "Bulk_vrh"],
    "Shear modulus (3 variants)": ["Shear_voig", "Shear_reuss", "Shear_vrh"],
    "Young's modulus":            ["Youngs"],
    "Poisson / anisotropy / Fr":  ["poisson", "elasticity", "Fr"],
    "Density":                    ["Density"],
    "Atomic radius (Rx, Rn, RW)": ["Rx", "Rn", "RW"],
    "Atomic mass (Ax, An, AW)":   ["Ax", "An", "AW"],
    "Ionization energy (IE*)":    ["IEx", "IEn", "IEW"],
}
group_importance = pd.Series(
    {group: importances[cols].sum() for group, cols in feature_groups.items()}
).sort_values(ascending=False)
group_importance.round(3)
```

> 📝 Together the three elastic groups (bulk, shear and Young's modulus) account for roughly 60 % of the importance. The shear-modulus group looks small only because Young's modulus is almost a copy of it (*r* ≈ 0.996 between `Youngs` and `Shear_vrh`) and the model happened to use `Youngs` instead.

> 🔍 **How to read it carefully.**
> - Elastic properties (`Bulk_voigt`, `Youngs`, `Shear_voig`) are at the top, in agreement with the correlation analysis.
> - Among almost identical features (`Bulk_voigt` / `Bulk_reuss` / `Bulk_vrh`, or the three shear moduli) the model picks one more or less **at random** and the others get importance ≈ 0. Do not conclude that `Bulk_vrh` is "useless" — it carries the same information as `Bulk_voigt`. If you sum the importances within each group, the picture becomes much clearer.
> - `Rx` gets a high importance although its correlation with `H` is ≈ 0. A tree can use a feature in combination with others (non-linear interaction), but with only 48 training materials this may also be a coincidence. Treat such results as hypotheses, not as conclusions.

### 5.8 Model Interpretation with SHAP

**SHAP** (SHapley Additive exPlanations) explains *each individual prediction*: for every material and every feature it computes how much this feature pushed the prediction up or down compared with the average prediction. So SHAP shows not only *which* features matter, but also *how* (positively or negatively).

For tree models we use the fast `shap.TreeExplainer`. Our XGBoost model was trained on unscaled data, so SHAP values and feature values are directly in physical units.

```python
explainer = shap.TreeExplainer(best_model)
shap_values = explainer(X_test)

# Beeswarm plot: one dot = one material, colour = feature value
shap.summary_plot(shap_values, X_test, max_display=12)
```

```python
# Bar plot of mean |SHAP|: average impact of each feature on the prediction (in GPa)
shap.summary_plot(shap_values, X_test, plot_type="bar", max_display=12)
```

**How to read the beeswarm plot:**

- Features are sorted from the most to the least important (top to bottom). Compare this ranking with the feature-importance bar chart: they usually agree on the top features.
- Each dot is one material from the test set. Its position on the x-axis is the SHAP value: how many GPa this feature added to (right) or subtracted from (left) the predicted hardness.
- The colour shows the feature value: red = high, blue = low.
- If red points are on the right, a high feature value **increases** hardness (e.g. a high shear modulus). If red points are on the left, a high value **decreases** hardness (e.g. a high Poisson's ratio).

---

## 6. Conclusions

- The dataset is small but clean: 61 materials, no missing values and no hidden zeros, all features numeric except the identifier.
- The file is whitespace-separated, so it must be read with `sep=r'\s+'`.
- Most distributions, including hardness, are skewed and not normal (Shapiro–Wilk test), so rank-based Spearman correlation is a useful check of Pearson.
- The **shear modulus** (*r* ≈ 0.87) and **Young's modulus** (*r* ≈ 0.85) are the strongest single predictors of hardness; the bulk modulus is weaker (*r* ≈ 0.71). Low Poisson's ratio, low Pugh's ratio *K/G* and the presence of light elements (small `An`) are typical of hard materials.
- The three Voigt/Reuss/VRH variants of each modulus are almost interchangeable — one representative per group is enough.
- A single outlier (BC2N, especially its `Fr` value) can strongly change correlation coefficients. Always check scatter plots.
- All ML models clearly beat the baseline. Random Forest is the most stable model here (test R² ≈ 0.69, CV R² ≈ 0.5–0.6). Because of the small dataset, the scores vary a lot between splits and folds; cross-validation is necessary for a fair comparison.
- The linear Ridge model is very sensitive to the extreme BC2N point; tree models cannot extrapolate beyond the hardness values seen in training (BC2N, HfB2 are underestimated).
- Feature importance and SHAP agree with the physical picture: elastic stiffness drives hardness. Importance is shared among correlated copies of the same modulus, so interpret groups of features rather than single columns.

---

## 📝 Exercises

Try to solve each exercise yourself first. Short solutions are given at the end of the notebook.

1. **Feature selection.** Train XGBoost using only the top-5 features from the SHAP analysis. Does the test R² degrade? Why?
   *Hint:* `np.abs(shap_values.values).mean(axis=0)` gives the mean |SHAP| for each feature.
2. **Removing duplicates.** Remove `Bulk_voigt`, `Bulk_reuss`, `Shear_voig`, `Shear_reuss` and re-run the cross-validation. What happens?
   *Hint:* `X.drop(columns=[...])`.
3. **Log target.** Hardness is strictly positive; try `log(H)` as the target (`np.log(y)`), and convert predictions back with `np.exp`. Do the metrics improve?
4. **Outliers.** Remove BC2N from the data and repeat the cross-validation. How do the scores and their standard deviation change?
5. **Feature engineering.** Add Pugh's ratio `Bulk_vrh / Shear_vrh` as a new feature. Does it improve the Ridge model?

---

## ✅ Solutions to the Exercises

A helper function first: it computes the 5-fold cross-validated R² on the **whole** dataset for a given model, feature table and target. Using all 61 materials gives a more stable comparison than the 13-material test set.

```python
def cv_r2(model, X_data, y_data):
    # Mean and std of the 5-fold cross-validated R²
    scores = cross_val_score(model, X_data, y_data, cv=cv, scoring="r2")
    return f"CV R² = {scores.mean():.3f} ± {scores.std():.3f}"

xgb_params = dict(random_state=RANDOM_STATE, n_jobs=-1, **grid.best_params_)
print("Reference: XGBoost, all features ->", cv_r2(XGBRegressor(**xgb_params), X, y))
```

**Exercise 1 — top-5 SHAP features.**

```python
mean_abs_shap = pd.Series(np.abs(shap_values.values).mean(axis=0), index=X.columns)
top5 = mean_abs_shap.sort_values(ascending=False).head(5).index.tolist()
print("Top-5 features:", top5)

model_top5 = XGBRegressor(**xgb_params).fit(X_train[top5], y_train)
print("Test R², top-5 features:", round(r2_score(y_test, model_top5.predict(X_test[top5])), 3))
print("Test R², all features:  ", round(r2_score(y_test, y_pred_best), 3))
print("CV R², top-5 features:  ", cv_r2(XGBRegressor(**xgb_params), X[top5], y))
```

> The quality changes only a little (test R² ≈ 0.62 vs 0.64): most of the information is in a few mechanical features. A model with fewer features is simpler, faster and less prone to overfitting on a small dataset.

**Exercise 2 — remove duplicated moduli.**

```python
X_reduced = X.drop(columns=["Bulk_voigt", "Bulk_reuss", "Shear_voig", "Shear_reuss"])

for name in ["Ridge", "RandomForest", "XGBoost"]:
    model = models[name] if name != "XGBoost" else XGBRegressor(**xgb_params)
    print(f"{name:12s} all features: {cv_r2(model, X, y)}   reduced: {cv_r2(model, X_reduced, y)}")
```

> The scores stay practically the same (Random Forest ≈ 0.61 in both cases), because the removed columns duplicate `Bulk_vrh` and `Shear_vrh`. The model becomes simpler and easier to interpret (importance is no longer split between three copies of the same quantity).

**Exercise 3 — logarithmic target.** We train on log(H) and convert predictions back with exp, so that the metrics are still in GPa and comparable.

```python
for name in ["Ridge", "XGBoost"]:
    model = models[name] if name != "XGBoost" else XGBRegressor(**xgb_params)
    model.fit(X_train, np.log(y_train))
    y_pred_log = np.exp(model.predict(X_test))           # back to GPa
    model.fit(X_train, y_train)
    y_pred_lin = model.predict(X_test)
    print(f"{name:8s} test R²: target H -> {r2_score(y_test, y_pred_lin):.3f},  "
          f"target log(H) -> {r2_score(y_test, y_pred_log):.3f}")
```

> Here the log transform makes the results **worse**, especially for Ridge (test R² drops from ≈ 0.63 to ≈ 0.29). In log scale the very soft materials (NaCl: log 0.28 ≈ −1.3) become extreme points, and small errors in log scale turn into large errors in GPa for the hardest materials after `exp`. A transform is not always helpful: it must be chosen by checking the result, not automatically. (You can also check with the Shapiro–Wilk test that log(H) is even *less* normal than H.)

**Exercise 4 — without BC2N.**

```python
keep = (material_names != "BC2N").values
X_no, y_no = X[keep], y[keep]

for name in ["Ridge", "RandomForest", "XGBoost"]:
    model = models[name] if name != "XGBoost" else XGBRegressor(**xgb_params)
    print(f"{name:12s} with BC2N: {cv_r2(model, X, y)}   without BC2N: {cv_r2(model, X_no, y_no)}")
```

> Without BC2N, Ridge jumps from CV R² ≈ 0.31 ± 0.73 to ≈ 0.70 ± 0.08, and the tree models also become better and more stable. BC2N is far outside the range of all other materials (76.9 GPa vs ≤ 45.5 GPa, `Fr` ≈ 185 vs ≤ 18), so whenever it is in the validation fold the model has to extrapolate. But be careful: removing a point just because it is difficult to predict is not a valid reason. Removal is justified only if the data is wrong or the material is outside the domain you want to model.

**Exercise 5 — Pugh's ratio as a new feature.**

```python
X_pugh = X.copy()
X_pugh["Pugh_KG"] = X_pugh["Bulk_vrh"] / X_pugh["Shear_vrh"]

for name in ["Ridge", "RandomForest"]:
    print(f"{name:12s} without K/G: {cv_r2(models[name], X, y)}   with K/G: {cv_r2(models[name], X_pugh, y)}")
```

> Adding *K/G* gives a small improvement for Ridge (≈ 0.31 → 0.36) and almost no change for Random Forest. A linear model cannot build ratios of features on its own, so a physically motivated feature helps it more; trees can partly approximate such relations themselves. The effect is small compared with the influence of BC2N — always check, do not assume.

---

## 📎 References

- Pugh, S. F. (1954). Relations between the elastic moduli and the plastic properties of polycrystalline pure metals. *Philosophical Magazine*, 45, 823–843.
- Chen, X.-Q., Niu, H., Li, D., Li, Y. (2011). Modeling hardness of polycrystalline materials and bulk metallic glasses. *Intermetallics*, 19, 1275–1281.
- Chen, T. & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *KDD 2016*.
- Lundberg, S. & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. *NeurIPS 2017* (SHAP).
- scikit-learn documentation: <https://scikit-learn.org>
- SHAP documentation: <https://shap.readthedocs.io>
