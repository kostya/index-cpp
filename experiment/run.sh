python run.py
mv history.js history1.js
python run.py 1
mv history.js history2.js
python3 merge.py history1.js history2.js > merged.js
