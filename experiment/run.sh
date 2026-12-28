ruby run.rb
mv history.js history1.js
ruby run.rb 1
mv history.js history2.js
ruby merge.rb history1.js history2.js > merged.js
