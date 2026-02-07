# 🧩 Multi-Stage CTF Challenge

A beginner-friendly **Capture The Flag (CTF)** challenge designed to introduce players to multiple cybersecurity domains through a guided, progressive flow.

This CTF is built using **Flask** and deployed on **AWS EC2**, simulating a real-world investigation-style challenge.

---

## 🚩 Challenge Overview

The CTF consists of **three stages**, where each stage unlocks the next:

### 🕵️ Stage 1 — Network Forensics
- Analyze a provided **PCAP file**
- Extract a hidden key embedded in network traffic
- Learn basic packet inspection concepts

### 🔐 Stage 2 — Cryptography
- Decode layered obfuscation using:
  - ROT13
  - Base64
- Hints are derived from the previous stage’s output

### 🌐 Stage 3 — Web Exploitation (Final)
- Exploit a deliberately vulnerable login page
- Demonstrates basic **SQL Injection**
- Successful exploitation reveals the final flag

---

## 🛠 Tech Stack

- **Python 3**
- **Flask**
- **SQLite**
- **Gunicorn**
- **Nginx**
- **AWS EC2 (Ubuntu)**

---

## 🚀 Running Locally

```bash
git clone https://github.com/YOUR_USERNAME/multi-stage-ctf.git
cd multi-stage-ctf

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python app.py
