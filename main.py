import random
import pprint
from collections import Counter
from copy import deepcopy
from itertools import combinations
import numpy as np
import math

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
    def __init__(self, feature_map: dict, activities: dict, size: int):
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

    def fitness_evaluation(self) -> float:
        # scores schedules and normalizes population scores
        scores = [self._score_schedule(chrom.activities) for chrom in self.population]
        normalized_scores = softmax(scores)
        for i, s in enumerate(normalized_scores):
            self.population[i].score = s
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

    def natural_selection(self, selection_rate=0.5) -> None:

        # sort population by scores high to low
        self.population.sort(reverse=True)
        # decide how many to keep
        n_pop = len(self.population)
        n_keep = math.floor(selection_rate * n_pop)
        self.population = self.population[:n_keep]
        print("selection_rate", selection_rate)
        print("n_pop", n_pop)
        print("n_keep", n_keep)

    @staticmethod
    def _make_child(parent: Chromosome) -> Chromosome:
        child = deepcopy(parent) # new chromosome init is heavy so just copy ma
        child.name = f"Schedule {Chromosome._count}"
        Chromosome._count += 1
        child.score = float('inf')
        return child


    @staticmethod
    def _crossover(ma: Chromosome, pa: Chromosome) -> tuple[Chromosome, Chromosome]:
        # We will select a gene from each parent
        # at random with 50% probability and produce the child

        # Note: We are breeding feature by feature, within the activities, 
        # this is more aggressive than if we just took the entire activity
        # from ma or pa.

        child_1 = Population._make_child(ma)
        child_2 = Population._make_child(pa)
        
        for code in child_1.activities:
            for key in ("time", "room", "facilitator"):
                if random.random() < 0.5:
                    # symmetrically creating two children with the two crossover permutations
                    child_1.activities[code][key] = pa.activities[code][key]
                    child_2.activities[code][key] = ma.activities[code][key]
        
        return child_1, child_2


    def _mutation(self, children: list[Chromosome], probability: float = 0.01) -> list[Chromosome]:
        #return offspring with an independent mutation chance per schedule field
        if not 0 <= probability <= 1:
            raise ValueError("Mutation probability must be between 0 and 1.")

        mutated_children = []
        for child in children:
            offspring = deepcopy(child)
            for activity in offspring.activities.values():
                for field in ("time", "room", "facilitator"):
                    if random.random() < probability:
                        activity[field] = random.choice(self.feature_map[field])

            # the next generation gets its own normalized fitness scores.
            offspring.score = float("inf")
            mutated_children.append(offspring)

        return mutated_children

    def _mating(self):

        pop_size = len(self.population)
        new_population = []
        i = 0
        while i < pop_size-1:
            ma = self.population[i]
            pa = self.population[i+1]
            children = Population._crossover(ma, pa)
            new_population.append(children[0]) # child 1
            new_population.append(children[1]) # child 2
            i += 2

        assert len(new_population) == pop_size, "new population doesn't match original size"

        self.population = new_population



    def _new_generation_formation(self, children: list[Chromosome]):
        # This should update _population with logic concerning
        # which parents are kept/thrown out. Keeping best parents
        # is an elitist filter. Discarding the oldest genes would be
        # a generational filter. The returned size of the population 
        # is a consideration, you don't want it to grow out of control
        # for computational reasons.
        pass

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

    def run(self, selection_rate):
        # Main runner to initiate evolution process.
        print("\nRunning Fitness Evaluation...")
        self.fitness_evaluation()
        self.print_scores()

        print("\nRunning Natural Selection...")
        self.natural_selection(selection_rate=selection_rate)
        self.print_scores()

    def print_schedule(self):
        for schedule in self.population:
            print(schedule.name)
            print(schedule)

    def print_scores(self):
        print("Fitness Scores:")
        for c in self.population:
            print(c.name, round(c.score, 8))

def main():

    rooms = [ 
        # we can grab the first word
        # when we are evaluating same building check
        ("Beach 201", 18),
        ("Beach 301", 25),
        ("Frank 119", 95),
        ("Loft 206", 55),
        ("Loft 310", 48),
        ("James 325", 110),
        ("Roman 201", 40),
        ("Roman 216", 80),
        ("Slater 003", 32),
    ]

    times = [
        "10 AM",
        "11 AM",
        "12 PM",
        "1 PM",
        "2 PM",
        "3 PM",
    ]

    facilitators = [
        "Lock",
        "Glen",
        "Banks",
        "Richards",
        "Shaw",
        "Singer",
        "Uther",
        "Tyler",
        "Numen",
        "Zeldin",
    ]

    feature_map = {
        "room": rooms,
        "time": times,
        "facilitator": facilitators,
    }

    activities = {
        "SLA101A": {
            "enrollment": 40,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
        },
        "SLA101B": {
            "enrollment": 35,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
        },
        "SLA191A": {
            "enrollment": 45,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
        },
        "SLA191B": {
            "enrollment": 40,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
        },
        "SLA201": {
            "enrollment": 60,
            "preferred_facilitators": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
            "other_facilitators": ["Richards", "Uther", "Shaw"],
        },
        "SLA291": {
            "enrollment": 50,
            "preferred_facilitators": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
            "other_facilitators": ["Richards", "Uther", "Shaw"],
        },
        "SLA303": {
            "enrollment": 25,
            "preferred_facilitators": ["Glen", "Zeldin"],
            "other_facilitators": ["Banks"],
        },
        "SLA304": {
            "enrollment": 20,
            "preferred_facilitators": ["Singer", "Uther"],
            "other_facilitators": ["Richards"],
        },
        "SLA394": {
            "enrollment": 15,
            "preferred_facilitators": ["Tyler", "Singer"],
            "other_facilitators": ["Richards", "Zeldin"],
        },
        "SLA449": {
            "enrollment": 30,
            "preferred_facilitators": ["Tyler", "Zeldin", "Uther"],
            "other_facilitators": ["Zeldin", "Shaw"],
        },
        "SLA451": {
            "enrollment": 90,
            "preferred_facilitators": ["Lock", "Banks", "Zeldin"],
            "other_facilitators": ["Tyler", "Singer", "Shaw", "Glen"],
        },
    }

    pop = Population(
        feature_map=feature_map,
        activities=activities,
        size=10 # how many schedules in a population
    )

    pop.run(
        selection_rate=0.5,
    )
    

if __name__ == "__main__":
    main()