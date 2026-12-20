require "json"

j = JSON.parse(File.read("test.js"))
names = j.map { |h| h['name'] }

index = 0
results = names.map do |name|
  cmd = "CONFIG=run.js /usr/bin/time -v ./bin_index #{name}"
  output = `#{cmd} 2>&1`

  ok         = output.include?(": OK in ")
  inner_time = output[/Summary:\s*([\d.]+)s/, 1]&.to_f
  max_rss    = output[/Maximum resident set size.*?:\s*(\d+)/, 1].to_i / 1024.0

  r = { name: name, ok: ok, time: inner_time, mem_mb: max_rss.round(2) }
  status = r[:ok] ? "OK" : "FAIL"
  puts "[#{index + 1}/#{names.size}] #{status}  #{r[:name]}: time=#{r[:time]}s, mem=#{r[:mem_mb]} MB"
  index += 1
  r   
end
puts
puts "Problems:"
puts "=" * 10
results.each do |r|
  if r[:time] < 0.93
    puts "TOO LOW TIME: #{r[:name]} #{r[:time]}"
  end
  if (r[:time] > 1.15) && !(r[:name].include?("Brainfuck"))
    puts "TOO BIG TIME: #{r[:name]} #{r[:time]}"
  end
  if r[:mem_mb] > 300
    puts "TOO BIG MEM: #{r[:name]} #{r[:mem_mb]}"
  end
  if !r[:ok]
    puts "ERROR #{r[:name]}"
  end
end

puts 
puts "Summary: #{results.map{ |r| r[:time] }.sum.round(3)}s"
puts "Avg memory: #{(results.map{ |r| r[:mem_mb] }.sum / results.size).round(3)} Mb"
