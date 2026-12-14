<div align="center">

# 🛡️ ScamCall Guardian

### On-device, regional-language, family-linked protection against phone scams

*Digital-arrest · Fake KYC · "Parcel has drugs" · Remote-access fraud*

![Track](https://img.shields.io/badge/Track-FinTech%20%26%20Commerce-blue?style=for-the-badge)
![Event](https://img.shields.io/badge/iQOO-Builders%20Cup%20India-orange?style=for-the-badge)
![Privacy](https://img.shields.io/badge/Privacy-100%25%20On--Device-brightgreen?style=for-the-badge)
![Languages](https://img.shields.io/badge/Languages-EN%20%7C%20HI%20%7C%20MR-purple?style=for-the-badge)
![Demo](https://img.shields.io/badge/Demo-Streamlit-red?style=for-the-badge&logo=streamlit)

</div>

---

## 📑 Table of Contents

1. [🎯 The Problem](#-the-problem)
2. [💡 The Solution](#-the-solution)
3. [✨ Key Features](#-key-features)
4. [🎬 Demo Walkthrough](#-demo-walkthrough)
5. [🧠 How It Works](#-how-it-works)
6. [⚖️ Scoring Model](#️-scoring-model)
7. [📱 Android Architecture](#-android-architecture)
8. [🔒 Privacy by Design](#-privacy-by-design)
9. [🚀 Quick Start](#-quick-start)
10. [📂 Project Structure](#-project-structure)
11. [🏆 Hackathon Criteria Mapping](#-hackathon-criteria-mapping)
12. [💰 Business Model](#-business-model)
13. [⚠️ Honest Limitations](#️-honest-limitations)
14. [🗺️ Roadmap](#️-roadmap)
15. [👥 Team](#-team)

---

## 🎯 The Problem

Phone fraud is one of the fastest-growing financial crimes in India. Scammers pretend to be **CBI, police, RBI, customs or bank staff** and use fear to make victims act before they think.

| 😨 Scam | 🗣️ What the caller says | 💥 What the victim loses |
|---|---|---|
| **Digital arrest** | "You are under digital arrest. Don't tell anyone." | Life savings moved to a "safe account" |
| **Fake KYC** | "Your account will be blocked today." | OTP / UPI PIN shared, account drained |
| **Parcel with drugs** | "A parcel in your name contains drugs." | "Clearance fine" paid by transfer |
| **Remote-access fraud** | "Install AnyDesk so our officer can help." | Full control of the phone and banking apps |

**Who suffers most?** 👵👴 Elders and people who do not speak English. Most warnings are in English, arrive *after* the money is gone, and need an internet connection.

---

## 💡 The Solution

**ScamCall Guardian** is an Android app that listens to a suspicious call **on speaker, fully on the phone**, and warns the user **in real time in Hindi, Marathi or English**.

> 🧩 It does not just match keywords. It detects the **pressure pattern** every scam shares, so it still works when scammers change their words.

```
📞 Suspicious call ➜ 🎙️ On-device listening ➜ 🧠 Pattern + phone-signal scoring
        ➜ 🚨 Big red warning in your language ➜ 👨‍👩‍👧 Silent alert to family
```

---

## ✨ Key Features

### 1️⃣ 🧠 Pressure-Pattern Detection
Six behaviours that almost every scam call contains:

| Icon | Pattern | Examples |
|---|---|---|
| ⏱️ | **Urgency** | "right now", "immediately", "अभी", "ताबडतोब" |
| 🤫 | **Secrecy** | "don't tell anyone", "किसी को मत बताना", "कोणाला सांगू नका" |
| 👮 | **Fake authority** | CBI, police, RBI, customs, "पुलिस", "पोलीस" |
| 💸 | **Money / OTP ask** | transfer, safe account, OTP, UPI PIN |
| ⚠️ | **Threat / arrest** | arrest, warrant, jail, drugs, "वारंट" |
| 🖥️ | **Remote-access push** | AnyDesk, TeamViewer, "download", "स्क्रीन शेयर" |

### 2️⃣ 📱 Phone-Signal Fusion
A call alone is not enough. The app also watches what the **phone** is doing:

| Signal | Boost |
|---|---|
| 🖥️ Remote-access app opened during the call | **+20** |
| 🏦 UPI / banking app opened during the call | **+15** |
| 📵 Caller not in contacts | **+10** |
| ⏳ Call longer than 10 minutes | **+5** |

### 3️⃣ 🚨 Full-Screen Warning in Your Language
Four levels: 🟢 **Safe** · 🟡 **Suspicious** · 🟠 **High risk** · 🔴 **Critical**, each with a clear message in **English, हिन्दी and मराठी**.

### 4️⃣ 👨‍👩‍👧 Family Guardian Loop
At a high score (or with one tap) a silent alert goes to a trusted relative:

> *"🚨 Papa may be on a scam call right now (digital arrest, risk 92/100). Please call immediately."*

The family member can step in **while the call is still happening**. This is the emotional core of the product.

### 5️⃣ 🔒 Zero-Cloud Privacy
No audio uploaded, no recording saved, no server needed.

---

## 🎬 Demo Walkthrough

This repo ships a **Streamlit simulation** of the full experience.

| Tab | What you can do |
|---|---|
| 📞 **Live Call Demo** | Play 4 scripted calls in 3 languages. Watch the transcript, the colour-highlighted pressure phrases, the live risk meter, the red overlay and the family alert. |
| 🧪 **Analyze Any Text** | Paste any message or transcript and get a score, a highlighted breakdown and a bar chart. |
| 🧠 **How It Works** | Pipeline diagram, scoring weights and the Android building blocks. |
| 🚀 **Roadmap & Limits** | What is real today and what comes next. |

### 🎯 Suggested 60-second demo script

1. Open **Live Call Demo** → choose **🚔 Digital Arrest** → language **हिन्दी**.
2. Press **▶️ Play call** and watch the meter climb from 🟢 to 🔴.
3. Turn on **🖥️ Remote-access app** and **🏦 UPI app** in the sidebar and replay. The score jumps.
4. Show the **Family Guardian Loop** card and click the WhatsApp button.
5. Switch to **✅ Genuine delivery call** and show it stays 🟢 **SAFE**. This proves it does not cry wolf.

---

## 🧠 How It Works

```mermaid
flowchart LR
    A[🎙️ Microphone<br/>call on speaker] --> B[🗣️ On-device STT<br/>Vosk / Whisper-tiny]
    B --> C[📏 Rules engine<br/>6 pressure patterns]
    B --> D[🧠 Small quantised LLM<br/>refines every 5-8 s]
    E[📱 Phone signals<br/>UsageStatsManager] --> F
    C --> F[🎯 Risk score 0-100]
    D --> F
    F --> G[🚨 Red overlay<br/>HI / MR / EN]
    F --> H[👨‍👩‍👧 Family alert<br/>SMS / WhatsApp]
```

**Two-speed design** ⚡:
- 📏 The **rules engine** gives an instant score in milliseconds.
- 🧠 The **small LLM** refines it in the background every few seconds. This keeps battery, heat and memory low.

---

## ⚖️ Scoring Model

| Pattern | Weight |
|---|---|
| ⏱️ Urgency | 15 |
| 🤫 Secrecy | 20 |
| 👮 Fake authority | 20 |
| 💸 Money / OTP ask | 20 |
| ⚠️ Threat / arrest | 15 |
| 🖥️ Remote-access push | 10 |

**Formula** 🧮

```
pattern_points = min(distinct_phrases, 2) / 2 × weight / 0.8
text_score     = min(100, Σ pattern_points)
final_score    = min(100, text_score + phone_signal_boost)
```

Two *distinct* phrases from a pattern earn its full weight, one earns half. Repeating the same phrase does not inflate the score.

| Score | Level | Action |
|---|---|---|
| 0–29 | 🟢 Safe | No alert |
| 30–59 | 🟡 Suspicious | Gentle warning: "don't share OTP/PIN" |
| 60–79 | 🟠 High risk | Strong warning: "don't install apps or send money" |
| 80–100 | 🔴 Critical | Full-screen red alert + family alert |

---

## 📱 Android Architecture

The Streamlit demo mirrors this planned Android stack:

| Feature | 🤖 Android building block |
|---|---|
| 🎙️ Listen to the call | Foreground service + `AudioRecord` (speaker mode / Live Listen) |
| 🗣️ Speech to text | Vosk (Hindi, English) or Whisper-tiny, fully on-device |
| 📏 Pattern scoring | Kotlin rules engine |
| 🧠 Pattern refinement | Quantised Gemma / Qwen 0.5–1B via MediaPipe LLM Inference or llama.cpp |
| 📱 App-usage signals | `UsageStatsManager` (one-time "Usage access" grant) |
| 🚨 Red warning | `SYSTEM_ALERT_WINDOW` overlay or full-screen notification |
| 👨‍👩‍👧 Family alert | SMS / WhatsApp intent to a saved contact |

🔑 **Permissions** (asked once in an onboarding screen): microphone · notifications · usage access · overlay · contacts.

---

## 🔒 Privacy by Design

- 🚫 **No cloud.** Speech recognition and scoring run on the phone.
- 🗑️ **No recordings saved.** Audio is processed in memory and discarded.
- 👤 **Minimal alert.** The family message contains only the risk level, not the conversation.
- 🛜 **Works offline**, which also means it works in weak-network areas.

---

## 🚀 Quick Start

### ✅ Prerequisites
- 🐍 Python 3.9+

### ▶️ Run the demo

```bash
# 1. Go to the project folder
cd scamcall-guardian

# 2. (Optional) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch
streamlit run app.py
```

Open **http://localhost:8501** 🎉

### 🧪 Try it yourself
- Paste your own text in **🧪 Analyze Any Text**.
- Change the **warning language** in the sidebar.
- Move the **auto-alert threshold** to see the Family Guardian Loop trigger earlier or later.

---

## 📂 Project Structure

```
scamcall-guardian/
├── app.py             # 🖥️ Streamlit demo + rules engine + scripted calls
├── requirements.txt   # 📦 Dependencies
└── README.md          # 📘 You are here
```

Inside `app.py`:

| Section | Purpose |
|---|---|
| `PATTERNS` / `scan()` | 📏 Multilingual regex rules engine |
| `cat_points()` / `text_score()` | 🧮 Scoring formula |
| `SIGNALS` / `signal_boost()` | 📱 Simulated phone-signal fusion |
| `WARN` | 🌐 Warning text in 3 languages |
| `SCENARIOS` | 📞 Scripted calls (3 scams + 1 genuine) in 3 languages |
| UI helpers | 🎨 Transcript, meter, overlay, family card |

---

## 🏆 Hackathon Criteria Mapping

### Round 1: the idea

| Criterion | Points | 🛡️ How ScamCall Guardian fits |
|---|---|---|
| Innovation | 25 | Behaviour-based detection, phone-signal fusion, family loop, offline regional languages |
| Mobile relevance | 25 | Mic, on-device speech and LLM, app-usage signals, overlay, notifications |
| Feasibility | 25 | Existing small models, standard Android APIs, no special hardware |
| Real-world impact | 25 | Digital-arrest and KYC scams hit elders hardest and cost families their savings |

### The Final

| Criterion | Points | 🛡️ Plan |
|---|---|---|
| Working solution on the iQOO 16 | 30 | Live scripted scam call → real-time warning → family alert |
| Use of AI and the phone | 20 | On-device STT + small LLM + mic + app-usage + overlay |
| HackTracker performance | 10 | Quantised model, LLM runs every 5–8 s, rules-first design for low battery and heat |
| Innovation and track fit | 15 | Protects the UPI / bank transaction itself |
| Business viability | 15 | Family subscription + bank / UPI / telco partnerships |
| Pitch | 10 | Real story of an elder losing savings, then the app stopping it in 5 seconds |

---

## 💰 Business Model

| 💼 Channel | 💡 How it earns |
|---|---|
| 👨‍👩‍👧 **Family plan** | ₹49 / month for up to 4 protected phones |
| 🏦 **Banks and UPI apps** | Licence the scoring SDK to warn users before a risky transfer |
| 📡 **Telcos** | Fraud-protection add-on for subscribers |
| 🏛️ **Government / NGOs** | Awareness and protection programmes for senior citizens |

---

## ⚠️ Honest Limitations

Good engineering means being clear about what is and isn't done:

- 🖥️ This repo's demo is a **simulation with text transcripts**. Real speech-to-text lives in the Android app.
- 📞 Android restricts third-party access to call audio on many phones, so the MVP relies on **speaker mode / Live Listen**. Full in-call integration needs telco or OEM partnership.
- 🗣️ **Marathi offline speech recognition** is the weakest link. Hindi and English are safest for live demos. Marathi *warnings* work everywhere because they are text.
- 📏 The rules are a **starting point** and must be tuned on real, consented call data to control false positives and false negatives.
- ⚖️ The tool is an **aid, not a guarantee**. Users should still never share OTPs or transfer money under pressure.

---

## 🗺️ Roadmap

- [x] 🖥️ Streamlit simulation with scripted calls in 3 languages
- [x] 📏 Multilingual pressure-pattern rules engine
- [x] 👨‍👩‍👧 Family Guardian Loop (simulated)
- [ ] 📱 Android MVP (Kotlin): mic capture + Vosk + rules engine
- [ ] 🧠 Quantised LLM refinement with battery / heat profiling
- [ ] 🚨 Overlay warning and onboarding for permissions
- [ ] 🏦 Bank / UPI SDK for pre-transfer warnings
- [ ] 🌍 More languages: Tamil, Telugu, Bengali, Kannada
- [ ] 📡 Telco integration for true in-call detection

---

## 👥 Team

| 👤 Name | 🧩 Role |
|---|---|
| _Your name_ | Android / AI |
| _Teammate_ | Product / Pitch |

---

<div align="center">

**🛡️ Built for the iQOO Builders Cup · India Edition**

*Because the best time to stop a scam is while the call is still on.* 📞

</div>
