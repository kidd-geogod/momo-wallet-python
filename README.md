# momo-wallet-python
A python GUI application simulating a mobile money wallet with OOP principles
# 📱 MoMo Wallet - Python GUI Application

A desktop-based Mobile Money (MoMo) wallet simulator built with Python. This project was developed as a Level 200 lab assignment to demonstrate proficiency in Object-Oriented Programming (OOP), GUI development with `tkinter`, and data persistence using `json`.

## 📖 Overview

The application simulates a basic mobile money system where users can manage personal or merchant accounts. It features a clean graphical user interface, real-time balance updates, transaction histories, and robust error handling. 

## ✨ Features

* **Object-Oriented Architecture:** Utilizes classes, inheritance, and polymorphism.
* **Personal & Merchant Accounts:** Personal accounts have no transaction fees, while Merchant accounts automatically calculate and deduct a 1% fee on outgoing funds.
* **Data Persistence:** Automatically saves all account data and transaction histories to a `momo_data.json` file upon closing, and reloads them on startup.
* **Transaction History:** A dynamic table (Treeview) that displays the date, transaction type, amount, fees, resulting balance, and notes for every action.
* **Custom Error Handling:** Implements a custom `InsufficientFundsError` exception to prevent the app from crashing and display user-friendly error messages.

## 🚀 Extension Challenges Completed

To go beyond the base requirements of the lab, the following features were also implemented:

* 🔐 **PIN Protection:** Every account is secured with a 4-digit PIN. Users are prompted to enter their PIN before making withdrawals, sending money, or buying airtime.
* 👤 **Register New Account:** Users can create brand new Personal or Merchant accounts directly from the UI using a pop-up window. The system validates that the phone number doesn't already exist.
* 📞 **Airtime Purchase:** Added a dedicated button to buy airtime. This logs a withdrawal transaction with a specific "Airtime" type and note, simulating a real telecom service.
* 💾 **Backward Compatibility:** The save/load logic is robust enough to handle older JSON files that might not have a PIN saved, automatically assigning a default PIN (`1234`).

## 🛠️ Prerequisites

* Python 3.x installed on your machine.
* `tkinter` (This is included by default with standard Python installations on Windows and macOS. Linux users may need to install it via `sudo apt-get install python3-tk`).

## 🏃‍♂️ How to Run

1. Clone this repository to your local machine:
   ```bash
   git clone https://github.com/YourUsername/MoMo-Wallet-App.git
