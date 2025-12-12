import subprocess
import time
import shutil
import os
import re
from collections import Counter

# --- CONFIGURATION ---
TARGET = os.path.join("pandas", "pandas")
LOG_DIR = "benchmark_logs_pandas"

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

TOOLS = [
    {
        "name": "Mypy",
        # Pandas is gradually typed, so ignore missing imports to avoid noise
        "command": ["mypy", TARGET, "--ignore-missing-imports"], 
        "regex": r"error: .*?\[([a-z0-9-]+)\]",
    },
    {
        "name": "Pytype",
        "command": ["pytype", TARGET, "--keep-going", "-j", "auto"],
        "regex": r"error: .*?\[([a-z0-9-]+)\]",
    },
    {
        "name": "Pyrefly",
        "command": ["pyrefly", "check", TARGET], 
        "regex": r"ERROR .*?\[([a-z0-9-]+)\]",
    },
    {
        "name": "Ty", 
        "command": ["ty", "check", TARGET],
        "regex": r"error\[([a-z0-9-]+)\]:",
    }
]

def analyze_log(tool_name, log_content, regex_pattern):
    matches = re.findall(regex_pattern, log_content, re.MULTILINE)
    return Counter(matches)

def run_tool(tool):
    cmd = tool["command"]
    name = tool["name"]
    log_path = os.path.join(LOG_DIR, f"{name.lower()}_pandas_try.txt")
    
    if shutil.which(cmd[0]) is None:
        print(f"Skipping {name} (not found)")
        return None, Counter()

    print(f"Running {name}...", end=" ", flush=True)
    start = time.perf_counter()
    
    try:
        # Timeout set to 20 mins for Pandas
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=1200 
        )
        duration = time.perf_counter() - start
        
        full_output = f"--- {name} Output ---\n"
        full_output += result.stdout + "\n" + result.stderr
        
        error_counts = analyze_log(name, full_output, tool["regex"])
        total_errors = sum(error_counts.values())

        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"Execution Time: {duration:.4f}s\n")
            f.write(f"Total Errors Found: {total_errors}\n")
            f.write("="*40 + "\n")
            f.write("ERROR BREAKDOWN:\n")
            for err_type, count in error_counts.most_common():
                f.write(f"  - {err_type}: {count}\n")
            f.write("="*40 + "\n\n")
            f.write(full_output)

        print(f"Done ({duration:.2f}s) -> {total_errors} errors")
        return duration, error_counts

    except subprocess.TimeoutExpired:
        print("TIMED OUT (>20m)")
        return 1200.0, Counter({"TIMEOUT": 1})
    except Exception as e:
        print(f"FAILED: {e}")
        return 0.0, Counter({"FAILED": 1})

def main():
    print(f"Starting Pandas Benchmark on {TARGET}...\n")
    print(f"Logs will be saved to: {os.path.abspath(LOG_DIR)}\n")
    
    summary_data = []
    
    for tool in TOOLS:
        duration, counts = run_tool(tool)
        summary_data.append({
            "name": tool["name"],
            "time": duration,
            "counts": counts
        })

    print("\n" + "="*60)
    print(f"{'PANDAS BENCHMARK SUMMARY':^60}")
    print("="*60)
    
    for data in summary_data:
        name = data["name"]
        time_val = data["time"]
        counts = data["counts"]
        
        if time_val is None: continue
        
        total = sum(counts.values())
        print(f"Tool: {name} ({time_val:.2f}s)")
        print(f"Total Errors: {total}")
        
        if total > 0:
            print("Top Error Types:")
            valid_errors = {k:v for k,v in counts.items() if k not in ["TIMEOUT", "FAILED"]}
            top_counts = Counter(valid_errors).most_common(5)
            if top_counts:
                for err, count in top_counts:
                    print(f"  • {str(err):<25} : {count}")
            else:
                 print(f"  • (Uncategorized/System)  : {total}")
        else:
             print("  • Clean (No errors found)")
             
        print("-" * 60)

    print(f"\nDetailed logs saved in: {os.path.abspath(LOG_DIR)}")

if __name__ == "__main__":
    main()