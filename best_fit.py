from zipzip_tree import ZipZipTree, Rank

def best_fit(items, assignments, free_space):
    
    tree = ZipZipTree(len(items))
    tree.insert(1.0, 0)
    free_space.append(1.0)
    item_num = 0
    bin_num = 0

    for item in items:
        key_val_tuple = tree.find_best_fit(tree.root, item)

        if key_val_tuple is None:
            bin_num += 1
            tree.insert(1.0 - item, bin_num)
            assignments[item_num] = bin_num
            free_space.append(1.0 - item)
            
        else:
            remaining_cap, bin_idx = key_val_tuple
            if abs(remaining_cap) < 1e-9:
                remaining_cap = 0.0
            tree.remove(remaining_cap, bin_idx)
            tree.insert(remaining_cap - item, bin_idx)
            assignments[item_num] = bin_idx
            free_space[bin_idx] = remaining_cap - item

        item_num += 1

def best_fit_decreasing(items, assignments, free_space):
    dummy = tim_sort(items)
    best_fit(items, assignments, free_space)


def reverse(curr_list):
    i = 0
    j = len(curr_list) - 1
    while i < j:
        temp = curr_list[i]
        curr_list[i] = curr_list[j]
        curr_list[j] = temp
        i += 1
        j -= 1

def merge(list1, list2, r_stack, position):
    num_of_comp = 0
    new_list = []

    length1 = len(list1)
    length2 = len(list2)
    idx1 = 0
    idx2 = 0

    while idx1 < length1 and idx2 < length2:
        if list1[idx1] >= list2[idx2]:
            new_list.append(list1[idx1])
            idx1 += 1
        else:
            new_list.append(list2[idx2])
            idx2 += 1
        num_of_comp += 1
    
    if idx1 < length1:
        new_list.extend(list1[idx1:length1])
    if idx2 < length2:
        new_list.extend(list2[idx2:length2])

    r_stack.pop(position)
    r_stack.pop(position)
    r_stack.insert(position, new_list)

    return num_of_comp

def tim_sort(unsorted_list) :

    num_of_comp = 0
    
    runs = []

    length = len(unsorted_list)
    temp_list = []
    index = 1
    first_num = True
    while index < length:
        while index < length and unsorted_list[index - 1] <= unsorted_list[index]:
            #num_of_comp += 1
            if first_num:
                first_num = False
                temp_list.append(unsorted_list[index - 1])
            temp_list.append(unsorted_list[index])
            index += 1
        reverse(temp_list)
        #temp_list.reverse()
        #num_of_comp +=1

        if len(temp_list) == 0:
            while index < length and unsorted_list[index - 1] >= unsorted_list[index]:
                #num_of_comp += 1
                if first_num:
                    first_num = False
                    temp_list.append(unsorted_list[index - 1])
                temp_list.append(unsorted_list[index])
                index += 1
            #reverse(temp_list)
            #temp_list.reverse()
            #num_of_comp += 1

        if len(temp_list) != 0:
            runs.append(temp_list)
            temp_list = []

        if index == length - 1:
            runs.append([unsorted_list[index]])
        first_num = True
        index += 1

    #print("runs:", runs)

    r_stack = []

    while len(runs) > 0:
        r_stack.insert(0, runs[0])
        runs.pop(0)

        keep_looping = True
        while keep_looping:
            stack_height = len(r_stack)
            result = ()
            if stack_height >=3 and len(r_stack[0]) > len(r_stack[2]):
                num_of_comp += merge(r_stack[1], r_stack[2], r_stack, 1)
                
            elif stack_height >=2 and len(r_stack[0]) >= len(r_stack[1]):
                num_of_comp += merge(r_stack[0], r_stack[1], r_stack, 0)

            elif stack_height >=3 and (len(r_stack[0]) + len(r_stack[1])) >= len(r_stack[2]):
                num_of_comp += merge(r_stack[0], r_stack[1], r_stack, 0)

            elif stack_height >=4 and (len(r_stack[1]) + len(r_stack[2])) >= len(r_stack[3]):
                num_of_comp += merge(r_stack[0], r_stack[1], r_stack, 0)

            else:
                keep_looping = False

    while len(r_stack) != 1:
        num_of_comp += merge(r_stack[0], r_stack[1], r_stack, 0)
    
    #print("r_stack:", r_stack)
    unsorted_list[:] = r_stack[0]

    return num_of_comp