import csv # needed to read input file 
import os

import gradio as gr 
import pandas as pd # reads CSV files and makes tables

Max_Stops = 20 #most stops allowed so animation stays presentable

# Loading the Data
def load_csv(file): # read a csv file into a table, columns must be stop_name and crowd_count
    try:
        table = pd.read_csv(file, dtype=str, keep_default_na=False) # keep_default_na = false makes blank cell values '' instead of 'nan'
    except Exception: # file couldn't be read
        raise gr.Error("Coulnd't read that file. Please upload a CSV file") # show the error

    if list(table.columns) != ["stop_name", "crowd_count"]: # check if the column names are exactly the 2 we excpet
        raise gr.Error("The first row of the CSV must be: stop_name, crowd_count") # raise error if not

    return table # send table so it appears in the app



def load_sample():
    """
    Load exampe that comes with the app
    This is used in 2 places:
    1. to fill the table when the app first opens
    2. by the "load sample stops" button, so users can get the example back after editing 
    """
    return load_csv("shuttle_stops.csv")

def get_stops(table):
    # turn the table into a list of stop dicts, or show an error
    stops = []
    
    for row_number, row in enumerate(table.values.tolist(), start = 1): # Go through each row, enumerate numbers the rows starting at 1
        name = str(row[0]).strip() # first column: stop name, with extra spaces removed
        count = str(row[1]).strip() # second column: crowd count as text

        if name == "" and count == "":
            continue # skip row if the whole thing is empty

        if name == "":
            raise gr.Error(f"Row {row_number}: the stop name is blank") # tell the user which row is no named
        
        if not count.isdigit(): # is digit is only true for whole numbers 0+
            raise gr.Error(f"Row {row_number} ({name}): the crowd count must be a whole number, 0 or more (got '{count}).") # tell user which row

        stops.append({"stop_name": name, "crowd_count": int(count)}) # row is valid, so save as dict

    
    if len(stops) == 0: # no stops at all
        raise gr.Error("Please add at least one stop.")
    if len(stops) > Max_Stops:
        raise gr.Error(f"Please use {Max_Stops} or fewer")
    return stops # every row passed, so return the list of stops


def merge_sort(list_1, list_2, steps, before, after):
    """
    Sort lst from most to least crowded, return the sorted list
    steps, before, and after are for animation
    - stoeps is the list every saved picture is added to
    - before and after are the stops on either side of lst in the full list
    """
    
    list_m = [] # merged list
    i = 0
    j = 0
    while i<len(list_1) and j<len(list_2):
        if list_1[i]["crowd_count]>= list_2[j]["crowd_count]"]:
            list_m.append(list_1[i])
            i+=1
        else:
            list_m.append(list_2[j])
            j+=1
    while i< len(list_1):
        list_m.append(list_1[i])
        i+=1
    while j< len(list_2):
        list_m.append(list_2[j])
        j+=1
    return list_m
    

