import threading
import time

TEXT = """distributed systems are fun
     reduce is a programming model
     generalizes map reduce into a dag
    fun fun fun distributed computing"""


def vertex_read(input):
    print("[vertex read] loading input")
    return TEXT.strip().split("\n")

def vertex_split(input):
    lines=input["read"]
    print("IN split function")

    words=[]
    for line in lines:
        words.extend(line.split())
    return words


def vertex_group(input):
    print("enter in the grouping function")
    words=input["split"]

    groups={}
    for w in words:
        groups.setdefault(w,[]).append(w)
    return groups


def vertex_count(input):
    print("Enter in the count function")
    count=input["group"]
    result={}

    for word,bucket in count.items():
        result[word]=len(bucket)
    return result



def vertex_sort(input):
    print("Enter into sort function")
    counts=input["count"]
    result=sorted(
        counts.items(),
        key=lambda kv:kv[1],
        reverse=True
    )
    return result


DAG={
    "read":{"deps":[],      "fn":vertex_read},
    "split":{"deps":["read"],   "fn":vertex_split},
    "group": {"deps": ["split"], "fn": vertex_group},
    "count": {"deps": ["group"], "fn": vertex_count},
    "sort": {"deps": ["count"], "fn": vertex_sort}
}


def run_dag(dag):
    print("in dag function")

    result = {}
    lock = threading.Lock()
    threads = {}

    def worker(name, node):

        for dep in node["deps"]:
            threads[dep].join()

        with lock:
            input = {}
            for dep in node["deps"]:
                input[dep] = result[dep]

        start = time.time()
        output = node["fn"](input)

        with lock:
            result[name] = output

        print(f"[JOB manager] vertex '{name}' finished in {time.time()-start:.3f}s")

    for name, node in dag.items():
        t = threading.Thread(target=worker, args=(name, node))
        threads[name] = t

    print("[JOB Manager] starting all vertices")

    for t in threads.values():
        t.start()

    for t in threads.values():
        t.join()

    return result


def main():
    result = run_dag(DAG)

    print("\n[JOB MANAGER] FINAL OUTPUT (top word counts):")

    for word, count in result["sort"][:5]:
        print(f"{word:12s}{count}")


if __name__ == "__main__":
    main()
