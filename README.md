# CISC-121-Project
Fall 2026 Semester CISC 121 Final Project

## Chosen Problem
I chose the **Shuttle Stop Crowd Ranking** problem. A campus shuttle dispatcher has a crowd estimate for each stop and one extra shuttle to send. This app ranks the stops from most to least crowded so the dispatcher can see where the extra shuttle is needed most, and it animates each step of the sort so someone without a computing background can follow how the ranking is built.

## Chosen Algorithm: Merge Sort
### Why I chose this combination of problem and algorithm
I picked the shuttle problem because taking the bus is a very realistic campus situation I have to deal with as well. The answer to the problem is also straight forward: the busiest stop should end up first. I chose Merge Sort over Quick Sort based on how they handle equivalent values. Using real crowd data, it is not uncommon for 2 stops to have the same crowd count, and I wanted those ties to come out in a fair, predictable order (merge sort) instead of depending on where a pivot happened to land (quick sort).
### Why Merge Sort fits this problem
- **It's stable:** When 2 stops have an equal crowd count, they stay in the order where they entered. I will ensure to add a tie (Downtown and Goodes Hall, both 42) to show this. 
- **It's speed is predictable:** Merge sort always runs in O(n logn) time, no matter the order of the input. Quick sort can slow down to O(n²) on already sorted data if the pivot was poorly chosen.
- **Easy to visualize:** Merge Sort repeatedly splits the list in half then merges small sorted groups back together. That pattern is easy to show with coloured bars, so a non-expert can watch and see how the list gets sorted 

### Assumptions
- Each stop has a name that is not blank, and a crowd count that is a whole number equal to, or above 0
- The list has between 1-20 stops, so every step stays readable on screen
- Stops are ranked in **descending** order, with the most crowded stop first
- Data stored as a Python 'list' of 'dict's

### Preconditions and how the app checks them
Merge Sort doesn't need the data to be sorted beforehand, so the user can enter stops in any order. The app does check that the input is valid before sorting:
| Precondition | How the app enforces it |
|--|--|
| Data does not need to be pre-sorted | No check needed. Merge Sort works on any order.| 
|Crowd count is a whole number >=0 | Every row is checked before sorting. Negative, decimal, or non-numeric counts show an error message and names the row|
| Stop name is not blank| Check before sorting. Blank names show an error message that names the row.|
| Between 1-20 stops| An empty list or a list over 20 stops is rejected with a message explaining the limit.|

The sort only runs once all the checks pass, so the algorithm never received bad data.

### What the user sees during the simulation
Each stop appears as a labelled bar whose height is its crowd count. As the sort runs, the bars change colour to show what is happening:
| Colour | Meaning|
|--|--|
|🟧 Orange | The **left half** currently being merged|
|🟨 Yellow | The **right half** currently being merged|
|🟩 Green | The **two stops being compared** right now|
|🟦 Blue | Stops that have been **merged into the correct order** for this step|
|🟥 Red | The stops **not involved** in the current step|

Below the visual, a short sentence explains each step in plain English. Ex. *"Compare Stauffer(25) with ARC (54). 54 is larger, so ARC goes first."* The user can move through the steps with **Previous** and **Next** buttons. When the sort finishes, the app shows final ranked table and a recommendation such as *"Send the extra shuttle to Goodes Hall (62 people)."*


