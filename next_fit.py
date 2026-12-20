

def next_fit(items, assignments, free_space):

    eps = 1e-9

    free_space.append(1.0)
    item_num = 0
    bin_num = 0
    for item in items:
        if free_space[bin_num] + eps < item :
            free_space.append(1.0)
            bin_num += 1
        free_space[bin_num] = free_space[bin_num] - item
        if abs(free_space[bin_num]) < eps:
            free_space[bin_num] = 0.0

        assignments[item_num] = bin_num
        item_num += 1