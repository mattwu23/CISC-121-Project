import os # needed to find the sample CSV and read Render's PORT setting
import random # needed for the "Generate random stops" button

import gradio as gr
import pandas as pd # reads CSV files and makes tables

Max_Stops = 20 #most stops allowed so animation stays presentable

# folder this file lives in, so the sample CSV is found no matter where the app is started from (important on Render)
App_Folder = os.path.dirname(os.path.abspath(__file__))
Sample_File = os.path.join(App_Folder, "data", "shuttle_stops.csv")

# names used by the "Generate random stops" button
Random_Names = [
    "Stauffer Library", "Goodes Hall", "ARC", "Downtown", "Main Campus",
    "West Campus", "Union Street", "Princess Street", "Kingston Centre",
    "Leonard Hall", "Victoria Hall", "Duncan McArthur", "Waterfront",
    "Jean Royce Hall", "Mackintosh-Corry", "Biosciences", "Botterell Hall",
    "Gordon Hall", "Ban Righ", "Grant Hall",
]

# bar colours, matching the legend in the README
Orange = "#f28c28" # left half being merged
Yellow = "#f2c94c" # right half being merged
Green = "#27ae60"  # the two stops being compared
Blue = "#2f80ed"   # merged into the correct order
Red = "#eb5757"    # not involved in this step


# Loading the Data
def load_csv(file): # read a csv file into a table, columns must be stop_name and crowd_count
    if file is None: # user cleared the upload box
        raise gr.Error("Please upload a CSV file")
    try:
        table = pd.read_csv(file, dtype=str, keep_default_na=False) # keep_default_na = false makes blank cell values '' instead of 'nan'
    except Exception: # file couldn't be read
        raise gr.Error("Couldn't read that file. Please upload a CSV file") # show the error

    table.columns = [str(c).strip() for c in table.columns] # ignore spaces around the column names
    if list(table.columns) != ["stop_name", "crowd_count"]: # check if the column names are exactly the 2 we expect
        raise gr.Error("The first row of the CSV must be: stop_name, crowd_count") # raise error if not

    return table # send table so it appears in the app


def load_sample():
    """
    Load example that comes with the app
    This is used in 2 places:
    1. to fill the table when the app first opens
    2. by the "load sample stops" button, so users can get the example back after editing
    """
    return load_csv(Sample_File)


def random_stops():
    # make a table of 6-10 stops with random crowd counts
    how_many = random.randint(6, 10)
    names = random.sample(Random_Names, how_many) # pick different names, no repeats
    rows = [[name, str(random.randint(0, 80))] for name in names]
    return pd.DataFrame(rows, columns=["stop_name", "crowd_count"])


def get_stops(table):
    # turn the table into a list of stop dicts, or show an error
    stops = []

    for row_number, row in enumerate(table.values.tolist(), start = 1): # Go through each row, enumerate numbers the rows starting at 1
        name = clean(row[0]) # first column: stop name, with extra spaces removed
        count = clean(row[1]) # second column: crowd count as text

        if name == "" and count == "":
            continue # skip row if the whole thing is empty

        if name == "":
            raise gr.Error(f"Row {row_number}: the stop name is blank") # tell the user which row is not named

        if not count.isdecimal(): # isdecimal is only true for whole numbers 0+ ("-3", "2.5", "abc" all fail)
            raise gr.Error(f"Row {row_number} ({name}): the crowd count must be a whole number, 0 or more (got '{count}').") # tell user which row

        stops.append({"stop_name": name, "crowd_count": int(count)}) # row is valid, so save as dict

    if len(stops) == 0: # no stops at all
        raise gr.Error("Please add at least one stop.")
    if len(stops) > Max_Stops:
        raise gr.Error(f"Please use {Max_Stops} or fewer stops (you have {len(stops)}).")
    return stops # every row passed, so return the list of stops


def clean(value):
    # turn one table cell into text with spaces removed. Empty cells can come back as None or NaN, so treat those as ""
    if value is None or (isinstance(value, float) and value != value): # NaN is the only value not equal to itself
        return ""
    return str(value).strip()


# Recording steps for the animation
def save_step(steps, message, *groups):
    """
    Save one picture of the bars.
    groups are (list_of_stops, colour) pairs, in the order they appear left to right.
    A colour can also be a list, giving one colour per stop.
    """
    bars = []
    for group, colour in groups:
        for k, stop in enumerate(group):
            c = colour[k] if isinstance(colour, list) else colour
            bars.append((stop["stop_name"], stop["crowd_count"], c))
    steps.append({"bars": bars, "message": message})


def label(stop):
    return f"{stop['stop_name']} ({stop['crowd_count']})"


def names(group):
    return ", ".join(stop["stop_name"] for stop in group)


# Merge Sort
def merge_sort(lst, steps, before, after):
    """
    Sort lst from most to least crowded, return the sorted list
    steps, before, and after are for animation
    - steps is the list every saved picture is added to
    - before and after are the stops on either side of lst in the full list
    """
    if len(lst) <= 1: # 1 stop (or none) is already sorted
        return lst

    mid = len(lst) // 2
    left = lst[:mid]
    right = lst[mid:]
    save_step(steps,
              f"Split into two halves: [{names(left)}] and [{names(right)}].",
              (before, Red), (left, Orange), (right, Yellow), (after, Red))

    # sort each half. While sorting the left half, the right half sits after it;
    # while sorting the right half, the already-sorted left half sits before it
    sorted_left = merge_sort(left, steps, before, right + after)
    sorted_right = merge_sort(right, steps, before + sorted_left, after)

    return merge(sorted_left, sorted_right, steps, before, after)


def merge(list_1, list_2, steps, before, after):
    """
    Combine two sorted lists into one sorted list (most crowded first)
    list_1 is the left half, list_2 is the right half
    """
    list_m = [] # merged list
    i = 0
    j = 0
    while i<len(list_1) and j<len(list_2):
        a = list_1[i] # front stop of the left half
        b = list_2[j] # front stop of the right half

        if a["crowd_count"] > b["crowd_count"]:
            why = f"{a['crowd_count']} is larger, so {a['stop_name']} goes first."
        elif a["crowd_count"] == b["crowd_count"]:
            why = f"Both have {a['crowd_count']}. It's a tie, so {a['stop_name']} (from the left half) goes first to keep the original order."
        else:
            why = f"{b['crowd_count']} is larger, so {b['stop_name']} goes first."

        # picture: merged so far in blue, the two front stops in green, the rest of each half orange / yellow
        save_step(steps, f"Compare {label(a)} with {label(b)}. {why}",
                  (before, Red), (list_m, Blue),
                  (list_1[i:], [Green] + [Orange] * (len(list_1) - i - 1)),
                  (list_2[j:], [Green] + [Yellow] * (len(list_2) - j - 1)),
                  (after, Red))

        if a["crowd_count"] >= b["crowd_count"]: # >= means a tie goes to the left stop, which keeps merge sort stable
            list_m.append(a)
            i+=1
        else:
            list_m.append(b)
            j+=1

    leftovers = list_1[i:] + list_2[j:] # only one of these has anything left
    while i< len(list_1):
        list_m.append(list_1[i])
        i+=1
    while j< len(list_2):
        list_m.append(list_2[j])
        j+=1
    text = f"Merged into order: {names(list_m)}."
    if leftovers: # explain the copied leftovers in the same step
        text = f"One half ran out, so the rest ({names(leftovers)}) is already in order and is copied over. " + text
    save_step(steps, text, (before, Red), (list_m, Blue), (after, Red))
    return list_m


# Drawing
def draw_bars(step):
    # turn one saved step into an HTML bar chart
    bars = step["bars"]
    tallest = max([count for _, count, _ in bars] + [1]) # +[1] avoids dividing by 0 when every count is 0
    html = '<div style="display:flex;align-items:flex-end;gap:6px;height:320px;padding:10px;border:1px solid #ddd;border-radius:8px;">'
    for name, count, colour in bars:
        height = max(int(240 * count / tallest), 4) # always at least a sliver so 0-count stops are visible
        html += (
            '<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;min-width:0;">'
            f'<div style="font-weight:bold;margin-bottom:4px;">{count}</div>'
            f'<div style="width:100%;height:{height}px;background:{colour};border-radius:4px 4px 0 0;"></div>'
            f'<div style="font-size:12px;text-align:center;margin-top:4px;height:34px;overflow:hidden;word-break:break-word;">{name}</div>'
            '</div>'
        )
    html += "</div>"
    return html


Legend = (
    f'<span style="color:{Orange}">■</span> Left half &nbsp; '
    f'<span style="color:{Yellow}">■</span> Right half &nbsp; '
    f'<span style="color:{Green}">■</span> Being compared &nbsp; '
    f'<span style="color:{Blue}">■</span> Merged in order &nbsp; '
    f'<span style="color:{Red}">■</span> Not involved'
)


def show_step(steps, index):
    # everything the screen needs for one step: chart, explanation, counter
    if not steps:
        return "<p>Click <b>Rank Stops</b> to start.</p>", "", ""
    step = steps[index]
    return draw_bars(step), f"**{step['message']}**", f"Step {index + 1} of {len(steps)}"


# Button actions
def rank_stops(table):
    stops = get_stops(table) # shows an error and stops here if the table is invalid
    steps = []
    save_step(steps, "Starting order, as entered.", (stops, Red))
    ranked = merge_sort(stops, steps, [], [])
    save_step(steps, "Done! The stops are ranked from most to least crowded.", (ranked, Blue))

    result = pd.DataFrame(
        [[rank, s["stop_name"], s["crowd_count"]] for rank, s in enumerate(ranked, start=1)],
        columns=["rank", "stop_name", "crowd_count"],
    )
    top = ranked[0]
    advice = f"### 🚌 Send the extra shuttle to **{top['stop_name']}** ({top['crowd_count']} people)."

    chart, message, counter = show_step(steps, 0)
    return steps, 0, chart, message, counter, result, advice


def go_previous(steps, index):
    index = max(index - 1, 0)
    return (index,) + show_step(steps, index)


def go_next(steps, index):
    if steps:
        index = min(index + 1, len(steps) - 1)
    return (index,) + show_step(steps, index)


# The app layout
with gr.Blocks(title="Shuttle Stop Crowd Ranking") as demo:
    gr.Markdown(
        "# 🚌 Shuttle Stop Crowd Ranking\n"
        "Enter each stop's crowd count, then click **Rank Stops**. "
        "Merge Sort ranks the stops from most to least crowded, and you can step through how it does it."
    )

    steps_state = gr.State([]) # every saved picture of the sort
    index_state = gr.State(0)  # which picture is on screen

    with gr.Row():
        with gr.Column(scale=1):
            table = gr.Dataframe(
                value=load_sample,
                headers=["stop_name", "crowd_count"],
                datatype=["str", "str"], # keep counts as text so get_stops can check them itself
                col_count=(2, "fixed"),
                interactive=True,
                label=f"Stops (1 to {Max_Stops}). Click a cell to edit; add rows at the bottom.",
            )
            with gr.Row():
                sample_button = gr.Button("Load sample stops")
                random_button = gr.Button("Generate random stops")
            upload = gr.File(label="Or upload a CSV (columns: stop_name, crowd_count)", file_types=[".csv"], type="filepath")
            rank_button = gr.Button("Rank Stops", variant="primary")

        with gr.Column(scale=2):
            gr.Markdown(Legend)
            chart = gr.HTML("<p>Click <b>Rank Stops</b> to start.</p>")
            message = gr.Markdown()
            with gr.Row():
                previous_button = gr.Button("◀ Previous")
                counter = gr.Markdown()
                next_button = gr.Button("Next ▶")

    advice = gr.Markdown()
    result = gr.Dataframe(label="Final ranking", interactive=False)

    sample_button.click(load_sample, outputs=table)
    random_button.click(random_stops, outputs=table)
    upload.upload(load_csv, inputs=upload, outputs=table)
    rank_button.click(rank_stops, inputs=table,
                      outputs=[steps_state, index_state, chart, message, counter, result, advice])
    previous_button.click(go_previous, inputs=[steps_state, index_state],
                          outputs=[index_state, chart, message, counter])
    next_button.click(go_next, inputs=[steps_state, index_state],
                      outputs=[index_state, chart, message, counter])


if __name__ == "__main__":
    # Render tells the app which port to use through the PORT setting; 7860 is Gradio's normal port on your own computer
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))