import random
import pprint
from collections import Counter
from itertools import combinations

random.seed(42)

class Chromosome:
    
    def __init__(self, times: list, rooms: list, facilitators: list, activities: dict):

        self.activities = {}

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

class Population:
    def __init__(self, feature_map: dict, activities: dict, size: int):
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

    def _fitness_evaluation(self) -> list[float]:
        # This should be run once to score each 
        # chromosome in the population,
        # returning a list where score[i] is the 
        # fitness of the i-th chromosome
        return [self._score_schedule(chrom.activities) for chrom in self.population]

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

    def _parent_selection(self) -> list[Chromosome]:
        # select which parents to breed
        pass

    def _crossover(self, parents: list[Chromosome]) -> list[Chromosome]:
        # conduct breeding with desired crossover method
        pass

    def _mutation(self, children: list[Chromosome], probability: float) -> list[Chromosome]:
        # run as a filter on the generated children 
        # with a certain probability (should be low, 0.01 - 0.1% chance)
        pass

    def _new_generation_formation(self, children: list[Chromosome]):
        # This should update _population with logic concerning
        # which parents are kept/thrown out. Keeping best parents
        # is an elitist filter. Discarding the oldest genes would be
        # a generational filter. The returned size of the population 
        # is a consideration, you don't want it to grow out of control
        # for computational reasons.
        pass

    def _termination_check(self):
        # decide when to stop evolving.
        # Maybe use a fixed number of generations from the beginning.
        pass

    def run(self):
        # Main runner to initiate evolution process.
        pass

    # helpers
    def display(self):
        count = 1
        for schedule in self.population:
            print("SCHEDULE", count)
            print(schedule)
            count += 1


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

    population = Population(
        feature_map=feature_map,
        activities=activities,
        size=3 # how many schedules in a population
    )

    population.display()
    print("Fitness scores:", population._fitness_evaluation())


if __name__ == "__main__":
    main()