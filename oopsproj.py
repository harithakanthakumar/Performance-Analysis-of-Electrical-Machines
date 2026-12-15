from dataclasses import dataclass
from typing import Optional
import sys

# ---------------- Base Classes ----------------
class ElectricalMachine:
    def __init__(self, voltage: Optional[float] = None, current: Optional[float] = None, power_factor: float = 1.0):
        self.voltage = voltage
        self.current = current
        self.power_factor = power_factor

    def input_power(self) -> Optional[float]:
        """Return input power in watts (V * I * pf). Returns None if inputs missing."""
        if self.voltage is None or self.current is None:
            return None
        return self.voltage * self.current * self.power_factor

    def output_power(self, efficiency_percent: float) -> Optional[float]:
        inp = self.input_power()
        if inp is None:
            return None
        return inp * (efficiency_percent / 100.0)

    @staticmethod
    def efficiency(output_power: float, input_power: float) -> Optional[float]:
        if input_power == 0:
            return None
        return (output_power / input_power) * 100.0

    @staticmethod
    def power_loss(input_power: float, output_power: float) -> float:
        return input_power - output_power

    @staticmethod
    def current_calc(power: float, voltage: float) -> Optional[float]:
        if voltage == 0:
            return None
        return power / voltage


# ---------------- Specific Machine Types ----------------
class DCMachine(ElectricalMachine):
    def emf(self, flux: float, speed: float, turns: int) -> float:
        """Simplified DC EMF: E = flux * speed * turns (user-provided simplified form)
        Note: In real machines constants and units matter; we follow the user's simplified equation.
        """
        return flux * speed * turns


class ACMachine(ElectricalMachine):
    def emf(self, max_flux: float, freq: float, turns: int) -> float:
        # RMS induced emf per turn (approx): 4.44 * f * phi_m * turns
        return 4.44 * freq * max_flux * turns


class InductionMachine(ElectricalMachine):
    def slip(self, ns: float, nr: float) -> Optional[float]:
        if ns == 0:
            return None
        return (ns - nr) / ns


# ---------------- Transformer Classes ----------------
class Transformer:
    def __init__(self, V1: float, V2: float, I: float, power_rating: float = 0.0):
        self.V1 = V1
        self.V2 = V2
        self.I = I
        self.power_rating = power_rating

    def input_power(self) -> float:
        return self.V1 * self.I

    def output_power(self) -> float:
        return self.V2 * self.I

    def efficiency(self) -> Optional[float]:
        ip = self.input_power()
        if ip == 0:
            return None
        return (self.output_power() / ip) * 100.0

    def power_loss(self) -> float:
        return self.input_power() - self.output_power()

    def display_info(self) -> None:
        print("\n--- Transformer Info ---")
        print(f"Primary Voltage: {self.V1} V")
        print(f"Secondary Voltage: {self.V2} V")
        print(f"Current: {self.I} A")
        print(f"Power Rating: {self.power_rating} VA")
        print(f"Input Power: {self.input_power():.3f} W")
        print(f"Output Power: {self.output_power():.3f} W")
        eff = self.efficiency()
        if eff is None:
            print("Efficiency: N/A (input power zero)")
        else:
            print(f"Efficiency: {eff:.2f} %")
        print(f"Power Loss: {self.power_loss():.3f} W")


class SinglePhaseTransformer(Transformer):
    def __init__(self, V1, V2, I, power_rating=0.0, core_loss=0.0, copper_loss=0.0, N1=0, N2=0, f=50.0):
        super()._init_(V1, V2, I, power_rating)
        self.core_loss = core_loss
        self.copper_loss = copper_loss
        self.N1 = N1
        self.N2 = N2
        self.f = f

    def efficiency(self, include_losses: bool = False) -> Optional[float]:
        p_out = self.output_power()
        if include_losses:
            total_loss = self.core_loss + self.copper_loss
            denom = p_out + total_loss
            if denom == 0:
                return None
            return (p_out / denom) * 100.0
        return super().efficiency()

    def emf_equation(self) -> Optional[float]:
        # A consistent simplified relation: E = 4.44 * f * N1 * phi_m
        # Here we estimate phi_m by V1/N1 for a rough simplified demonstration when N1 != 0
        if self.N1 == 0:
            return None
        phi_m = self.V1 / self.N1
        return 4.44 * self.f * self.N1 * phi_m


class ThreePhaseTransformer(Transformer):
    def __init__(self, V1, V2, I, power_rating=0.0, line_voltage=None, line_current=None, connection_type='Star'):
        super()._init_(V1, V2, I, power_rating)
        self.line_voltage = line_voltage
        self.line_current = line_current
        self.connection_type = connection_type

    def phase_conversion(self) -> str:
        return f"Three-phase transformer connected in {self.connection_type} mode"


class AutoTransformer(Transformer):
    def __init__(self, V1, V2, I, power_rating=0.0, common_winding=False, variable_tap=False, voltage_ratio=1.0):
        super()._init_(V1, V2, I, power_rating)
        self.common_winding = common_winding
        self.variable_tap = variable_tap
        self.voltage_ratio = voltage_ratio

    def voltage_regulation(self) -> Optional[float]:
        if self.V2 == 0:
            return None
        return ((self.V1 - self.V2) / self.V2) * 100.0

    def output_power(self) -> float:
        return super().output_power() * self.voltage_ratio


# ---------------- Generator Calculator Classes ----------------
class GeneratorCalculator:
    # This class provides interactive helper methods. We'll separate I/O logic so code is reusable.
    @staticmethod
    def calc_input_power_from_VI(V: float, I: float) -> Optional[float]:
        if V <= 0 or I <= 0:
            return None
        return V * I

    @staticmethod
    def calc_input_power_from_output_loss(pout: float, loss: float) -> Optional[float]:
        if pout < 0 or loss < 0:
            return None
        return pout + loss

    @staticmethod
    def calc_output_power_from_input_loss(pin: float, loss: float) -> Optional[float]:
        if pin <= 0 or loss < 0 or loss > pin:
            return None
        return pin - loss

    @staticmethod
    def calc_output_power_from_eff(pin: float, eff_percent: float) -> Optional[float]:
        if pin <= 0 or not (0 <= eff_percent <= 100):
            return None
        return pin * eff_percent / 100.0

    @staticmethod
    def calc_efficiency(pin: float, pout: float) -> Optional[float]:
        if pin <= 0 or pout < 0 or pout > pin:
            return None
        return (pout / pin) * 100.0

    @staticmethod
    def calc_loss(pin: float, pout: float) -> Optional[float]:
        if pin <= 0 or pout < 0 or pout > pin:
            return None
        return pin - pout

    @staticmethod
    def calc_current_from_power_voltage(power: float, voltage: float) -> Optional[float]:
        if voltage <= 0 or power < 0:
            return None
        return power / voltage


class DCGenerator(GeneratorCalculator):
    @staticmethod
    def emf_from_parameters(P: float, phi: float, N: float, Z: float, A: float) -> Optional[float]:
        # E = (P * phi * N * Z) / (60 * A)
        if min(P, phi, N, Z, A) <= 0:
            return None
        return (P * phi * N * Z) / (60.0 * A)


class ACGenerator(GeneratorCalculator):
    @staticmethod
    def emf_from_parameters(f: float, phi: float, T: float) -> Optional[float]:
        if min(f, phi, T) <= 0:
            return None
        return 4.44 * f * phi * T


class InductionGenerator(GeneratorCalculator):
    @staticmethod
    def slip_percent(Ns: float, Nr: float) -> Optional[float]:
        if Ns <= 0 or Nr < 0 or Nr > Ns:
            return None
        return ((Ns - Nr) / Ns) * 100.0


# ---------------- Data containers for comparison ----------------
@dataclass
class MachineSummary:
    name: str
    category: str
    input_power: float
    output_power: float
    copper_loss: float
    iron_loss: float
    mech_loss: float = 0.0

    def total_loss(self) -> float:
        return self.copper_loss + self.iron_loss + self.mech_loss

    def efficiency(self) -> Optional[float]:
        if self.input_power == 0:
            return None
        return (self.output_power / self.input_power) * 100.0


# ---------------- Helper Input Utilities ----------------

def read_float(prompt: str, allow_zero: bool = False) -> float:
    while True:
        try:
            val = float(input(prompt))
            if not allow_zero and val <= 0:
                print("Please enter a positive number.")
                continue
            return val
        except ValueError:
            print("Invalid number. Try again.")


def read_positive_int(prompt: str) -> int:
    while True:
        try:
            val = int(input(prompt))
            if val <= 0:
                print("Please enter a positive integer.")
                continue
            return val
        except ValueError:
            print("Invalid integer. Try again.")


# --------------- Menu Driven Interfaces ----------------

def machine_calculator_menu():
    while True:
        print("\n----- Machine Calculator -----")
        print("1. DC Machine")
        print("2. AC Machine")
        print("3. Induction Machine")
        print("4. Back to Main Menu")
        choice = input("Choose machine (1-4): ").strip()

        if choice == '4':
            return
        if choice not in ('1', '2', '3'):
            print("Invalid choice. Try again.")
            continue

        if choice == '1':
            machine = DCMachine()
            machine_type = 'DC'
            extra_name = 'EMF (DC)'
        elif choice == '2':
            machine = ACMachine()
            machine_type = 'AC'
            extra_name = 'EMF (AC)'
        else:
            machine = InductionMachine()
            machine_type = 'Induction'
            extra_name = 'Slip'

        while True:
            print(f"\n--- {machine_type} Machine Calculations ---")
            print("1. Input Power (V, I, pf)")
            print("2. Output Power (V, I, pf, efficiency %)")
            print("3. Efficiency (Output, Input)")
            print("4. Power Loss (Input, Output)")
            print("5. Current (Power, Voltage)")
            print(f"6. {extra_name}")
            print("7. Back to Machine Selection")
            c = input("Choose option (1-7): ").strip()

            if c == '7':
                break

            if c == '1':
                v = read_float("Voltage (V): ")
                i = read_float("Current (A): ")
                pf = read_float("Power factor (0-1) - enter between 0 and 1: ", allow_zero=True)
                pf = max(0.0, min(1.0, pf))
                instance = ElectricalMachine(v, i, pf)
                ip = instance.input_power()
                print(f"Input Power = {ip:.3f} W")

            elif c == '2':
                v = read_float("Voltage (V): ")
                i = read_float("Current (A): ")
                pf = read_float("Power factor (0-1) - enter between 0 and 1: ", allow_zero=True)
                pf = max(0.0, min(1.0, pf))
                eff = read_float("Efficiency (%): ", allow_zero=True)
                instance = ElectricalMachine(v, i, pf)
                outp = instance.output_power(eff)
                if outp is None:
                    print("Couldn't compute output power. Make sure inputs are valid.")
                else:
                    print(f"Output Power = {outp:.3f} W")

            elif c == '3':
                pout = read_float("Output Power (W): ", allow_zero=True)
                pin = read_float("Input Power (W): ", allow_zero=True)
                eff = ElectricalMachine.efficiency(pout, pin)
                if eff is None:
                    print("Cannot compute efficiency (check input power).")
                else:
                    print(f"Efficiency = {eff:.3f} %")

            elif c == '4':
                pout = read_float("Output Power (W): ", allow_zero=True)
                pin = read_float("Input Power (W): ", allow_zero=True)
                loss = ElectricalMachine.power_loss(pin, pout)
                print(f"Power Loss = {loss:.3f} W")

            elif c == '5':
                p = read_float("Power (W): ", allow_zero=True)
                v = read_float("Voltage (V): ")
                i = ElectricalMachine.current_calc(p, v)
                if i is None:
                    print("Cannot compute current (voltage cannot be zero).")
                else:
                    print(f"Current = {i:.3f} A")

            elif c == '6':
                if isinstance(machine, DCMachine):
                    flux = read_float("Flux (Wb): ", allow_zero=True)
                    speed = read_float("Speed (unit as provided by user): ", allow_zero=True)
                    turns = read_positive_int("Turns (integer): ")
                    emf = machine.emf(flux, speed, turns)
                    print(f"EMF (DC) = {emf:.3f} V")
                elif isinstance(machine, ACMachine):
                    flux = read_float("Max Flux (Wb): ", allow_zero=True)
                    freq = read_float("Frequency (Hz): ")
                    turns = read_positive_int("Turns (integer): ")
                    emf = machine.emf(flux, freq, turns)
                    print(f"EMF (AC) = {emf:.3f} V")
                elif isinstance(machine, InductionMachine):
                    ns = read_float("Synchronous Speed Ns (rpm): ")
                    nr = read_float("Rotor Speed Nr (rpm): ", allow_zero=True)
                    slip = machine.slip(ns, nr)
                    if slip is None:
                        print("Cannot compute slip (synchronous speed cannot be zero).")
                    else:
                        print(f"Slip = {slip * 100:.3f} %")

            else:
                print("Invalid option. Try again.")


def transformer_menu():
    while True:
        print("\n----- Transformer Menu -----")
        print("1. Single Phase Transformer")
        print("2. Three Phase Transformer")
        print("3. Auto Transformer")
        print("4. Back to Main Menu")
        ch = input("Choose (1-4): ").strip()
        if ch == '4':
            return
        if ch not in ('1', '2', '3'):
            print("Invalid choice. Try again.")
            continue

        V1 = read_float("Enter Primary Voltage (V1): ")
        V2 = read_float("Enter Secondary Voltage (V2): ")
        I = read_float("Enter Current (A): ")
        pr = read_float("Enter Power Rating (VA, optional, enter 0 if unknown): ", allow_zero=True)

        if ch == '1':
            core_loss = read_float("Enter Core Loss (W): ", allow_zero=True)
            copper_loss = read_float("Enter Copper Loss (W): ", allow_zero=True)
            N1 = read_positive_int("Enter Primary Turns N1 (int): ")
            N2 = read_positive_int("Enter Secondary Turns N2 (int): ")
            f = read_float("Enter Frequency (Hz): ")
            sp = SinglePhaseTransformer(V1, V2, I, pr, core_loss, copper_loss, N1, N2, f)
            sp.display_info()
            eff_with = sp.efficiency(include_losses=True)
            if eff_with is not None:
                print(f"Efficiency (including core+copper losses) = {eff_with:.2f} %")
            emf_val = sp.emf_equation()
            if emf_val is not None:
                print(f"EMF formula estimate = {emf_val:.3f} V")

        elif ch == '2':
            lv = read_float("Enter Line Voltage (optional, enter 0 if unknown): ", allow_zero=True)
            lc = read_float("Enter Line Current (optional, enter 0 if unknown): ", allow_zero=True)
            conn = input("Enter Connection Type (Star/Delta): ").strip() or 'Star'
            tp = ThreePhaseTransformer(V1, V2, I, pr, lv, lc, conn)
            tp.display_info()
            print(tp.phase_conversion())

        elif ch == '3':
            common = input("Is common winding present? (y/n): ").strip().lower() == 'y'
            tap = input("Is variable tap available? (y/n): ").strip().lower() == 'y'
            vratio = read_float("Enter Voltage Ratio (V_out/V_in) (e.g. 0.9 or 1.1): ", allow_zero=True)
            at = AutoTransformer(V1, V2, I, pr, common, tap, vratio)
            at.display_info()
            reg = at.voltage_regulation()
            if reg is not None:
                print(f"Voltage Regulation = {reg:.2f} %")
            print(f"AutoTransformer output power (adjusted by ratio) = {at.output_power():.3f} W")


def generator_menu():
    while True:
        print("\n----- Generator Menu -----")
        print("1. DC Generator Calculations")
        print("2. AC Generator Calculations")
        print("3. Induction Generator Calculations")
        print("4. Back to Main Menu")
        gch = input("Choose (1-4): ").strip()
        if gch == '4':
            return
        if gch not in ('1', '2', '3'):
            print("Invalid choice. Try again.")
            continue

        if gch == '1':
            print("\n-- DC Generator --")
            print("1. Input Power (V & I)  2. Input Power (Output + Loss)")
            print("3. Output Power (Input - Loss) 4. Output Power (Input & Efficiency)")
            print("5. Efficiency 6. Loss 7. Current 8. EMF")
            opt = input("Choose (1-8): ").strip()
            if opt == '1':
                V = read_float("Voltage (V): ")
                I = read_float("Current (A): ")
                val = GeneratorCalculator.calc_input_power_from_VI(V, I)
                print(f"Input Power = {val:.3f} W")
            elif opt == '2':
                pout = read_float("Output Power (W): ", allow_zero=True)
                loss = read_float("Loss (W): ", allow_zero=True)
                val = GeneratorCalculator.calc_input_power_from_output_loss(pout, loss)
                print(f"Input Power = {val:.3f} W")
            elif opt == '3':
                pin = read_float("Input Power (W): ", allow_zero=True)
                loss = read_float("Loss (W): ", allow_zero=True)
                val = GeneratorCalculator.calc_output_power_from_input_loss(pin, loss)
                if val is None:
                    print("Invalid inputs for output power.")
                else:
                    print(f"Output Power = {val:.3f} W")
            elif opt == '4':
                pin = read_float("Input Power (W): ", allow_zero=True)
                eff = read_float("Efficiency (%): ", allow_zero=True)
                val = GeneratorCalculator.calc_output_power_from_eff(pin, eff)
                if val is None:
                    print("Invalid inputs.")
                else:
                    print(f"Output Power = {val:.3f} W")
            elif opt == '5':
                pin = read_float("Input Power (W): ", allow_zero=True)
                pout = read_float("Output Power (W): ", allow_zero=True)
                eff = GeneratorCalculator.calc_efficiency(pin, pout)
                if eff is None:
                    print("Invalid inputs for efficiency.")
                else:
                    print(f"Efficiency = {eff:.3f} %")
            elif opt == '6':
                pin = read_float("Input Power (W): ", allow_zero=True)
                pout = read_float("Output Power (W): ", allow_zero=True)
                loss = GeneratorCalculator.calc_loss(pin, pout)
                if loss is None:
                    print("Invalid inputs for loss.")
                else:
                    print(f"Power Loss = {loss:.3f} W")
            elif opt == '7':
                pout = read_float("Output Power (W): ", allow_zero=True)
                V = read_float("Voltage (V): ")
                I = GeneratorCalculator.calc_current_from_power_voltage(pout, V)
                if I is None:
                    print("Invalid inputs for current.")
                else:
                    print(f"Current = {I:.3f} A")
            elif opt == '8':
                P = read_float("Number of poles P: ")
                phi = read_float("Flux per pole (Wb): ", allow_zero=True)
                N = read_float("Speed (rpm): ", allow_zero=True)
                Z = read_float("Total armature conductors Z: ")
                A = read_float("Number of parallel paths A: ")
                emf = DCGenerator.emf_from_parameters(P, phi, N, Z, A)
                if emf is None:
                    print("Invalid inputs for EMF.")
                else:
                    print(f"Generated EMF = {emf:.3f} V")
            else:
                print("Invalid choice.")

        elif gch == '2':
            print("\n-- AC Generator --")
            print("1. Input Power (V & I) 2. Output Power (Input & Efficiency) 3. EMF 4. Back")
            opt = input("Choose (1-4): ").strip()
            if opt == '1':
                V = read_float("Voltage (V): ")
                I = read_float("Current (A): ")
                val = GeneratorCalculator.calc_input_power_from_VI(V, I)
                print(f"Input Power = {val:.3f} W")
            elif opt == '2':
                pin = read_float("Input Power (W): ", allow_zero=True)
                eff = read_float("Efficiency (%): ", allow_zero=True)
                val = GeneratorCalculator.calc_output_power_from_eff(pin, eff)
                if val is None:
                    print("Invalid inputs.")
                else:
                    print(f"Output Power = {val:.3f} W")
            elif opt == '3':
                f = read_float("Frequency (Hz): ")
                phi = read_float("Flux per pole (Wb): ", allow_zero=True)
                T = read_positive_int("Turns per phase (int): ")
                emf = ACGenerator.emf_from_parameters(f, phi, T)
                if emf is None:
                    print("Invalid inputs for EMF.")
                else:
                    print(f"Generated EMF (per phase) = {emf:.3f} V")
            else:
                pass

        elif gch == '3':
            print("\n-- Induction Generator --")
            print("1. Slip (%) 2. Input/Output/Current Calculations")
            opt = input("Choose (1-2): ").strip()
            if opt == '1':
                Ns = read_float("Synchronous speed Ns (rpm): ")
                Nr = read_float("Rotor speed Nr (rpm): ", allow_zero=True)
                s = InductionGenerator.slip_percent(Ns, Nr)
                if s is None:
                    print("Invalid inputs for slip.")
                else:
                    print(f"Slip = {s:.3f} %")
            else:
                # Reuse generic generator operations
                print("Use DC/AC generator menus for other calculations.")


# ---------------- Comparison Menu ----------------

def create_machine_summary(category: str) -> MachineSummary:
    if category == 'motor':
        print("\nChoose Motor Type: 1. DC Motor  2. Induction Motor  3. Synchronous Motor")
        ch = input("Enter (1-3): ").strip()
        name = 'DC Motor' if ch == '1' else 'Induction Motor' if ch == '2' else 'Synchronous Motor'
    elif category == 'generator':
        print("\nChoose Generator Type: 1. DC Generator  2. AC Generator  3. Induction Generator")
        ch = input("Enter (1-3): ").strip()
        name = 'DC Generator' if ch == '1' else 'AC Generator' if ch == '2' else 'Induction Generator'
    else:
        print("\nChoose Transformer Type: 1. Single Phase  2. Three Phase  3. Auto Transformer")
        ch = input("Enter (1-3): ").strip()
        name = 'Single Phase Transformer' if ch == '1' else 'Three Phase Transformer' if ch == '2' else 'Auto Transformer'

    inp = read_float(f"Enter input power for {name} (W): ", allow_zero=True)
    out = read_float(f"Enter output power for {name} (W): ", allow_zero=True)
    copper = read_float("Enter Copper Loss (W): ", allow_zero=True)
    iron = read_float("Enter Iron Loss (W): ", allow_zero=True)
    mech = 0.0
    if category == 'motor' or category == 'generator':
        mech = read_float("Enter Mechanical Loss (W): ", allow_zero=True)
    return MachineSummary(name=name, category=category, input_power=inp, output_power=out, copper_loss=copper, iron_loss=iron, mech_loss=mech)


def compare_two_machines_menu():
    while True:
        print("\n----- Machine Comparison -----")
        print("1. Compare Two Motors")
        print("2. Compare Two Generators")
        print("3. Compare Two Transformers")
        print("4. Back to Main Menu")
        ch = input("Choose (1-4): ").strip()
        if ch == '4':
            return
        if ch not in ('1', '2', '3'):
            print("Invalid choice. Try again.")
            continue

        category = 'motor' if ch == '1' else 'generator' if ch == '2' else 'transformer'
        print(f"\nEnter details for Machine 1 ({category}):")
        m1 = create_machine_summary(category)
        print(f"\nEnter details for Machine 2 ({category}):")
        m2 = create_machine_summary(category)

        print("\n--- Machine 1 Summary ---")
        print(m1)
        print("--- Machine 2 Summary ---")
        print(m2)

        e1 = m1.efficiency()
        e2 = m2.efficiency()
        if e1 is None and e2 is None:
            print("Cannot compare efficiencies (input powers are zero for both machines).")
        elif e1 is None:
            print(f"{m2.name} has measurable efficiency ({e2:.2f} %), Machine 1 efficiency not available.")
        elif e2 is None:
            print(f"{m1.name} has measurable efficiency ({e1:.2f} %), Machine 2 efficiency not available.")
        else:
            print(f"{m1.name} Efficiency = {e1:.2f} %")
            print(f"{m2.name} Efficiency = {e2:.2f} %")
            if e1 > e2:
                print(f"{m1.name} is more efficient than {m2.name}.")
            elif e2 > e1:
                print(f"{m2.name} is more efficient than {m1.name}.")
            else:
                print("Both machines have equal efficiency.")


# ---------------- Main Program ----------------

def main_menu():
    while True:
        print("\n==========================================")
        print("Electrical Machines - All-in-One Calculator")
        print("1. Single Machine Calculator (DC/AC/Induction)")
        print("2. Transformer Calculator")
        print("3. Generator Calculator")
        print("4. Compare Two Machines")
        print("5. Exit")
        choice = input("Enter choice (1-5): ").strip()

        if choice == '1':
            machine_calculator_menu()
        elif choice == '2':
            transformer_menu()
        elif choice == '3':
            generator_menu()
        elif choice == '4':
            compare_two_machines_menu()
        elif choice == '5':
            print("Exiting program. Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user. Exiting...")
        sys.exit(0)