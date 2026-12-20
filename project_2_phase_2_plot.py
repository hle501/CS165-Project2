import csv, os

from collections import defaultdict
from functools import cache

from matplotlib import pyplot as plt  
import matplotlib.ticker as ticker
import numpy as np 
from project_2_phase_2_benchmark import get_data_path

def load_data(algorithm_name: str) -> dict[int, list[float]]:
    path = get_data_path(algorithm_name)
    data = defaultdict[int, list[float]](list) # key= input size, value: time in ns

    with path.open() as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if not row or not row[0].isdigit():
                continue
            data[int(row[0])].append(float(row[1]))

    return data


@cache # compute average time for each input
def load_avg_data(algorithm_name: str) -> tuple[list[int], list[float]]:
    data = load_data(algorithm_name)
    sorted_sizes = sorted(data.keys())
    avg_wastes = [sum(data[size]) / len(data[size]) for size in sorted_sizes]
    return sorted_sizes, avg_wastes

def format_log_axes(ax):
    """Formats log-log axes to display clean 10^1, 10^2, 10^3 tick labels."""
    ax.xaxis.set_major_locator(ticker.LogLocator(base=10.0))
    ax.xaxis.set_major_formatter(ticker.LogFormatterMathtext(base=10.0))
    ax.yaxis.set_major_locator(ticker.LogLocator(base=10.0))
    ax.yaxis.set_major_formatter(ticker.LogFormatterMathtext(base=10.0))

def add_to_plot(algorithm_name: str):
    n, T_n = load_avg_data(algorithm_name)

    #n = np.array(n, dtype=float)
    #T_n = np.array(T_n, dtype=float)

    p = plt.loglog(n, T_n, '.', base=2) # plot points

    x, y = np.log(n), np.log(T_n)
    m, b = np.polyfit(x, y, 1) # compute coef, lin fit deg=1

    fit = np.poly1d((m, b)) # fit equation f(x)=mx+b
    expected_y = fit(x) # fit prediction line
    print(fit)

    plt.loglog(n, np.exp(expected_y), '--', base=2, # plot fit line
        label=f'{algorithm_name} - slope={m:.2f}',
        color=p[-1].get_color()) # hack for consistent colors

    #format_log_axes(plt.gca())

# def add_to_plot(algorithm_name: str, threshold: int = 64):
#     n, T_n = load_avg_data(algorithm_name)

#     n = np.asarray(n)
#     T_n = np.asarray(T_n)

#     p = plt.loglog(n, T_n, '.', base=2) # plot points

#     mask = n >= threshold
#     n_fit = n[mask]
#     T_n_fit = T_n[mask]

#     x, y = np.log(n_fit), np.log(T_n_fit)
#     m, b = np.polyfit(x, y, 1) # compute coef, lin fit deg=1

#     fit = np.poly1d((m, b)) # fit equation f(x)=mx+b
#     expected_y = fit(x) # fit prediction line

#     print(fit)

#     x_full = np.log(n)
#     expected_y_full = fit(x_full)

#     plt.loglog(n, np.exp(expected_y_full), '--', base=2, # plot fit line
#         label=f'{algorithm_name} - slope={m:.2f}',
#         color=p[-1].get_color()) # hack for consistent colors


if __name__ == '__main__':
    plt.figure(num=1, figsize=(8, 5), dpi=150, facecolor='w', edgecolor='k')
    output_dir = "proj_2_phase_2_plots"
    os.makedirs(output_dir, exist_ok=True)

    algo_dict = {'next_fit': 'Next Fit',
                    'first_fit': 'First Fit',
                    'first_fit_decreasing': 'First Fit Decreasing',
                    'best_fit': 'Best Fit',
                    'best_fit_decreasing': 'Best Fit Decreasing'
                }

    for algo, title in algo_dict.items():
        print(f"{title}:")
        add_to_plot(algo)

        plt.title(f"{title}: Waste vs Input Size")
        plt.xlabel("Input Size (N)")
        plt.ylabel("Waste W(A)")

        plt.legend()
        plt.tight_layout()
        save_path = os.path.join(output_dir, f"{algo}.png")
        plt.savefig(save_path)
        plt.clf()
        print()

    # plt.show() # only works locally