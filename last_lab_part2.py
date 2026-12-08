
import threading
import time


TEXT = """distributed systems are fun
map reduce is a programming model
dryad generalizes map reduce into a dag
fun fun fun distributed computing"""


def vertex_read(inputs):
    print("Enter into read function")
    return TEXT.strip().split("\n")


def vertex_split(inputs):
    print("Enter into split function")
    lines = inputs["read"]

    words = []
    for line in lines:
        words.extend(line.split())

    return words


def vertex_group(inputs):
    print("Enter into grouping function")
    words = inputs["split"]

    time.sleep(0.2)

    groups = {}
    for w in words:
        groups.setdefault(w, []).append(w)

    return groups


def vertex_count(inputs):
    print("Enter into count function")
    groups = inputs["group"]

    result = {}
    for word, bucket in groups.items():
        result[word] = len(bucket)

    return result


def vertex_sort(inputs):
    print("Enter into sort function")
    counts = inputs["count"]

    result = sorted(
        counts.items(),
        key=lambda kv: kv[1],
        reverse=True
    )

    return result


def vertex_word_lengths(inputs):
    print("Enter into word length function")
    words = inputs["split"]

    time.sleep(0.2)

    return sum(len(w) for w in words) / len(words)


DAG = {
    "read": {"deps": [], "fn": vertex_read},
    "split": {"deps": ["read"], "fn": vertex_split},
    "group": {"deps": ["split"], "fn": vertex_group},
    "count": {"deps": ["group"], "fn": vertex_count},
    "sort": {"deps": ["count"], "fn": vertex_sort},
    "word_lengths": {"deps": ["split"], "fn": vertex_word_lengths}
}


def run_dag(dag):
    print("Enter into run dag function")

    results = {}
    lock = threading.Lock()
    threads = {}

    def worker(name, node):
        for dep in node["deps"]:
            threads[dep].join()

        with lock:
            inputs = {}
            for dep in node["deps"]:
                inputs[dep] = results[dep]

        start = time.time()
        output = node["fn"](inputs)

        with lock:
            results[name] = output

        print(
            f"[JOB MANAGER] vertex '{name}' finished in "
            f"{time.time() - start:.3f}s"
        )

    for name, node in dag.items():
        t = threading.Thread(target=worker, args=(name, node))
        threads[name] = t

    print("[JOB MANAGER] starting all vertices")

    for t in threads.values():
        t.start()

    for t in threads.values():
        t.join()

    return results


def main():
    results=run_dag(DAG)

    print("\n[JOB MANAGER] FINAL OUTPUT (top word counts):")

    for word, count in results["sort"][:5]:
        print(f"{word:12s}{count}")

    print(
        f"\n[JOB MANAGER] average word length: "
        f"{results['word_lengths']:.2f}"
    )


if __name__ == "__main__":
    main()
