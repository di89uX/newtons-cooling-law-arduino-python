# Newton's Cooling Law - Arduino + Python Real-Time Experiment

## Overview
This project uses an Arduino + DS18B20 temperature sensor to measure the cooling curve of an object in real time.  
Python is used for live plotting and curve fitting to Newton's cooling law.

## Newton's Cooling Law
The temperature decay is modeled as:
T(t) = T_env + (T0 - T_env) * exp(-k * t)

Where:
- T_env: Ambient temperature
- T0: Initial temperature
- k: Cooling constant (1/s)

## Features
- Real-time temperature acquisition via Arduino
- Live matplotlib plot with data + fitted curve
- Continuous estimation of T_env, T0, and k
- Data saved to CSV

## Hardware
- Arduino Uno
- DS18B20 temperature sensor
- 4.7kΩ pull-up resistor

## Setup
### 1. Arduino
Upload the code from `Arduino_Code/newtons_cooling.ino` to your Arduino.

### 2. Python
Install dependencies:
```bash
pip install -r requirements.txt

