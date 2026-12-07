# How to Use

To use whole-activity crossover and list all activities alphabetically:

`python main.py --crossover activity --schedule-count all --schedule-order activity`

Use `--group-by building` or `--group-by facilitator` at end to group the schedule. The selected ordering applies inside each group.

Final table shows each generation’s best, average and worst raw fitness as well as the percentage change in the average. N/A means there is no previous generation or its average was zero. A terminal chart plots all three fitness series. The complete best final schedule is printed and written to `best_schedule_feature.txt` or `best_schedule_activity.txt` in the `results` directory. A new run with the same mode replaces its previous schedule file.

# Works Cited

https://www.geeksforgeeks.org/dsa/genetic-algorithms/

Genetic algorithms in engineering systems / edited by A.M.S. Zalzala and P.J. Fleming.

Practical Genetic Algorithms / Randy L. Haupt and Sue Ellen Haupt