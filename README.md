# Performance Analysis of Electrical Machines

An interactive, menu-driven Python CLI simulation and calculator for **Motors**, **Generators**, and **Transformers**, built using **Object-Oriented Programming (OOP)** principles.

---

## Overview

This project models core electrical machines and computes key operational parameters—including **input/output power**, **efficiency**, **power loss**, **induced EMF**, **slip**, and **voltage regulation**—while allowing side-by-side efficiency comparisons between two machines.

### OOP Concepts Demonstrated
* **Encapsulation:** Machine parameters (`voltage`, `current`, `power_factor`, `V1`, `V2`, losses) and calculation routines are bundled within dedicated classes and `@dataclass` containers (`MachineSummary`).
* **Inheritance:**
  * `ElectricalMachine` → `DCMachine`, `ACMachine`, `InductionMachine`
  * `Transformer` → `SinglePhaseTransformer`, `ThreePhaseTransformer`, `AutoTransformer`
  * `GeneratorCalculator` → `DCGenerator`, `ACGenerator`, `InductionGenerator`
* **Polymorphism & Method Overriding:** Subclasses redefine parent behaviors (e.g., `efficiency()` in `SinglePhaseTransformer` supporting core + copper losses, and `output_power()` in `AutoTransformer` adjusted by voltage ratio).
* **Abstraction & Exception Handling:** Internal equations are abstracted behind clean methods, backed by input validation helpers (`read_float`, `read_positive_int`) and `try-except` error handling.

---

## Repository Structure

```text
Performance-Analysis-of-Electrical-Machines/
├── oopsproj.py             # Main CLI application and OOP machine models
├── docs/
│   └── oops_proj1.pdf      # Project presentation slides & sample execution output
├── requirements.txt        # Python version & dependency notes (Standard Library only)
├── LICENSE                 # MIT License
├── .gitignore              # Git ignore rules for Python and IDE files
└── README.md               # Project documentation
```

---

## Features & Menu Modules

1. **Single Machine Calculator (`DCMachine`, `ACMachine`, `InductionMachine`)**
   * Input Power ($V \cdot I \cdot \cos\phi$) and Output Power
   * Efficiency (%) and Power Loss (W)
   * Current calculation ($P / V$)
   * Machine-specific calculations: DC EMF, AC RMS EMF ($4.44 \cdot f \cdot \Phi_m \cdot N$), and Induction Motor Slip
2. **Transformer Calculator (`SinglePhaseTransformer`, `ThreePhaseTransformer`, `AutoTransformer`)**
   * **Single-Phase:** Input/output power, ideal & loss-inclusive efficiency (core + copper losses), and EMF equation estimation
   * **Three-Phase:** Line voltage/current parameters and Star/Delta connection mode reporting
   * **Auto-Transformer:** Voltage regulation (%) and ratio-adjusted output power
3. **Generator Calculator (`DCGenerator`, `ACGenerator`, `InductionGenerator`)**
   * Power, loss, current, and efficiency calculations
   * DC Generator EMF ($E = \frac{P \Phi N Z}{60 A}$), AC Generator per-phase EMF ($E = 4.44 f \Phi T$), and Induction Generator percentage slip
4. **Compare Two Machines**
   * Side-by-side summary (`MachineSummary`) and efficiency comparison for two Motors, two Generators, or two Transformers

---

## Getting Started

### Prerequisites
* **Python 3.7+** (No external third-party packages required)

### Run Locally
```bash
git clone https://github.com/harithakanthakumar/Performance-Analysis-of-Electrical-Machines.git
cd Performance-Analysis-of-Electrical-Machines
python oopsproj.py
```

---

## Documentation
See [`docs/oops_proj1.pdf`](docs/oops_proj1.pdf) for the full project presentation covering class diagrams, OOP mappings, and sample terminal outputs.

---

## License
This project is licensed under the [MIT License](LICENSE).
