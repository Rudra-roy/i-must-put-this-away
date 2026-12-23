#!/bin/sh
# The five photographed sheets -> the game. The two hands were drawn on each other's page, so they are swapped here.
R="python3 tools/replace.py --sheet"
$R figures/scribble.jpeg 1 & $R figures/johns_hand.jpeg 2 --as john_hand --spin 90 & $R "figures/woman's_hand.jpeg" 3 --turn 90 --as woman_hand --spin -90 &
$R figures/shapes.jpeg 4 --turn 90 & $R "figures/john's_shadow.jpeg" 5 & wait
