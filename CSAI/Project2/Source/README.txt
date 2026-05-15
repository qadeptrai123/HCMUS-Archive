Install library:
pip install -r requirements.txt

Run code: 
python gui_game.py

Note: 

Structure of testcases folder:
|--testcases
|     |--6x6
|         |--normal
|	      |--actions.txt
|	      |--result.txt
|         |--normal
|	      |--actions.txt
|	      |--result.txt
|     |--8x8
|         |--normal
|	      |--actions.txt
|	      |--result.txt
|         |--normal
|	      |--actions.txt
|	      |--result.txt
|     |--10x10
|         |--normal
|	      |--actions.txt
|	      |--result.txt
|         |--normal
|	      |--actions.txt
|	      |--result.txt

actions.txt store actions log.
result.txt store the before/after of a running.

in result:
	X: Visited cell
	><^v: Agent
	W: Wumpus
	P: Pit

