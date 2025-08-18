import pandas as pd
import numpy as np
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

# Load dataset
file_path = "cooling_data.csv"
data = pd.read_csv(file_path)

# Display first few rows to understand structure
data.head()

# Extract columns
time = data["Time (s)"].values
temp = data["Temperature (C)"].values

# Newton's Law of Cooling model: T(t) = T_env + (T0 - T_env) * exp(-k*t)
def newton_cooling(t, T_env, T0, k):
    return T_env + (T0 - T_env) * np.exp(-k * t)

# Initial guesses for fitting
T_env_guess = temp.min()
T0_guess = temp.max()
k_guess = 0.01

# Curve fitting
popt, pcov = curve_fit(newton_cooling, time, temp, p0=[T_env_guess, T0_guess, k_guess])

T_env_fit, T0_fit, k_fit = popt

# Generate fitted curve
time_fit = np.linspace(time.min(), time.max(), 500)
temp_fit = newton_cooling(time_fit, *popt)

# Plot results
plt.scatter(time, temp, label="Data", s=10)
plt.plot(time_fit, temp_fit, color="red", label="Fitted Curve")
plt.xlabel("Time (s)")
plt.ylabel("Temperature (°C)")
plt.title("Newton's Cooling Curve Fit")
plt.legend()
plt.grid(True)
plt.show()

T_env_fit, T0_fit, k_fit


