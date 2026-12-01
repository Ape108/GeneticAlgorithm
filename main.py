import random
import pprint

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
        pass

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


if __name__ == "__main__":
    main()