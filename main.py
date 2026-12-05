import argparse
import random
import pprint
from collections import Counter
from itertools import combinations
import numpy as np
import math

from schedule_data import FEATURE_MAP, ACTIVITIES

random.seed(42)

def softmax(x):
    return np.exp(x)/sum(np.exp(x))

class Chromosome:
    _count = 1
    def __init__(self, times: list, rooms: list, facilitators: list, activities: dict):

        self.name = f"Schedule {self._count}"
        Chromosome._count += 1

        self.activities = {}
        self.score = float('inf') # initialize fitness score

        for code, activity in activities.items():
            self.activities[code] = {
                "enrollment": activity["enrollment"],
                "time": random.choice(times),
                "room": random.choice(rooms),
                "facilitator": random.choice(facilitators)
            }

    def __repr__(self):
        # pretty format output for population display
        return pprint.pformat(self.activities)

    def __lt__(self, other):
        if not isinstance(other, Chromosome):
            return NotImplemented
        
        return self.score < other.score

    def __eq__(self, other):
        if not isinstance(other, Chromosome):
            return False

        return self.score == other.score

class Population:
    def __init__(self, feature_map: dict, activities: dict, size: int, crossover_mode: str = "feature"):
        self.crossover_mode = crossover_mode
        self.feature_map = feature_map
        self.activity_rules = activities
        self.time_index = {time: i for i, time in enumerate(feature_map["time"])}
        self.population = []

        for _ in range(size):
            chrom = Chromosome(
                times=feature_map["time"],
                rooms=feature_map["room"],
                facilitators=feature_map["facilitator"],
                activities=activities,
            )
            self.population.append(chrom)

    def fitness_evaluation(self, population) -> float:
        # scores schedules and normalizes population scores
        scores = [self._score_schedule(chrom.activities) for chrom in population]
        normalized_scores = softmax(scores)
        for i, s in enumerate(normalized_scores):
            population[i].score = s
        return math.fsum(scores) / len(scores)

    def _score_schedule(self, schedule: dict) -> float:
        room_slots = Counter()
        facilitator_slots = Counter()
        facilitator_load = Counter()
        for activity in schedule.values():
            time = activity["time"]
            room_name, _ = activity["room"]
            facilitator = activity["facilitator"]
            room_slots[room_name, time] += 1
            facilitator_slots[facilitator, time] += 1
            facilitator_load[facilitator] += 1

        score = 0.0
        for code, activity in schedule.items():
            room_name, capacity = activity["room"]
            enrollment = activity["enrollment"]
            facilitator = activity["facilitator"]
            time = activity["time"]
            rules = self.activity_rules[code]

            if room_slots[room_name, time] > 1:
                score -= 0.5

            # Check the largest cutoff first because it also exceeds 1.5x.
            if capacity < enrollment:
                score -= 0.5
            elif capacity > 3 * enrollment:
                score -= 0.4
            elif capacity > 1.5 * enrollment:
                score -= 0.2
            else:
                score += 0.3

            if facilitator in rules["preferred_facilitators"]:
                score += 0.5
            elif facilitator in rules["other_facilitators"]:
                score += 0.2
            else:
                score -= 0.1

            if facilitator_slots[facilitator, time] == 1:
                score += 0.2
            else:
                score -= 0.2

            load = facilitator_load[facilitator]
            if load > 4:
                score -= 0.5
            elif load < 3 and not (facilitator == "Tyler" and load == 1):
                score -= 0.4

        intro_courses = {"SLA101", "SLA191"}
        distant_buildings = {"Roman", "Beach"}
        # each unordered pair receives each applicable timing rule once
        for (code_a, a), (code_b, b) in combinations(schedule.items(), 2):
            gap = abs(self.time_index[a["time"]] - self.time_index[b["time"]])
            # removing the section letter maps SLA101A and SLA101B to SLA101.
            course_a = code_a.rstrip("AB")
            course_b = code_b.rstrip("AB")
            cross_course = {course_a, course_b} == intro_courses
            same_facilitator = a["facilitator"] == b["facilitator"]

            if course_a == course_b and course_a in intro_courses:
                if gap > 4:
                    score += 0.5
                elif gap == 0:
                    score -= 0.5

            if cross_course:
                if gap == 0:
                    score -= 0.25
                elif gap == 2:  # One open hour between the activities.
                    score += 0.25

            if gap == 1 and (cross_course or same_facilitator):
                consecutive_score = 0.5
                building_a = a["room"][0].split()[0]
                building_b = b["room"][0].split()[0]
                if (building_a in distant_buildings) != (building_b in distant_buildings):
                    consecutive_score -= 0.4
                if cross_course:
                    score += consecutive_score
                if same_facilitator:
                    score += consecutive_score

        return round(score, 2)

    # this doesn't work if we use the logic in 
    # new_generation_formation
    # def natural_selection(self, selection_rate=0.5) -> None:
    #     # sort population by scores high to low
    #     self.population.sort(reverse=True)
    #     # decide how many to keep
    #     n_pop = len(self.population)
    #     n_keep = math.floor(selection_rate * n_pop)
    #     self.population = self.population[:n_keep]
    #     print("selection_rate", selection_rate)
    #     print("n_pop", n_pop)
    #     print("n_keep", n_keep)

    @staticmethod
    def _make_child(parent: Chromosome) -> Chromosome:
        child = Chromosome.__new__(Chromosome)
        child.name = f"Schedule {Chromosome._count}"
        Chromosome._count += 1
        child.score = float('inf')
        child.activities = {
            code: dict(act) for code, act in parent.activities.items()
        }
        return child 


    @staticmethod
    def _crossover(ma: Chromosome, pa: Chromosome, mode: str = "feature") -> tuple[Chromosome, Chromosome]:
        if mode not in ("feature", "activity"):
            raise ValueError("Crossover mode must be 'feature' or 'activity'.")

        child_1 = Population._make_child(ma)
        child_2 = Population._make_child(pa)

        for code in child_1.activities:
            if mode == "activity":
                # One coin flip swaps the complete activity between the two child copies
                if random.random() < 0.5:
                    child_1.activities[code], child_2.activities[code] = (
                        child_2.activities[code], child_1.activities[code]
                    )
            else:
                # Flip separately for each field so one activity can combine both parents
                for key in ("time", "room", "facilitator"):
                    if random.random() < 0.5:
                        child_1.activities[code][key] = pa.activities[code][key]
                        child_2.activities[code][key] = ma.activities[code][key]

        return child_1, child_2


    def _mutation(self, children: list[Chromosome], probability: float = 0.01) -> list[Chromosome]:
        if not 0 <= probability <= 1:
            raise ValueError("Mutation probability must be between 0 and 1.")

        for child in children:
            for activity in child.activities.values():
                for field in ("time", "room", "facilitator"):
                    if random.random() < probability:
                        activity[field] = random.choice(self.feature_map[field])
            child.score = float("inf")

        return children

    def _mating(self) -> list[Chromosome]:
        pool = random.sample(self.population, len(self.population))
        pop_size = len(pool)
        child_population = []

        for i in range(0, pop_size - 1, 2):
            child_1, child_2 = self._crossover(pool[i], pool[i + 1], self.crossover_mode)
            child_population.extend([child_1, child_2])

        return child_population

    
    def _new_generation_formation(self) -> float:

        parents = self.population
        children = self._mutation(children=self._mating(), probability=0.01)

        # there are N parents and N children, we'll make a new pop. of size 2N
        # and keep the best N of them by fitness score. (Elitist truncation)

        new_population = parents + children
        self.fitness_evaluation(population=new_population)
        new_population.sort(reverse=True)

        self.population = new_population[:len(parents)]

        return math.fsum(self._score_schedule(c.activities) for c in self.population) / len(self.population)

    @staticmethod
    def _termination_check(generation: int, previous_average, current_average: float) -> bool:
        # decide when to stop evolving.
        # Maybe use a fixed number of generations from the beginning.
        """Return True when a generation numbered 100 or later improves by less than 1%."""
        if generation < 100 or previous_average is None:
            return False

        # percentage is undefined from zero. Continue only for a positive gain.
        if previous_average == 0:
            return current_average <= 0

        gain = current_average - previous_average
        threshold = 0.01 * abs(previous_average)
        # treat gain equal to the cutoff as 1%, allow for flt rounding
        return gain < threshold and not math.isclose(gain, threshold, rel_tol=1e-12)

    def run(self):
        # Main runner to initiate evolution process.
        gen = 1
        prev_avg = None
        current_avg = self.fitness_evaluation(population=self.population)
        while not Population._termination_check(gen, prev_avg, current_avg):
            gen += 1
            prev_avg = current_avg
            current_avg = self._new_generation_formation()

        best = self.population[0]
        print(f"Converged at generation {gen} | Avg fitness: {current_avg:.4f}")
        print(f"Best schedule: {best.name} | Raw score: {self._score_schedule(best.activities)}")
        print(best)

    def print_schedule(self):
        for schedule in self.population:
            print(schedule.name)
            print(schedule)

    def print_scores(self):
        print("Fitness Scores:")
        for c in self.population:
            print(c.name, round(c.score, 8))

def main(crossover_mode: str = "feature"):

    pop = Population(
        feature_map=FEATURE_MAP,
        activities=ACTIVITIES,
        size=250, # how many schedules in a population
        crossover_mode=crossover_mode,
    )

    pop.run()
    

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evolve activity schedules.")
    parser.add_argument("--crossover", choices=("feature", "activity"), default="feature",
                        help="inherit individual fields or whole activities (default: feature)")
    main(parser.parse_args().crossover)