from abc import ABC, abstractmethod
from typing import List, Optional


# composition
class BiometricSensor:

    def __init__(self, heart_rate_bpm: int = 60, oxygen_saturation: float = 98.0):
        self.heart_rate_bpm = heart_rate_bpm
        self.oxygen_saturation = oxygen_saturation

    def update_readings(self, heart_rate_bpm: int, oxygen_saturation: float) -> None:
        if heart_rate_bpm <= 0:
            raise ValueError("Heart rate must be positive.")
        if not 0 <= oxygen_saturation <= 100:
            raise ValueError("Oxygen saturation must be between 0 and 100.")
        self.heart_rate_bpm = heart_rate_bpm
        self.oxygen_saturation = oxygen_saturation

    def get_readings(self) -> str:
        return (
            f"Heart rate: {self.heart_rate_bpm} bpm | "
            f"Oxygen saturation: {self.oxygen_saturation:.1f}%"
        )


# observer
class MedicalStaffObserver:
    def __init__(self, staff_name: str):
        self.staff_name = staff_name

    def update(self, athlete: "Athlete") -> None:
        print(
            f"MEDICAL ALERT for {self.staff_name}: "
            f"{athlete.fullName} (ID: {athlete.athleteId}) has "
            f"a fatigue index of {athlete.fatigueIndex:.1f}%."
        )


# abstraction
class Athlete(ABC):
    HIGH_RISK_FATIGUE_THRESHOLD = 85.0

    def __init__(
        self,
        athlete_id: str,
        full_name: str,
        fatigue_index: float = 0.0,
        hydration_level: float = 100.0,
    ):
        if not athlete_id or not full_name:
            raise ValueError("Athlete ID and full name are required.")
        if not 0 <= fatigue_index <= 100:
            raise ValueError("Fatigue index must be between 0 and 100.")
        if not 0 <= hydration_level <= 100:
            raise ValueError("Hydration level must be between 0 and 100.")

        self._athleteId = athlete_id
        self._fullName = full_name
        self._fatigueIndex = float(fatigue_index)
        self._hydrationLevel = float(hydration_level)

        self.__biometricSensor = BiometricSensor()

        self._observers: List[MedicalStaffObserver] = []

    @property
    def athleteId(self) -> str:
        return self._athleteId

    @property
    def fullName(self) -> str:
        return self._fullName

    @property
    def fatigueIndex(self) -> float:
        return self._fatigueIndex

    @property
    def biometricSensor(self) -> BiometricSensor:
        return self.__biometricSensor

    @abstractmethod
    def calculateTrainingLoad(self, durationMinutes: float) -> float:
        raise NotImplementedError

    @abstractmethod
    def getPerformanceReport(self) -> str:
        raise NotImplementedError

    def rest(self, hours: float) -> None:
        if hours < 0:
            raise ValueError("Rest hours cannot be negative.")
        self._fatigueIndex = max(0.0, self._fatigueIndex - hours * 2.0)
        print(f"{self._fullName} rested for {hours:g} hour(s).")

    def updateHydration(self, amount: float) -> None:
        self._hydrationLevel = max(0.0, min(100.0, self._hydrationLevel + amount))
        print(f"{self._fullName}'s hydration level: {self._hydrationLevel:.1f}%")

    def trackFatigue(self, trainingLoadPoints: float) -> None:
        if trainingLoadPoints < 0:
            raise ValueError("Training load cannot be negative.")

        previous_fatigue = self._fatigueIndex
        self._fatigueIndex = min(100.0, self._fatigueIndex + trainingLoadPoints * 0.05)

        if (
            previous_fatigue <= self.HIGH_RISK_FATIGUE_THRESHOLD
            and self._fatigueIndex > self.HIGH_RISK_FATIGUE_THRESHOLD
        ):
            self._notifyObservers()

    def registerObserver(self, observer: MedicalStaffObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def removeObserver(self, observer: MedicalStaffObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def _notifyObservers(self) -> None:
        for observer in self._observers:
            observer.update(self)

    def updateBiometrics(self, heart_rate_bpm: int, oxygen_saturation: float) -> None:
        self.__biometricSensor.update_readings(heart_rate_bpm, oxygen_saturation)


# inheritance and polymorphism
class EnduranceRunner(Athlete):
    def __init__(
        self,
        athlete_id: str,
        full_name: str,
        vo2Max: float,
        preferredPaceMinPerKm: float,
        fatigue_index: float = 0.0,
        vo2Utilization: float = 0.75,
    ):
        super().__init__(athlete_id, full_name, fatigue_index)
        if vo2Max <= 0 or preferredPaceMinPerKm <= 0:
            raise ValueError("VO2 max and preferred pace must be positive.")
        if not 0 <= vo2Utilization <= 1:
            raise ValueError("VO2 utilization must be between 0 and 1.")
        self.__vo2Max = vo2Max
        self.__preferredPaceMinPerKm = preferredPaceMinPerKm
        self.__vo2Utilization = vo2Utilization

    def calculateTrainingLoad(self, durationMinutes: float) -> float:
        if durationMinutes < 0:
            raise ValueError("Duration cannot be negative.")
        return durationMinutes * (2.0 ** (3.0 * self.__vo2Utilization) - 1.0)

    def getPerformanceReport(self) -> str:
        return (
            f"ENDURANCE RUNNER: {self.fullName} (ID: {self.athleteId})\n"
            f"VO2 max: {self.__vo2Max:.1f} | "
            f"Preferred pace: {self.__preferredPaceMinPerKm:.2f} min/km\n"
            f"VO2 utilization: {self.__vo2Utilization:.0%} | "
            f"Fatigue: {self.fatigueIndex:.1f}%\n"
            f"Hydration: {self._hydrationLevel:.1f}% | "
            f"{self.biometricSensor.get_readings()}"
        )


class Weightlifter(Athlete):
    def __init__(
        self,
        athlete_id: str,
        full_name: str,
        oneRepMaxKg: float,
        weightClassKg: float,
        fatigue_index: float = 0.0,
    ):
        super().__init__(athlete_id, full_name, fatigue_index)
        if oneRepMaxKg <= 0 or weightClassKg <= 0:
            raise ValueError("One-rep max and weight class must be positive.")
        self.__oneRepMaxKg = oneRepMaxKg
        self.__weightClassKg = weightClassKg
        self.__sets = 0
        self.__reps = 0
        self.__weightUsedKg = 0.0

    def recordSession(
        self, sets: int, reps: int, weightUsedKg: Optional[float] = None
    ) -> None:
        if sets <= 0 or reps <= 0:
            raise ValueError("Sets and reps must be positive integers.")

        if weightUsedKg is None:
            weightUsedKg = self.__oneRepMaxKg * 0.70  # default: 70% of 1RM

        if weightUsedKg <= 0 or weightUsedKg > self.__oneRepMaxKg:
            raise ValueError("Session weight must be above 0 and no greater than 1RM.")

        self.__sets = sets
        self.__reps = reps
        self.__weightUsedKg = weightUsedKg
        print(
            f"{self.fullName} recorded {sets} set(s) x {reps} rep(s) "
            f"at {weightUsedKg:.1f} kg."
        )

    def calculateTrainingLoad(self, durationMinutes: float) -> float:
        if durationMinutes < 0:
            raise ValueError("Duration cannot be negative.")
        if self.__sets == 0:
            return 0.0

        intensity = self.__weightUsedKg / self.__oneRepMaxKg
        return durationMinutes * self.__sets * self.__reps * (intensity ** 2) / 60.0

    def getPerformanceReport(self) -> str:
        intensity = (
            self.__weightUsedKg / self.__oneRepMaxKg * 100
            if self.__sets > 0
            else 0.0
        )
        return (
            f"WEIGHTLIFTER: {self.fullName} (ID: {self.athleteId})\n"
            f"One-rep max: {self.__oneRepMaxKg:.1f} kg | "
            f"Weight class: {self.__weightClassKg:.1f} kg\n"
            f"Last session: {self.__sets} sets x {self.__reps} reps "
            f"at {self.__weightUsedKg:.1f} kg ({intensity:.1f}% of 1RM)\n"
            f"Fatigue: {self.fatigueIndex:.1f}% | "
            f"Hydration: {self._hydrationLevel:.1f}%\n"
            f"{self.biometricSensor.get_readings()}"
        )


# aggregation
class TrainingSquad:

    def __init__(self, squad_name: str):
        self.squadName = squad_name
        self.athletes: List[Athlete] = []

    def addAthlete(self, athlete: Athlete) -> None:
        if athlete not in self.athletes:
            self.athletes.append(athlete)

    def removeAthlete(self, athlete: Athlete) -> None:
        if athlete in self.athletes:
            self.athletes.remove(athlete)

    def getAthletes(self) -> List[Athlete]:
        return list(self.athletes)


# singleton
class PerformanceAnalyticsHub:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._athletes_by_id = {}
        return cls._instance

    def addAthlete(self, athlete: Athlete) -> None:
        self._athletes_by_id[athlete.athleteId] = athlete

    def generateFacilityReport(self) -> str:
        athletes = list(self._athletes_by_id.values())
        if not athletes:
            return "No athlete data is currently available."

        average_fatigue = sum(a.fatigueIndex for a in athletes) / len(athletes)
        high_risk_count = sum(
            a.fatigueIndex > Athlete.HIGH_RISK_FATIGUE_THRESHOLD for a in athletes
        )

        lines = [
            "\n========== FACILITY-WIDE ANALYTICS ==========",
            f"Total athletes tracked: {len(athletes)}",
            f"Average fatigue index: {average_fatigue:.1f}%",
            f"Athletes above high-risk threshold: {high_risk_count}",
        ]
        for athlete in athletes:
            lines.append(
                f"- {athlete.fullName}: fatigue {athlete.fatigueIndex:.1f}%"
            )
        lines.append("=============================================")
        return "\n".join(lines)


# factory pattern
class AthleteFactory:
    @staticmethod
    def createAthlete(sportType: str, athlete_id: str, name: str) -> Athlete:
        sport = sportType.strip().lower()

        if sport in ("runner", "endurance", "endurancerunner"):
            return EnduranceRunner(
                athlete_id, name, vo2Max=58.0, preferredPaceMinPerKm=4.5
            )
        if sport in ("weightlifter", "weightlifting", "lifting"):
            return Weightlifter(
                athlete_id, name, oneRepMaxKg=180.0, weightClassKg=81.0
            )

        raise ValueError(f"Unsupported sport type: {sportType}")



def main() -> None:
    print("SPORTS PERFORMANCE ANALYTICS SYSTEM")
    print("-----------------------------------")

    runner = AthleteFactory.createAthlete(
        "runner", "A001", "Ada Wong"
    )
    lifter = AthleteFactory.createAthlete(
        "weightlifter", "A002", "Arthur Morgan"
    )

    medical_staff = MedicalStaffObserver("Dr. Gideon")
    runner.registerObserver(medical_staff)
    lifter.registerObserver(medical_staff)

    runner.updateBiometrics(heart_rate_bpm=155, oxygen_saturation=97.5)
    runner.updateHydration(-10)
    runner.rest(1)

    lifter.updateBiometrics(heart_rate_bpm=120, oxygen_saturation=98.0)
    lifter.updateHydration(5)


    lifter.recordSession(sets=4, reps=8) 
    lifter.recordSession(sets=3, reps=5, weightUsedKg=140.0)

    endurance_squad = TrainingSquad("Endurance Squad")
    strength_squad = TrainingSquad("Strength Squad")
    endurance_squad.addAthlete(runner)
    strength_squad.addAthlete(lifter)

    analytics_hub = PerformanceAnalyticsHub()
    another_hub_reference = PerformanceAnalyticsHub()
    print(
        "\nSingleton test (same instance):",
        analytics_hub is another_hub_reference,
    )

    for athlete in endurance_squad.getAthletes() + strength_squad.getAthletes():
        analytics_hub.addAthlete(athlete)

    print("\n========== POLYMORPHIC SQUAD TEST ==========")
    all_athletes = (
        endurance_squad.getAthletes() + strength_squad.getAthletes()
    )
    for athlete in all_athletes:
        load = athlete.calculateTrainingLoad(durationMinutes=60)
        print(f"\nTraining load for {athlete.fullName}: {load:.2f} points")
        print(athlete.getPerformanceReport())

    print("\n========== FATIGUE ALERT TEST ==========")
    runner._fatigueIndex = 80.0  
    runner.trackFatigue(trainingLoadPoints=120.0) 

    runner.rest(2)

    print(analytics_hub.generateFacilityReport())


if __name__ == "__main__":
    main()
