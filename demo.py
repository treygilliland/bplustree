### Simple test
from bplustree import BPlusTree

tree = BPlusTree()

tree.insert(1, "Bulbasaur")
assert tree.get(1) == "Bulbasaur"

tree.insert(4, "Squirtle")
assert tree.get(4) == "Squirtle"

tree.insert(7, "Charmander")
assert tree.get(7) == "Charmander"

print(tree)

print(tree.range_scan(1, 152))
print(tree.range_scan(4, 152))
print(tree.range_scan(4, 5))

assert not tree.delete(3)
assert tree.delete(4)

print(tree.range_scan(1, 152))
print(tree.range_scan(4, 152))
print(tree.range_scan(4, 5))

print(tree)

### Big test

pokemon = [
    (1, "Bulbasaur"),
    (2, "Ivysaur"),
    (3, "Venusaur"),
    (4, "Charmander"),
    (5, "Charmeleon"),
    (6, "Charizard"),
    (7, "Squirtle"),
    (8, "Wartortle"),
    (9, "Blastoise"),
    (10, "Caterpie"),
    (11, "Metapod"),
    (12, "Butterfree"),
    (13, "Weedle"),
    (14, "Kakuna"),
    (15, "Beedrill"),
    (16, "Pidgey"),
    (17, "Pidgeotto"),
    (18, "Pidgeot"),
    (19, "Rattata"),
    (20, "Raticate"),
    (21, "Spearow"),
    (22, "Fearow"),
    (23, "Ekans"),
    (24, "Arbok"),
    (25, "Pikachu"),
    (26, "Raichu"),
    (27, "Sandshrew"),
    (28, "Sandslash"),
    (29, "Nidoran♀"),
    (30, "Nidorina"),
    (31, "Nidoqueen"),
    (32, "Nidoran♂"),
    (33, "Nidorino"),
    (34, "Nidoking"),
    (35, "Clefairy"),
    (36, "Clefable"),
    (37, "Vulpix"),
    (38, "Ninetales"),
    (39, "Jigglypuff"),
    (40, "Wigglytuff"),
    (41, "Zubat"),
    (42, "Golbat"),
    (43, "Oddish"),
    (44, "Gloom"),
    (45, "Vileplume"),
    (46, "Paras"),
    (47, "Parasect"),
    (48, "Venonat"),
    (49, "Venomoth"),
    (50, "Diglett"),
]

tree = BPlusTree(order=8)
for p in pokemon:
    tree.insert(p[0], p[1], overwrite=False)

print(tree)

### Performance comparison: Range scan

import time

# Create larger dataset for meaningful comparison
dataset_size = 100000
print(f"\nBuilding dataset with {dataset_size:,} items...")
large_tree = BPlusTree(order=8)
large_dict = {}
large_list = []

for i in range(1, dataset_size + 1):
    value = f"value_{i}"
    large_tree.insert(i, value)
    large_dict[i] = value
    large_list.append((i, value))

# Test range scan: [40000, 70000)
start_key, end_key = 40000, 70000
num_runs = 3

print(f"\n=== Range Scan Performance ([{start_key:,}, {end_key:,})) ===")
print(f"Running each test {num_runs} times...\n")

# B+ tree range scan
bplus_times = []
for run in range(num_runs):
    start = time.perf_counter()
    bplus_results = large_tree.range_scan(start_key, end_key)
    elapsed = time.perf_counter() - start
    bplus_times.append(elapsed)
    print(
        f"B+ Tree  Run {run + 1}: {elapsed * 1000:.3f} ms ({len(bplus_results)} results)"
    )
bplus_avg = sum(bplus_times) / len(bplus_times)
print(f"B+ Tree  Average: {bplus_avg * 1000:.3f} ms\n")

# Dictionary with filtering
dict_times = []
for run in range(num_runs):
    start = time.perf_counter()
    dict_results = [(k, v) for k, v in large_dict.items() if start_key <= k < end_key]
    elapsed = time.perf_counter() - start
    dict_times.append(elapsed)
    print(
        f"Dict     Run {run + 1}: {elapsed * 1000:.3f} ms ({len(dict_results)} results)"
    )
dict_avg = sum(dict_times) / len(dict_times)
print(f"Dict     Average: {dict_avg * 1000:.3f} ms\n")

# List with filtering
list_times = []
for run in range(num_runs):
    start = time.perf_counter()
    list_results = [(k, v) for k, v in large_list if start_key <= k < end_key]
    elapsed = time.perf_counter() - start
    list_times.append(elapsed)
    print(
        f"List     Run {run + 1}: {elapsed * 1000:.3f} ms ({len(list_results)} results)"
    )
list_avg = sum(list_times) / len(list_times)
print(f"List     Average: {list_avg * 1000:.3f} ms\n")

print("=== Summary ===")
print(f"B+ Tree is {dict_avg / bplus_avg:.1f}x faster than dict")
print(f"B+ Tree is {list_avg / bplus_avg:.1f}x faster than list")
