# ⚡ MCB-VISION
### INTELLIGENT VIRTUAL MCB SHORT-CIRCUIT TESTING & ANALYSIS SYSTEM

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&height=280&color=0:050816,30:111827,65:7C2D12,100:F97316&text=MCB-VISION&fontSize=76&fontColor=FFFFFF&fontAlignY=38&desc=INTELLIGENT%20ELECTRICAL%20TESTING%20%7C%20VIRTUAL%20ENGINEERING%20%7C%20AI%20DIAGNOSTICS&descAlignY=60&descSize=13&animation=fadeIn" width="100%"/>

<br/>

<img src="https://readme-typing-svg.herokuapp.com?font=JetBrains+Mono&weight=700&size=19&duration=2500&pause=700&color=FF8A3D&center=true&vCenter=true&width=850&lines=SIMULATE+HIGH-CURRENT+BEHAVIOUR.;VISUALIZE+ELECTRICAL+PHENOMENA.;ANALYZE+MCB+RESPONSE+WITH+AI.;ENGINEERED+FOR+INTELLIGENT+TESTING." alt="Animated MCB-VISION introduction"/>

<br/><br/>

**A New Perspective on Electrical Circuit Breaker Testing.**

*From virtual electrical simulation to intelligent diagnostics and interactive digital twins.*

<br/>

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![XGBoost](https://img.shields.io/badge/XGBoost-AI%20Engine-orange?style=for-the-badge)](https://xgboost.readthedocs.io/)
[![Three.js](https://img.shields.io/badge/Three.js-000000?style=for-the-badge&logo=threedotjs&logoColor=white)](https://threejs.org/)
[![ESP32](https://img.shields.io/badge/ESP32--S3-303030?style=for-the-badge&logo=espressif&logoColor=white)](https://www.espressif.com/)
[![Status](https://img.shields.io/badge/Project-Engineering%20Prototype-FF6B35?style=for-the-badge)](#)

<br/>

<a href="#-the-vision">THE VISION</a> ·
<a href="#-system-architecture">ARCHITECTURE</a> ·
<a href="#-digital-twin">DIGITAL TWIN</a> ·
<a href="#-ai-diagnostics">AI ENGINE</a> ·
<a href="#-getting-started">GET STARTED</a>

<br/>

<img src="https://img.shields.io/github/stars/Kavinesh2008?style=social" alt="GitHub profile stars"/>

</div>

---

## ◈ 01 — THE VISION

<div align="center">

# What if electrical testing could be experienced virtually?

</div>

Miniature Circuit Breakers (MCBs) are essential protective devices in electrical distribution systems. Their ability to interrupt abnormal current conditions is critical to electrical safety.

Understanding their response involves more than observing whether a breaker trips. Engineers need to examine electrical parameters, current behaviour, response time, energy characteristics, and test outcomes.

**MCB-VISION brings these engineering concepts together in one intelligent virtual testing environment.**

It combines:

- ⚡ Virtual electrical test simulation.
- 📐 Electrical parameter calculations.
- 📈 Waveform visualization and analysis.
- 🧠 XGBoost-powered diagnostic classification.
- 🏭 Interactive 3D Digital Twin visualization.
- 📊 Test history and result analysis.
- 📄 Automated test reporting.
- 🔌 ESP32-S3-based low-voltage control demonstration.

> **Our mission:** Make complex MCB testing behaviour easier to simulate, visualize, analyze, and understand.

---

## ◈ 02 — EXPERIENCE THE SYSTEM

<div align="center">

### ONE PLATFORM. MULTIPLE ENGINEERING PERSPECTIVES.

</div>

| ENGINEERING LAYER | WHAT IT DOES |
|:---|:---|
| ⚡ Virtual Test Engine | Simulates electrical test conditions and derives test parameters. |
| 📐 Electrical Analysis | Calculates impedance, reactance, power factor and current-related quantities. |
| 📈 Waveform Engine | Visualizes electrical waveform behaviour. |
| 🧠 AI Intelligence | Classifies test behaviour using an XGBoost model. |
| 🏭 Digital Twin | Visualizes the virtual electrical testing setup and component states. |
| 📊 Test Management | Maintains test records and presents historical results. |
| 📄 Reporting | Generates structured test reports. |
| 🔌 Embedded Control | Demonstrates low-voltage test-control sequencing using ESP32-S3. |

---

## ◈ 03 — SYSTEM ARCHITECTURE

<div align="center">

### THE ENGINE BEHIND MCB-VISION

*From test configuration to engineering intelligence.*

</div>

```mermaid
flowchart TB
    A["🖥️ Dashboard / HMI"]
    B["⚙️ Virtual Test Engine"]
    C["⚡ Electrical Parameter Engine"]
    D["📈 Waveform Analysis"]
    E["🧠 XGBoost AI Diagnostics"]
    F["🏭 3D Digital Twin"]
    G["📊 Test History"]
    H["📄 Report Generation"]

    A --> B
    B --> C
    C --> D
    C --> E
    B --> F
    D --> G
    E --> G
    F --> G
    G --> H

    classDef interface fill:#172554,stroke:#60A5FA,color:#fff,stroke-width:2px
    classDef engine fill:#7C2D12,stroke:#FB923C,color:#fff,stroke-width:2px
    classDef intelligence fill:#312E81,stroke:#A78BFA,color:#fff,stroke-width:2px
    classDef output fill:#064E3B,stroke:#34D399,color:#fff,stroke-width:2px

    class A interface
    class B,C engine
    class D,E,F intelligence
    class G,H output
```

### The embedded control layer

The ESP32-S3 demonstration is designed as a separate low-voltage control layer.

```mermaid
flowchart LR
    A["ESP32-S3"]
    B["Relay Module"]
    C["K1 Contactor Coil"]
    D["Control Demonstration"]

    A --> B --> C --> D

    style A fill:#172554,stroke:#60A5FA,color:#fff
    style B fill:#312E81,stroke:#A78BFA,color:#fff
    style C fill:#7C2D12,stroke:#FB923C,color:#fff
    style D fill:#064E3B,stroke:#34D399,color:#fff
```

The embedded control demonstration and virtual electrical simulation are distinct layers. The ESP32-S3 does not generate or measure the simulated high short-circuit current.

---

## ◈ 04 — THE VIRTUAL ELECTRICAL ENGINE

<div align="center">

### WHERE ELECTRICAL THEORY BECOMES VISUAL

</div>

MCB-VISION uses a virtual electrical model to represent the behaviour of a test circuit.

### Virtual test circuit

```mermaid
flowchart LR
    A["⚡ Virtual High-Current Source"]
    B["Resistance Bank"]
    C["Inductance Bank"]
    D["K1 Contactor"]
    E["MCB"]
    F["Return Path"]

    A --> B --> C --> D --> E --> F

    style A fill:#7C2D12,stroke:#FB923C,color:#fff
    style B fill:#172554,stroke:#60A5FA,color:#fff
    style C fill:#172554,stroke:#60A5FA,color:#fff
    style D fill:#312E81,stroke:#A78BFA,color:#fff
    style E fill:#064E3B,stroke:#34D399,color:#fff
    style F fill:#1F2937,stroke:#94A3B8,color:#fff
```

### Electrical calculations

**01. Inductive Reactance**

\[
X_L = 2\pi fL
\]

Represents the opposition offered by inductance to alternating current.

**02. Circuit Impedance**

\[
Z = \sqrt{R^2 + X_L^2}
\]

Represents the combined opposition of resistance and inductive reactance in a simple series R-L circuit.

**03. Power Factor**

\[
PF = \frac{R}{Z}
\]

Represents the ratio of resistance to impedance in the simplified series R-L model.

**04. Peak Current**

\[
I_{peak} = \sqrt{2}\times I_{RMS}
\]

Represents the maximum instantaneous value of a sinusoidal current.

**05. Current Squared Time**

\[
I^2t = I^2 \times t
\]

Represents a current-related energy characteristic used in electrical protection analysis.

### Understanding the important parameters

| PARAMETER | ENGINEERING SIGNIFICANCE |
|:---|:---|
| Rated Current | Nominal current rating of the MCB. |
| Test Multiplier | Defines the simulated test-current multiple. |
| RMS Current | Effective current value. |
| Peak Current | Maximum instantaneous current. |
| Trip Time | Time associated with the modeled MCB response. |
| Impedance | Total opposition in the simplified R-L circuit. |
| Power Factor | Describes the resistive component relative to impedance. |
| I²t | Current squared multiplied by time. |

---

## ◈ 05 — THE DIGITAL TWIN

<div align="center">

# BEYOND NUMBERS. SEE THE SYSTEM.

*An interactive engineering representation of the virtual testing environment.*

</div>

The Digital Twin provides a visual representation of the virtual electrical testing setup, allowing users to understand the relationship between components and observe test-state changes.

### Components represented

| COMPONENT | ROLE |
|:---|:---|
| ⚡ Virtual Test Source | Represents the simulated electrical source. |
| R Bank | Represents circuit resistance. |
| XL Bank | Represents inductive reactance. |
| K1 Contactor | Represents switching and contactor state. |
| MCB | Represents the circuit-breaker response. |
| Electrical Path | Visualizes the modeled circuit connection. |

### What makes the Digital Twin useful?

- Visual representation of the electrical test arrangement.
- Component-level identification.
- Interactive 3D viewing.
- Test-state visualization.
- Visual representation of switching and trip events.
- Better understanding of the relationship between electrical components.

```mermaid
stateDiagram-v2
    [*] --> READY
    READY --> TESTING: Start test
    TESTING --> TRIPPED: Trip response
    TESTING --> FAULT: Timeout / abnormal condition
    TRIPPED --> READY: Reset
    FAULT --> READY: Reset
```

**The Digital Twin is connected to the software test state.** It visualizes the modeled behaviour rather than independently measuring physical electrical quantities.

---

## ◈ 06 — AI DIAGNOSTICS

<div align="center">

### INTELLIGENCE MEETS ELECTRICAL ENGINEERING

<img src="https://img.shields.io/badge/AI%20ENGINE-XGBoost-EC6B23?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/LEARNING-GRADIENT%20BOOSTING-4338CA?style=for-the-badge"/>

</div>

MCB-VISION integrates an **XGBoost classification model** to analyze electrical test characteristics and classify test behaviour.

XGBoost is an ensemble learning algorithm based on gradient-boosted decision trees. It builds trees sequentially to improve predictive performance.

### Diagnostic classes

| CLASS | INTERPRETATION |
|:---|:---|
| 🟢 NORMAL | Behaviour similar to normal examples in the training dataset. |
| 🟠 ABNORMAL | Behaviour that differs from expected normal patterns. |
| 🔴 FAIL | Behaviour matching fail-labelled patterns in the training dataset. |

### AI analysis workflow

```mermaid
flowchart TD
    A["Electrical Test Parameters"]
    B["Feature Preparation"]
    C["Trained XGBoost Model"]
    D["Classification"]
    E["NORMAL"]
    F["ABNORMAL"]
    G["FAIL"]
    H["Diagnostic Presentation"]

    A --> B --> C --> D
    D --> E
    D --> F
    D --> G
    E --> H
    F --> H
    G --> H

    style C fill:#312E81,stroke:#A78BFA,color:#fff
    style E fill:#065F46,stroke:#34D399,color:#fff
    style F fill:#9A3412,stroke:#FB923C,color:#fff
    style G fill:#991B1B,stroke:#F87171,color:#fff
```

### Why AI?

- Analyzes multiple electrical features together.
- Identifies patterns in generated training data.
- Provides classification-based diagnostic support.
- Complements conventional electrical calculations.
- Helps users interpret test behaviour.

> AI classification is a diagnostic aid, not a replacement for electrical protection standards or physical laboratory testing. A FAIL prediction is not proof that a physical MCB is defective.

---

## ◈ 07 — WAVEFORM INTELLIGENCE

<div align="center">

### UNDERSTAND THE BEHAVIOUR OF ALTERNATING CURRENT

</div>

Waveform visualization helps users understand the time-dependent behaviour of electrical quantities.

For a sinusoidal waveform:

\[
v(t) = V_{peak}\sin(2\pi ft)
\]

Where:

- \(V_{peak}\) is the peak voltage.
- \(f\) is the frequency.
- \(t\) is time.

### Waveform analysis helps visualize

- AC waveform characteristics.
- RMS and peak relationships.
- Electrical signal behaviour during a test.
- The relationship between frequency and waveform period.
- Changes associated with the virtual test scenario.

The purpose is to make electrical behaviour easier to interpret instead of relying only on numerical outputs.

---

## ◈ 08 — TESTING WORKFLOW

<div align="center">

### FROM CONFIGURATION TO FINAL REPORT

</div>

```mermaid
flowchart TD
    A["01 · Configure MCB"]
    B["02 · Define Test Parameters"]
    C["03 · Start Virtual Test"]
    D["04 · Execute Electrical Model"]
    E["05 · Calculate Test Quantities"]
    F["06 · Visualize Waveforms"]
    G["07 · Update Digital Twin"]
    H["08 · Run AI Diagnostics"]
    I["09 · Store Test Result"]
    J["10 · Generate Report"]

    A --> B --> C --> D --> E
    E --> F
    E --> G
    E --> H
    F --> I
    G --> I
    H --> I
    I --> J

    style A fill:#172554,stroke:#60A5FA,color:#fff
    style C fill:#7C2D12,stroke:#FB923C,color:#fff
    style H fill:#312E81,stroke:#A78BFA,color:#fff
    style J fill:#064E3B,stroke:#34D399,color:#fff
```

Each stage contributes to a more understandable and structured testing experience.

---

## ◈ 09 — FEATURE MATRIX

<div align="center">

### ENGINEERED TO BRING MULTIPLE CAPABILITIES TOGETHER

</div>

| FEATURE | CAPABILITY |
|:---|:---|
| ⚡ Virtual Testing | Simulated MCB test execution |
| 🔧 MCB Configuration | Test configuration and electrical parameters |
| 📐 Electrical Engine | Resistance, reactance, impedance and related calculations |
| 📈 Waveform Analysis | Electrical waveform visualization |
| 🏭 3D Digital Twin | Interactive virtual equipment representation |
| 🧠 AI Diagnostics | XGBoost-based classification |
| 📊 Test History | Recorded test-result exploration |
| 📄 Report Generation | Structured testing reports |
| 🔌 Embedded Demonstration | ESP32-S3-based low-voltage control sequence |

---

## ◈ 10 — TECHNOLOGY CONSTELLATION

<div align="center">

### THE TECHNOLOGIES POWERING THE PLATFORM

<br/>

<img src="https://skillicons.dev/icons?i=python,cpp,html,css,js,git,github,vscode&theme=dark" alt="Technology stack"/>

<br/><br/>

| DOMAIN | TECHNOLOGY |
|:---|:---|
| Core Development | Python |
| Dashboard | Streamlit |
| Machine Learning | XGBoost |
| 3D Visualization | Three.js |
| Embedded Control | ESP32-S3 |
| Version Control | Git and GitHub |

</div>

---

## ◈ 11 — GETTING STARTED

### Requirements

- Python 3.x
- pip
- Git
- A modern web browser
- ESP32-S3 development environment (only for the embedded demonstration)

### Step 01 — Clone the repository

```bash
git clone <YOUR_MCB_VISION_REPOSITORY_URL>
```

### Step 02 — Enter the project directory

```bash
cd MCB_Vision
```

### Step 03 — Create a virtual environment

```bash
python -m venv venv
```

### Step 04 — Activate the environment

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 05 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 06 — Launch MCB-VISION

```bash
streamlit run dashboard.py
```

### Step 07 — Open the dashboard

```text
http://localhost:8501
```

---

## ◈ 12 — ENGINEERING DESIGN PRINCIPLES

MCB-VISION is built around the following principles:

**01 — Simulation before physical experimentation**

Explore modeled electrical behaviour in a virtual environment.

**02 — Visualization before complexity**

Present electrical concepts through understandable visual representations.

**03 — Intelligence with engineering context**

Combine AI-based classification with electrical parameter analysis.

**04 — Separation of control and simulation**

Keep the low-voltage embedded control demonstration distinct from the virtual high-current model.

**05 — Transparent diagnostic interpretation**

Present AI classifications as supporting information, not as conclusive physical test certification.

---

## ◈ 13 — IMPORTANT TECHNICAL SCOPE

MCB-VISION is an engineering prototype and virtual testing platform.

- High-current electrical behaviour is represented through software simulation.
- The virtual high-current source is not a physical current-generating device.
- The ESP32-S3 setup demonstrates low-voltage embedded control and does not generate or measure high short-circuit currents.
- The prototype is not an IEC-certified physical MCB testing instrument.
- AI predictions depend on the training data and model.
- A timeout indicates that the modeled response was not observed within the configured control window. It is not, by itself, proof of an MCB defect or an IEC trip-time assessment.

The project is intended for simulation, visualization, educational exploration, and prototype-level engineering analysis.

---

## ◈ 14 — FUTURE ENGINEERING POSSIBILITIES

The platform provides a foundation for further development.

- [ ] Expanded electrical simulation models.
- [ ] Advanced transient waveform analysis.
- [ ] More detailed Digital Twin component modelling.
- [ ] Improved AI model evaluation and explainability.
- [ ] Additional MCB characteristic analysis.
- [ ] Enhanced test comparison and reporting.
- [ ] Integration with validated physical measurement systems.
- [ ] More extensive standards-based test scenarios.
- [ ] Advanced engineering analytics.

---

## ◈ 15 — THE PEOPLE BEHIND THE ENGINEERING

<div align="center">

### BUILT WITH CURIOSITY. ENGINEERED WITH PURPOSE.

**Kavinesh M**

Computer Science and Engineering  
Sri Eshwar College of Engineering

<br/>

<a href="https://github.com/Kavinesh2008">
<img src="https://img.shields.io/badge/GitHub-Kavinesh2008-181717?style=for-the-badge&logo=github"/>
</a>

<br/><br/>

*Exploring the intersection of software engineering, artificial intelligence, and real-world engineering systems.*

</div>

---

<div align="center">

# ⚡ MCB-VISION

### SIMULATE THE ELECTRICAL WORLD. VISUALIZE THE RESPONSE. UNDERSTAND THE RESULT.

<br/>

<img src="https://readme-typing-svg.herokuapp.com?font=JetBrains+Mono&weight=600&size=16&duration=2800&pause=800&color=FB923C&center=true&vCenter=true&width=650&lines=ENGINEERING+MEETS+INTELLIGENCE.;EVERY+PARAMETER+TELLS+A+STORY.;EVERY+SIMULATION+BUILDS+UNDERSTANDING." alt="MCB-VISION closing animation"/>

<br/><br/>

<img src="https://capsule-render.vercel.app/api?type=waving&height=150&color=0:F97316,50:7C2D12,100:050816&section=footer" width="100%"/>

**© MCB-VISION | Intelligent Virtual Electrical Testing**

</div>
