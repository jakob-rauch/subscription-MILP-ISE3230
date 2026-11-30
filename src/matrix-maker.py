import csv

services = []   # services are columns
titles = []     # (id, title, year, type, set of services) | id, year, and type are collected for searching specific titles/spinoffs

# reads through broad-titles.csv
with open("broad-titles.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        providedBy = [s for s in row["subscription_services"].split("|") if s]

        # skip titles not provided at all
        if not providedBy:
            continue

        # add a column for new services
        for s in providedBy:
            if s not in services:
                services.append(s)

        titles.append((row["id"], row["title"], row["year"], row["type"], set(providedBy)))

# write matrix.csv
with open("matrix.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id", "title", "year", "type"] + services)
    for id_, title, year, type_, providedBy in titles:
        writer.writerow([id_, title, year, type_] + [1 if s in providedBy else 0 for s in services])
