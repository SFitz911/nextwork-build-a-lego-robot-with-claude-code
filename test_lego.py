import subprocess, sys
from validate import check
def test_prototype_fails_like_the_guides_audit():
    _, res, probs, info = check("prototype.ldr")
    assert res["library"] and res["part_count_100_110"]
    assert not res["connectivity"] and not res["ground_plane"] and not res["stability"]
def test_final_passes_everything():
    for f in ("desk-buddy-final.ldr", "desk-buddy-final-sleepy.ldr"):
        _, res, probs, info = check(f); assert all(res.values()), (f, probs); assert 100 <= info["parts"] <= 110
def test_face_swap():
    r = subprocess.run([sys.executable, "face_swap.py", "desk-buddy-final.ldr", "desk-buddy-final-sleepy.ldr"], capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr
