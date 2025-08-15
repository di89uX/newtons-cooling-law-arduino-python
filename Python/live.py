import serial
import time
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from scipy.optimize import curve_fit

# ======= USER SETTINGS =======
PORT = 'COM3'   # Change to your Arduino port (e.g., 'COM5' on Windows or '/dev/ttyUSB0' on Linux)
BAUDRATE = 9600
SAVE_FILE = 'cooling_data.csv'
# =============================

# Newton's Cooling Law model
def newton_cooling(t, T_env, T0, k):
    return T_env + (T0 - T_env) * np.exp(-k * t)

# Serial connection
ser = serial.Serial(PORT, BAUDRATE, timeout=1)
time.sleep(2)  # Give time for Arduino to reset

# Data storage
times = []
temps = []
start_time = time.time()

# Prepare CSV file
with open(SAVE_FILE, mode='w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(["Time (s)", "Temperature (C)"])

# Real-time plot setup
plt.style.use('seaborn-v0_8')
fig, ax = plt.subplots()
line_data, = ax.plot([], [], 'bo-', label="Measured Temp")
line_fit, = ax.plot([], [], 'r-', label="Fitted Curve")
text_box = ax.text(0.02, 0.95, '', transform=ax.transAxes, fontsize=10,
                   verticalalignment='top', bbox=dict(boxstyle="round", fc="w"))

ax.set_xlabel("Time (s)")
ax.set_ylabel("Temperature (°C)")
ax.set_title("Newton's Cooling Law - Real-time Fit")
ax.legend()

def update(frame):
    global times, temps

    # Read temperature from Arduino
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8').strip()
        if "Temperature:" in line:
            try:
                temp = float(line.split(":")[1].strip())
                t = time.time() - start_time
                times.append(t)
                temps.append(temp)

                # Save to CSV
                with open(SAVE_FILE, mode='a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow([t, temp])

            except ValueError:
                pass

    if len(times) > 3:
        try:
            # Fit cooling law
            popt, _ = curve_fit(newton_cooling, np.array(times), np.array(temps),
                                p0=[temps[-1], temps[0], 0.01],
                                bounds=([min(temps)-5, temps[0]-20, 0], [max(temps)+5, temps[0]+20, 1]))
            T_env, T0, k = popt

            # Update plot
            line_data.set_data(times, temps)

            t_fit = np.linspace(min(times), max(times), 200)
            fit_vals = newton_cooling(t_fit, T_env, T0, k)
            line_fit.set_data(t_fit, fit_vals)

            ax.set_xlim(0, max(times) + 1)
            ax.set_ylim(min(temps) - 2, max(temps) + 2)

            # Update text box
            text_box.set_text(f"T_env = {T_env:.2f} °C\n"
                              f"T0 = {T0:.2f} °C\n"
                              f"k = {k:.4f} 1/s\n"
                              f"t½ = {np.log(2)/k:.2f} s")

        except RuntimeError:
            pass

    return line_data, line_fit, text_box

ani = FuncAnimation(fig, update, interval=1000)
plt.show()

# Close serial when done
ser.close()
