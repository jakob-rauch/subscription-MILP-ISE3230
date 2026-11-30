import csv
import random
import gurobipy as gp
from gurobipy import GRB

n = int(input("Watchlist size: "))
num_simulations = 10000
random.seed(8376415)

# same setup as optimization model
with open("matrix.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    services = header[4:]
    rows = list(reader)

a = [[int(v) for v in row[4:]] for row in rows]

with open("services.csv", newline="", encoding="utf-8") as f:
    cost_of = {row["service"]: float(row["cost"]) for row in csv.DictReader(f)}

c = [cost_of[s] for s in services]

# n must be 1-a long
if n < 1 or n > len(a):
    raise ValueError("Invalid watchlist size.")

# repeat optimization model but with index instead of title input
m = gp.Model("simulation")
m.Params.OutputFlag = 0

x = m.addVars(len(services), vtype=GRB.BINARY)

m.setObjective(gp.quicksum(c[j] * x[j] for j in range(len(services))), GRB.MINIMIZE)

constraints = []
for i in range(len(a)):
    constraints.append(
        m.addConstr(gp.quicksum(a[i][j] * x[j] for j in range(len(services))) >= 0)
    )

# run monte carlo
service_count = {s: 0 for s in services}
total_cost = 0
simulations = 0

for k in range(num_simulations):
    watchlist = set(random.sample(range(len(a)), n))

    for i in range(len(a)):
        constraints[i].RHS = int(i in watchlist)

    m.optimize()

    if m.status == GRB.OPTIMAL:
        total_cost += m.objVal
        simulations += 1

        for j in range(len(services)):
            if x[j].X > 0.5:
                service_count[services[j]] += 1
              
    # track progress
    if (k + 1) % 1000 == 0:
        print(k + 1, "simulations completed")

# print results
print("\nAverage minimum cost:", total_cost / simulations)

print("\nMost selected services:")
for service, count in sorted(service_count.items(), key=lambda item: item[1], reverse=True):
    print(service, round(count / successful_runs * 100, 2), "%")

# save results to simulation-results.csv
with open("simulation-results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Service", "Times Selected", "Frequency (%)"])

    for service, count in sorted(service_count.items(), key=lambda item: item[1], reverse=True):
        writer.writerow([service, count, round(count / successful_runs * 100, 2)])
