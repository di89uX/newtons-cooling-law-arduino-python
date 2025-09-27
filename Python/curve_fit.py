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

# Extract standard errors from covariance matrix
perr = np.sqrt(np.diag(pcov))
T_env_err, T0_err, k_err = perr

# Plot results
plt.scatter(time, temp, label="Data", s=10)
plt.plot(time_fit, temp_fit, color="red", label="Fitted Curve")
plt.xlabel("Time (s)")
plt.ylabel("Temperature (°C)")
plt.title("Newton's Cooling Curve Fit")
plt.legend()
plt.grid(True)
# Add estimated parameters with errors to the plot
params_text = (
    f"T_env = {T_env_fit:.2f} ± {T_env_err:.2f} °C\n"
    f"T0 = {T0_fit:.2f} ± {T0_err:.2f} °C\n"
    f"k = {k_fit:.4f} ± {k_err:.4f} s⁻¹"
)
plt.text(0.05, 0.95, params_text, transform=plt.gca().transAxes,
         fontsize=10, verticalalignment='top',
         bbox=dict(boxstyle="round,pad=0.3", edgecolor="black", facecolor="white"))

plt.show()


T_env_fit, T0_fit, k_fit


