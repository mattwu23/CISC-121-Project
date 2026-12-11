# CISC-121-Project
Fall 2026 Semester CISC 121 Final Project

## Chosen Problem
I chose the **Shuttle Stop Crowd Ranking** problem. A campus shuttle dispatcher has a crowd estimate for each stop and one extra shuttle to send. This app ranks the stops from most to least crowded so the dispatcher can see where the extra shuttle is needed most, and it animates each step of the sort so someone without a computing background can follow how the ranking is built.

## Chosen Algorithm: Merge Sort
### Why I chose this combination of problem and algorithm
I picked the shuttle problem because taking the bus is a very realistic campus situation I have to deal with as well. The answer to the problem is also straightforward: the busiest stop should end up first. I chose Merge Sort over Quick Sort based on how they handle equivalent values. Using real crowd data, it is not uncommon for 2 stops to have the same crowd count, and I wanted those ties to come out in a fair, predictable order (merge sort) instead of depending on where a pivot happened to land (quick sort).
### Why Merge Sort fits this problem
- **It's stable:** When 2 stops have an equal crowd count, they stay in the order they were entered. The sample data includes a tie (Downtown and Goodes Hall, both 42) to show this. 
- **Its speed is predictable:** Merge sort always runs in O(n log n) time, no matter the order of the input. Quick sort can slow down to O(n²) on already sorted data if the pivot was poorly chosen.
- **Easy to visualize:** Merge Sort repeatedly splits the list in half then merges small sorted groups back together. That pattern is easy to show with coloured bars, so a non-expert can watch and see how the list gets sorted 

### Assumptions
- Each stop has a name that is not blank, and a crowd count that is a whole number equal to, or above 0
- The list has between 1-20 stops, so every step stays readable on screen
- Stops are ranked in **descending** order, with the most crowded stop first
- Data stored as a Python `list` of `dict`s

### Preconditions and how the app checks them
Merge Sort doesn't need the data to be sorted beforehand, so the user can enter stops in any order. The app does check that the input is valid before sorting:
| Precondition | How the app enforces it |
|--|--|
| Data does not need to be pre-sorted | No check needed. Merge Sort works on any order.| 
|Crowd count is a whole number >=0 | Every row is checked before sorting. Negative, decimal, or non-numeric counts show an error message that names the row|
| Stop name is not blank| Checked before sorting. Blank names show an error message that names the row.|
| Between 1-20 stops| An empty list or a list over 20 stops is rejected with a message explaining the limit.|

The sort only runs once all the checks pass, so the algorithm never receives bad data.

### What the user sees during the simulation
Each stop appears as a labelled bar whose height is its crowd count. As the sort runs, the bars change colour to show what is happening:
| Colour | Meaning|
|--|--|
|🟧 Orange | The **left half** currently being merged|
|🟨 Yellow | The **right half** currently being merged|
|🟩 Green | The **two stops being compared** right now|
|🟦 Blue | Stops that have been **merged into the correct order** for this step|
|🟥 Red | The stops **not involved** in the current step|

Below the visual, a short sentence explains each step in plain English. Ex. *"Compare Stauffer(25) with ARC (54). 54 is larger, so ARC goes first."* The user can move through the steps with **Previous** and **Next** buttons. When the sort finishes, the app shows final ranked table and a recommendation such as *"Send the extra shuttle to the ARC (54 people)."*

## Demo
https://github.com/user-attachments/assets/2b286a8a-03ef-4345-93bf-b0ccaacb5529

## Problem Breakdown & Computational Thinking
### Decomposition
1. **Get the input:** the user loads the sample stops from `shuttle_stops.csv,` generate random stops using the buttons, uploads their own CSV file, or types/edits stops directly in the table
2. **Validate input:** check that every stop has a name, every crowd count is a whole number of 0 or more, and there are between 1-20 stops
3. **Split:** Merge sort divides the list in half, then divides each half again, until every piece holds a single stop
4. **Merge:** 2 sorted pieces are combined into 1 sorted piece by repeatedly comparing the front stop of each piece and taking the one with the larger crowd count
5. **Record each step:** after every split, comparison, and merge, the app saves a snapshot of the list and which bars to highlight
6. **Display steps:** each snapshot is drawn as a coloured bar chart with a one-sentence explanation, and the user moves through them with Previous and Next
7. **Show result:** the app displays the final ranked table and recommends the most crowded stop for the extra shuttle

### Pattern Recognition
- **Splitting repeats:** the same "cut the list in half" is repeatedly applied until every piece has 1 stop. A list of one stop is already sorted, so that is where the splitting stops
- **Compare and place repeats:** every merge does the same thing: look at front stop of left piece and the front stop of right piece, move the one with the larger crowd count into the result, and move forward in that piece
- **Leftovers are copied:** when one piece runs out of stops, the rest of the other piece is already in order, so it is copied over as is
- **The same merge is reused at every level:** merging 2 pieces of size 1 works exactly the same as merging the 2 final halves of the whole list
- **Equal values follow one rule:** if 2 crowd counts are equal, the stop from the left piece always goes first. This repeated rule is what makes Merge Sort stable

### Abstraction
**Shown to the user:**
- Each stop as a labelled bar, with height equal to its crowd count
- Colours showing which halves are being merged, which 2 stops are being compared, and which part is already in order
- A plain-English sentence explaining each step
- The final ranked table and the shuttle recommendation
- Clear error messages if the input is invalid

**Hidden from the user:**
- How the recursion works behind the scenes (Call stacks)
- List index numbers and variable names
- The temporary lists created while merging
- How the step snapshots are stored in the code

These details are hidden because a non-expert only needs to see which stops are being compared and why one goes first, not how Python keeps track of it. 

### Algorithm Design (Input -> Process -> Output)
**Input**
- A table of stops entered in a Gradio `Dataframe`(columns: `stop_name`, `crowd_count`), filled from the CSV file, a "Generate random stops" button, or the user's own typing
- Stored as a Python `list` of `dict`s ex. `{"stop_name": "Stauffer Library", "crowd_count": 25)`

**Process**
1. User clicks **Rank Stops**
2. The app validates every row. If anything is wrong, it shows an error message naming the row and stops there
3. My own `merge_sort()` function sorts the stops from most to least crowded and records a snapshot at each step. No `sorted()`or `sort()`is used in the app

**Output**
- A bar chart showing the current step, coloured according to the legend above
- A sentence explaining the current step
- **Previous** and **Next** buttons to move through the steps, plus a "Step X of Y" counter
- The final ranked table and a recommendation, ex. *"Send the extra shuttle to the ARC (54 people)"*

### Flowchart

```mermaid
flowchart TD
    A([Start]) --> B[User loads sample CSV,<br/>generates random stops,<br/>uploads a CSV,<br/>or edits the table]
    B --> C[User clicks 'Rank Stops']
    C --> D{Is the input valid?<br/>names not blank,<br/>counts are whole numbers ≥ 0,<br/>1 to 20 stops}
    D -- No --> E[Show error message<br/>naming the bad row] --> B
    D -- Yes --> F[merge_sort the list]
    F --> G{Does the list have<br/>1 stop or fewer?}
    G -- Yes --> H[Return it, already sorted]
    G -- No --> I[Split into left and right halves<br/>record a `split`step]
    I --> J[merge_sort the left half]
    I --> K[merge_sort the right half]
    J --> L[Merge: compare the front stops,<br/>take the larger count,<br/>if tied take the left one,<br/>record each comparison]
    K --> L
    L --> M[Record a `merged`step]
    M --> N{Is the whole list merged?}
    N -- No --> L
    N -- Yes --> O[Show the step-by-step bar chart<br/>with Previous / Next buttons]
    O --> P[Show the final ranking table<br/>and 'Send the extra shuttle to ...']
    P --> Q([End])
```

## Steps to Run (Local)

**Requirements:** Python 3.10 or newer. The packages are listed in `requirements.txt` (`gradio` and `pandas`).

1. Download the project:
```
   git clone https://github.com/mattwu23/CISC-121-Project.git
   cd CISC-121-Project
```
2. Install the packages:
```
   pip install -r requirements.txt
```
3. Run the app:
```
   python3 Shuttle_Stops.py
```
   On Windows, use `python Shuttle_Stops.py` if `python3` doesn't work.
4. Open http://127.0.0.1:7860 in your browser.

Keep `shuttle_stops.csv` in the same folder as `Shuttle_Stops.py`. The app loads it as the sample data when it opens.

## Render Link
https://cisc-121-project.onrender.com/

## Testing

I tested typical data, edge cases, and invalid input. Each test has a screenshot in the `screenshots` folder.

| # | Test | Input | Expected | Actual | Pass | Screenshot |
|---|---|---|---|---|---|---|
| 1 | Typical data + tie (stability) | Sample stops (10), with Downtown 42 entered before Goodes Hall 42 | ARC (54) first, Victoria Hall (12) last; Downtown stays ahead of Goodes Hall | Ranked ARC (54) first and Victoria Hall (12) last. Downtown was 3rd and Goodes Hall 4th, so the tie kept its original order. App recommended ARC (54 people). | ✅ | [Test1](screenshots/Test1.png) |
| 2 | Single stop | Stauffer Library, 25 | Same stop returned, no split steps | Only 2 steps (start and done), no splits. Ranked Stauffer Library 1st and recommended it (25 people). | ✅ | [Test2](screenshots/Test2.png) |
| 3 | Already sorted | 90, 80, 70, 60, 50, 40 | Same order | Final order stayed 90, 80, 70, 60, 50, 40 (19 steps). Recommended Stauffer Library (90 people). | ✅ | [Test3](screenshots/Test3.png) |
| 4 | Reverse order | 10, 20, 30, 40, 50, 60 | 60, 50, 40, 30, 20, 10 | Final order was 60, 50, 40, 30, 20, 10 (21 steps). Recommended West Campus (60 people). | ✅ | [Test4](screenshots/Test4.png) |
| 5 | All equal | 6 stops, every count = 25 | Original order kept | Order stayed Stauffer Library, ARC, Downtown, Mac-Corry Hall, Goodes Hall, West Campus, the same as entered. | ✅ | [Test5](screenshots/Test5.png) |
| 6 | Random data | "Generate random stops" (9 stops) | Correct descending order | Ranked 63, 54, 48, 31, 30, 28, 11, 10, 4 with Botterell Hall (63) first, which is correct. | ✅ | [Test6](screenshots/Test6.png) |
| 7 | Empty table | No stops | Error: "Please add at least one stop." | Error popup: "Please add at least one stop." The sort did not run. | ✅ | [Test7](screenshots/Test7.png) |
| 8 | Negative count | Stauffer Library = -5 (row 1) | Error naming the row | Error popup: "Row 1 (Stauffer Library): the crowd count must be a whole number, 0 or more (got '-5')." | ✅ | [Test8](screenshots/Test8.png) |
| 9 | Decimal count | Mac-Corry Hall = 38.5 (row 4) | Error naming the row | Error popup: "Row 4 (Mac-Corry Hall): the crowd count must be a whole number, 0 or more (got '38.5')." | ✅ | [Test9](screenshots/Test9.png) |
| 10 | Text count | West Campus = "a lot" (row 6) | Error naming the row | Error popup: "Row 6 (West Campus): the crowd count must be a whole number, 0 or more (got 'a lot')." | ✅ | [Test10](screenshots/Test10.png) |
| 11 | Blank name | Row 6 has a count (47) but no name | Error: "Row X: the stop name is blank" | Error popup: "Row 6: the stop name is blank" | ✅ | [Test11](screenshots/Test11.png) |
| 12 | Too many stops | 21 stops | Error: "Please use 20 or fewer stops (you have 21)." | Error popup: "Please use 20 or fewer stops (you have 21)." | ✅ | [Test12](screenshots/Test12.png) |
| 13 | Wrong CSV columns | CSV with header `stop_name,count` | Error: "The first row of the CSV must be: stop_name, crowd_count" | The app gave the error "The first row of the CSV must be: stop_name, crowd_count" | ✅ | [Test13](screenshots/Test13.png) |

Actual test screenshots can be found in the "screenshots" folder attached in the Repo

## Author & Acknowledgement 
- **Author:** Matthew Wu, CISC 121, Fall 2026
- **Sources:** CISC 121 course notes (the `merge` function follows the version taught in class); [Gradio documentation](https://www.gradio.app/docs); [VisuAlgo](https://visualgo.net/en/sorting) for visualization ideas.
- **Data:** The stop names are Queen's/Kingston locations, but the crowd counts are made up for demonstration.
- **AI use:** I used Claude (Anthropic) and Gemini to help explain concepts (Merge Sort stability, Gradio, Git), help me understand and write the visuals, help with converting to render link and to help debug parts of the code. AI was also used just to clean up the formatting of my README file. I reviewed and edited the code and README myself. 
