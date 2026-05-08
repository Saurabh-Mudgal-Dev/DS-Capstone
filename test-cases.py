import sys
sys.path.insert(0, ".")

from profiles import add_user, get_profile, update_profile, preload_sample_data, users
from graph import add_friend, remove_friend, get_friends, network
from BFS_DFS import bfs_shortest_path, dfs_explore
from sorting import recommend_friends

PASS = "✅ PASS"
FAIL = "❌ FAIL"

passed = 0
failed = 0


def check(label, condition):
    global passed, failed

    if condition:
        print(f"  {PASS}  {label}")
        passed += 1
    else:
        print(f"  {FAIL}  {label}")
        failed += 1


def section(title):
    print(f"\n{'─'*50}")
    print(f"  {title}")
    print(f"{'─'*50}")



add_user("nova", "Nova Sharma", 21, "gaming, music", "Mumbai")
add_user("ethan", "Ethan Roy", 23, "football, coding", "Pune")
add_user("maya", "Maya Verma", 20, "art, dance", "Jaipur")
add_user("liam", "Liam Kapoor", 24, "coding, chess", "Delhi")
add_user("sophia", "Sophia Nair", 22, "music, photography", "Bangalore")
add_user("aarav", "Aarav Mehta", 25, "travel, fitness", "Ahmedabad")
add_user("zoe", "Zoe Fernandes", 21, "movies, gaming", "Goa")
add_user("ryan", "Ryan Gill", 23, "cricket, coding", "Chandigarh")


add_friend("nova", "ethan")
add_friend("nova", "maya")
add_friend("ethan", "liam")
add_friend("maya", "sophia")
add_friend("liam", "aarav")
add_friend("sophia", "zoe")
add_friend("aarav", "ryan")


section("1. PROFILES — add / get / update")

ok, _ = add_user("kiara", "Kiara Singh", 22, "reading, coding", "Noida")
check("Add new user 'kiara'", ok)

ok2, _ = add_user("kiara", "Duplicate", 20, "music", "")
check("Duplicate user rejected", not ok2)

profile, err = get_profile("nova")
check("Get existing profile (nova)", profile is not None and err is None)

_, err2 = get_profile("ghost")
check("Get non-existent profile returns error", err2 is not None)

ok3, _ = update_profile("nova", "age", "22")
check("Update nova's age", ok3)

check("Nova age is now 22", users["nova"]["age"] == "22")

ok4, _ = update_profile("nova", "interests", "music, gaming, coding")
check("Update nova's interests", ok4)

check("Interests stored as list",
      isinstance(users["nova"]["interests"], list))

_, err3 = update_profile("ghost", "age", "25")
check("Update non-existent user returns error", err3 is not None)


section("2. GRAPH — add / remove / list friendships")

ok, _ = add_friend("kiara", "nova")
check("Add friendship kiara-nova", ok)

friends, _ = get_friends("kiara")
check("Kiara's friends include nova", "nova" in friends)

friends_nova, _ = get_friends("nova")
check("Friendship is undirected (nova has kiara)",
      "kiara" in friends_nova)

ok2, _ = add_friend("nova", "nova")
check("Self-friendship rejected", not ok2)

ok3, _ = add_friend("nova", "ethan")
check("Duplicate friendship rejected", not ok3)

ok_rm, _ = remove_friend("maya", "sophia")
check("Remove maya-sophia friendship", ok_rm)

friends_after, _ = get_friends("maya")
check("Sophia no longer in maya's friends",
      "sophia" not in friends_after)

_, err_rm = remove_friend("maya", "sophia")
check("Remove non-existent friendship returns error",
      err_rm is not None)


section("3. BFS — Shortest Path")

path, deg = bfs_shortest_path("nova", "ethan")
check("BFS: nova to ethan (direct friend)",
      path is not None and deg == 1)

check("BFS path starts at nova, ends at ethan",
      path is not None and path[0] == "nova"
      and path[-1] == "ethan")

path2, deg2 = bfs_shortest_path("nova", "liam")
check("BFS: nova to liam (2 hops)",
      path2 is not None and deg2 == 2)

path3, deg3 = bfs_shortest_path("nova", "ryan")
check("BFS: nova to ryan (4 hops)",
      path3 is not None and deg3 == 4)

path4, deg4 = bfs_shortest_path("ethan", "ethan")
check("BFS: same src and dst returns 0 degrees",
      deg4 == 0)

path5, _ = bfs_shortest_path("kiara", "aarav")
check("BFS: kiara to aarav via nova chain",
      path5 is not None)


section("4. DFS — Friends-of-Friends Exploration")

result, err = dfs_explore("nova", 1)

check("DFS depth=1 returns nova's direct friends",
      err is None and 1 in result)

depth1_users = result.get(1, [])

check("DFS depth=1 includes ethan",
      "ethan" in depth1_users)

result2, _ = dfs_explore("nova", 2)

depth2_users = result2.get(2, [])

check("DFS depth=2 discovers deeper users",
      len(depth2_users) > 0)

result3, _ = dfs_explore("nova", 3)

total = sum(len(v) for v in result3.values())

check("DFS depth=3 discovers more users than depth=2",
      total > sum(len(v) for v in result2.values()))

_, err2 = dfs_explore("unknown", 2)

check("DFS on unknown user returns error",
      err2 is not None)


section("5. RECOMMENDATIONS — ranked by common interests")

recs, err = recommend_friends("nova")

check("Recommendations returned for nova",
      err is None and recs is not None)

check("At least 1 recommendation",
      len(recs) > 0)

direct_friends, _ = get_friends("nova")

rec_names = [r["username"] for r in recs]

check("Nova not in her own recommendations",
      "nova" not in rec_names)

check("Direct friends excluded from recommendations",
      all(f not in rec_names for f in direct_friends))

scores = [r["score"] for r in recs]

check("Recommendations sorted by score descending",
      scores == sorted(scores, reverse=True))

if recs:
    r = recs[0]

    check("Recommendation entry has required keys",
          all(k in r for k in
              ["username", "name", "common",
               "score", "location_match"]))

_, err2 = recommend_friends("unknown")

check("Recommendations for unknown user return error",
      err2 is not None)


print(f"\n{'='*50}")
print(f"  RESULTS: {passed} passed   {failed} failed   "
      f"({passed}/{passed + failed})")
print(f"{'='*50}\n")