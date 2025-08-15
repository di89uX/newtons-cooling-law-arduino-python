import serial
import time
import csv
import numpy as np
import matplotlib
matplotlib.use('TkAgg')  # Try 'Qt5Agg' if issues persist
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from scipy.optimize import curve_fit

# User settings
PORT = 'COM3'
BAUDRATE = 9600
SAVE_FILE = 'cooling_data.csv'

# Newton's Cooling Law
def newton_cooling(t, T_env, T0, k):
    return T_env + (T0 - T_env) * np.exp(-k * t)

# Serial connection
def open_serial():
    try:
        ser = serial.Serial(PORT, BAUDRATE, timeout=1)
        ser.flushInput()
        time.sleep(2)  # Allow Arduino reset
        print("Serial port opened successfully")
        return ser
    except serial.SerialException as e:
        print(f"Failed to open serial port: {e}")
        return None

ser = open_serial()
if ser is None:
    print("Exiting due to serial port failure")
    exit(1)

# Data storage
times = []
temps = []
start_time = time.time()
last_reconnect = 0

# CSV setup
try:
    csv_file = open(SAVE_FILE, 'w', newline='')
    writer = csv.writer(csv_file)
    writer.writerow(["Time (s)", "Temperature (C)"])
    csv_file.flush()
except IOError as e:
    print(f"CSV error: {e}")
    ser.close()
    exit(1)

# Plot setup
plt.ion()  # Enable interactive mode
plt.style.use('seaborn-v0_8')
fig, ax = plt.subplots()
line_data, = ax.plot([], [], 'bo-', label="Measured Temp")
line_fit, = ax.plot([], [], 'r-', label="Fitted Curve")
text_box = ax.text(0.02, 0.95, '', transform=ax.transAxes, fontsize=10,
                   verticalalignment='top', bbox=dict(boxstyle="round", fc="w"))
ax.set_xlabel("Time (s)")
ax.set_ylabel("Temperature (°C)")
ax.set_title("Newton's Cooling Law - Real-time Fit")
ax.grid(True)
ax.set_xlim(0, 60)
ax.set_ylim(20, 100)
ax.legend()

def update(frame):
    global times, temps, ser, last_reconnect
    print(f"Frame {frame}: Starting update, Data points: {len(times)}")  # Debug

    # Check serial port
    if ser is None or not ser.is_open:
        if time.time() - last_reconnect > 5:
            print(f"Frame {frame}: Serial port closed, attempting to reconnect")
            if ser:
                try:
                    ser.close()
                except serial.SerialException:
                    pass
            ser = open_serial()
            last_reconnect = time.time()
        print(f"Frame {frame}: No serial port, skipping read")
        fig.canvas.draw()
        fig.canvas.flush_events()
        return line_data, line_fit, text_box

    # Read serial data
    max_reads = 10
    read_count = 0
    try:
        while ser.in_waiting > 0 and read_count < max_reads:
            read_count += 1
            try:
                line = ser.readline().decode('utf-8').strip()
                print(f"Frame {frame}: Raw data: {line}")
                try:
                    temp = float(line)  # Parse raw float (e.g., "29.12")
                    t = time.time() - start_time
                    times.append(t)
                    temps.append(temp)
                    writer.writerow([t, temp])
                    csv_file.flush()
                    print(f"Frame {frame}: Time={t:.2f}s, Temp={temp:.2f}°C, Points={len(times)}")
                    # Update data plot
                    line_data.set_data(times, temps)
                    # Dynamically adjust axes
                    ax.set_xlim(0, max(times)+1 if times else 60)
                    ax.set_ylim(min(min(temps)-2, 20) if temps else 20, max(max(temps)+2, 100) if temps else 100)
                except ValueError as e:
                    print(f"Frame {frame}: Parse error: {e}, Line: {line}")
            except serial.SerialException as e:
                print(f"Frame {frame}: Serial read error: {e}")
                ser.close()
                ser = None
                break
    except Exception as e:
        print(f"Frame {frame}: Unexpected serial error: {e}")
        ser.close()
        ser = None

    # Curve fitting
    if len(times) > 5:  # Lowered threshold to test fitting earlier
        try:
            popt, _ = curve_fit(
                newton_cooling,
                np.array(times),
                np.array(temps),
                p0=[20, temps[0], 0.01],
                bounds=([15, temps[0]-10, 0], [30, temps[0]+10, 1])
            )
            T_env, T0, k = popt
            t_fit = np.linspace(min(times), max(times), 200)
            fit_vals = newton_cooling(t_fit, T_env, T0, k)
            line_fit.set_data(t_fit, fit_vals)
            text_box.set_text(
                f"T_env = {T_env:.2f} °C\n"
                f"T0 = {T0:.2f} °C\n"
                f"k = {k:.4f} 1/s\n"
                f"t½ = {np.log(2)/k:.2f} s"
            )
            print(f"Frame {frame}: Curve fitted, T_env={T_env:.2f}, T0={T0:.2f}, k={k:.4f}")
        except RuntimeError as e:
            print(f"Frame {frame}: Curve fit error: {e}")

    # Force full redraw
    fig.canvas.draw()
    fig.canvas.flush_events()
    print(f"Frame {frame}: Update complete")
    return line_data, line_fit, text_box

# Create animation and keep reference
try:
    anim = FuncAnimation(fig, update, interval=200, cache_frame_data=False, blit=False)  # Disable blit for testing
    plt.show(block=True)
except Exception as e:
    print(f"Animation error: {e}")
finally:
    print("Cleaning up resources")
    csv_file.close()
    if ser and ser.is_open:
        ser.close()