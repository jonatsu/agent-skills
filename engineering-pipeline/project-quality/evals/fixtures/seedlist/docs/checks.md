# Checks

The inventory is a list of seed names. Each seed name is a string in that list, and in the terminal each name
appears on a line of text. The tool iterates over the list in order, displaying each name before the next.
The checks load sample inventory and compare the names the catalogue returns with the expected names.

Run `python3 -B -m unittest discover -s checks` from the checkout.
