#!/usr/bin/python3

import readline
def history(numLines=-1):
    total = readline.get_current_history_length()
    if numLines == -1:
        # default value prints everything
        numLines = total
    if numLines > 0:
        # range from n->end in order to incl. recent line
        for indx in range(total - numLines, total):
            print(readline.get_history_item(indx + 1))

