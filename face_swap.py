"""Secret mission check: the second expression swaps in without dismantling the head and uses only (part, colour)
combinations already in the robot's inventory. Usage: python face_swap.py desk-buddy-final.ldr desk-buddy-final-sleepy.ldr"""
import collections, sys
from validate import load, check
a, b = load(sys.argv[1]), load(sys.argv[2])
key = lambda i: (i["part"], i["color"], i["x0"], i["z0"], i["bot"])
ka, kb = collections.Counter(map(key, a)), collections.Counter(map(key, b))
removed, added = ka - kb, kb - ka
inv = {(i["part"], i["color"]) for i in a}
print("swap out:", sorted(removed)); print("swap in: ", sorted(added))
face_plate = next(i for i in a if i["part"] == "3710")
under = lambda k: abs(k[4] + 8 - face_plate["bot"]) < 0.1 or k[4] < face_plate["bot"]
assert all(k[:2] in inv for k in added), "uses a part/colour that isn't in the inventory"
assert all(face_plate["x0"] <= k[2] < face_plate["x1"] and under(k) for k in list(removed) + list(added)), "touches parts outside the face module"
_, res, probs, _ = check(sys.argv[2]); assert all(res.values()), probs
print("OK: expression swap touches only the face module, reuses inventory part/colour combinations, and the swapped model passes every check")
