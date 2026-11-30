import csv
import gurobipy as gp
from gurobipy import GRB

print("Enter titles on your watchlist, one per line. Press Enter on a blank line when done.")
watchlist = []
while True:
    t = input("Title: ").strip()
    if t == "":
        break
    watchlist.append(t)

# rows (i) titles on the watchlist
# columns after 4 (j) services offering
with open("matrix.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    services = header[4:]
    rows = list(reader)

found_titles = [row[1] for row in rows]
missing_titles = [title for title in watchlist if title not in found_titles]
if missing_titles:
    print("These titles were not found in matrix.csv: " + ", ".join(missing_titles))

a = [[int(v) for v in row[4:]] for row in rows if row[1] in watchlist]

# read services.csv: column1 is service string column2 is cost float
with open("services.csv", newline="", encoding="utf-8") as f:
    cost_of = {row["service"]: float(row["cost"]) for row in csv.DictReader(f)}

c = [cost_of[s] for s in services]

titles = range(len(a))
providers = range(len(services))

# gurobi optimization using set covering problem
m = gp.Model("streaming_set_cover")
m.Params.LogToConsole = 1

x = m.addVars(len(services), vtype=GRB.BINARY, name="x")

m.setObjective(gp.quicksum(c[j]*x[j] for j in providers), GRB.MINIMIZE)

# every watchlist title is covered
for i in titles:
    m.addConstr(sum(a[i][j]*x[j] for j in providers) >= 1)

m.optimize()

if m.status == GRB.OPTIMAL:
    print("Minimum cost =", m.objVal)

    for v in m.getVars():
        if v.x > 0.5:
            print('%s = %g' % (services[v.index], v.x))

else:
    print("No optimal solution found.")
    