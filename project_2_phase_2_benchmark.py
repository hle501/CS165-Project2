
import argparse, time, csv, random, math

from enum import Enum 
from pathlib import Path 
from typing import Callable
import numpy as np
import sys
sys.setrecursionlimit(2000000)

# import requirements
import next_fit
import first_fit
import best_fit

DATA_DIRECTORY = Path('proj_2_phase_2_data')

# 1: CREATE DICTIONARY
# algorithm = SORTING_ALGORITHMS['bubble_sort']
# algorithm(my_list)
BIN_PACKING_ALGORITHMS: dict[str, Callable[[list[int]], None]] = {
    # 'merge_sort': requirements.merge_sort,
    'next_fit': next_fit.next_fit,
    'first_fit': first_fit.first_fit,
    'first_fit_decreasing': first_fit.first_fit_decreasing,
    'best_fit': best_fit.best_fit,
    'best_fit_decreasing': best_fit.best_fit_decreasing,
}

def generate_random_list(size: int) -> list[int]:

    random_array = np.random.uniform(0.0, 0.65, size)
    random_list = random_array.tolist()

    return random_list

# CHECKPOINT: SINGLE BENCHMARK TEST
def run_basic_test(size: int):
    nums = generate_random_list(size)
    assignments = [0] * len(nums)
    free_space = list()
    start_time_ns = time.process_time_ns()
    #start_time_ns = time.perf_counter_ns()
    BIN_PACKING_ALGORITHMS['next_fit'](nums, assignments, free_space)
    end_time_ns = time.process_time_ns()
    #end_time_ns = time.perf_counter_ns()

    print(f"Size: {size}, Time (ns): {end_time_ns - start_time_ns}")
    print("Items:"      , nums)
    print("Assignments:", assignments)
    print("Free Space:" , free_space)

# 7: SAVE DATA
def get_data_path(algorithm_name: str) -> Path:
    directory = DATA_DIRECTORY / algorithm_name # data/bubble_sort
    directory.mkdir(parents=True, exist_ok=True)
    return directory / 'waste_data.csv' # data/bubble_sort/uniform.csv

def save_data(size: int, algorithm_name: str, free_space: int):
    path = get_data_path(algorithm_name)
    with path.open('a') as file:
        writer = csv.writer(file)
        writer.writerow([size, free_space])

# 5-6: SINGLE BENCHMARK OVER ALL ALGORITHMS
def run_benchmark(size: int, num_iterations: int):
    for _ in range(num_iterations):
        nums = generate_random_list(size)

        # 5: Iterate over all algorithms
        for algorithm_name, algorithm in BIN_PACKING_ALGORITHMS.items():
            copy_nums = nums.copy()
            assignments = [0] * len(copy_nums)
            free_space = list()
            # 6: Add basic data
            algorithm(copy_nums, assignments, free_space)

            # print(f"{algorithm_name}, {permutation}, Size: {size}, Time (ns): {end_time_ns - start_time_ns}")

            # Save data
            save_data(size, algorithm_name, sum(free_space))

            # CPU time avoids measuring delays from other system processes.
            # - Wall time: real-world elapsed time (time.time())
            # - CPU time: time actually spent by CPU on your process (time.process_time())

# 4: BENCHMARK OVER ALL INPUT SIZES AND PERMUTATIONS
def run_benchmarks(min_size: int = 2, max_size: int = 2**20, factor: int = 2, num_iterations: int = 100):
    print('Bin Packing algorithms:', ', '.join(BIN_PACKING_ALGORITHMS.keys()))

    size = min_size
    while size <= max_size:
        if size <= 2**5:
            current_iterations = 100
        elif size <= 2**10:
            current_iterations = 20
        elif size <= 2**15:
            current_iterations = 10
        else:
            current_iterations = 5
        start_time_ns = time.time_ns()
        run_benchmark(size, current_iterations)
        end_time_ns = time.time_ns()
        elapsed_time = end_time_ns - start_time_ns

        # Using `end_time_ns - start_time_ns` and dividing by 1e9 to convert ns -> s
        print(f'Size: {size},\tdone in {elapsed_time/1e9:.3f}s')

        size *= factor

if __name__ == '__main__':
    #run_basic_test(10)
    # run_basic_test(1000)
    # run_basic_test(5000)
    #run_benchmark(100, PermutationType.UNIFORMLY_DISTRIBUTED, 5)
    run_benchmarks()

    # args = get_args() # Parse command-line arguments
    # run_benchmarks(args.min_size, args.max_size, args.factor, args.num_iterations)
    # command: python3 benchmark.py 5 --min_size 10 --max_size 100
