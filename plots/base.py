import matplotlib.pyplot as plt
import seaborn as sns

base_values = [0.88, 1.27, 1.14, 1.45, 1.01]
base_ast_values = [1.04, 1.13, 1.02, 1.01, 0.89]

import pandas as pd

data = pd.DataFrame({
    'Base': base_values,
    'Base + AST': base_ast_values
})

# Plot Box Plot
plt.figure(figsize=(8, 6))
sns.boxplot(data=data)
plt.title("Box Plot of Mean Execution Times for Different Approaches")
plt.ylabel("Execution Time")
plt.show()

# Line Plot (without error bars)
plt.figure(figsize=(8, 6))
plt.plot(base_values, label="Base", marker='o', color='blue')
plt.plot(base_ast_values, label="Base + AST", marker='o', color='red')
plt.title("Mean Execution Times Over Different Runs")
plt.xlabel("Run Index")
plt.ylabel("Execution Time")
plt.legend()
plt.show()
