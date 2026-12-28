require "fileutils"
require "open3"

SOURCE = "../index.cpp"
LIBS = ["-lm", "-lpthread"]
MATRIX = [
  {
    name: "g++",
    command: ["g++"],
    flags: %w[-O0 -O1 -O2 -O3]
  },

  {
    name: "clang++",
    command: ["clang++"],
    flags: %w[-O0 -O1 -O2 -O3],
    backend: "LLVM"
  },

  {
    name: "cppgm",
    command: ["cppgm"],
    flags: %w[-O0 -O1 -O2 -O3],
    linker: "clang++",
    backend: "GM"
  },

  {
    name: "circle",
    command: ["circle"],
    flags: %w[-O0 -O3]
  },

  {
    name: "ftlc",
    command: ["ftlc"],
    flags: %w[-O0 -O3]
  },
]
TESTS_NUMBER = 303


def measure
  start = Process.clock_gettime(Process::CLOCK_MONOTONIC)
  result = yield
  elapsed = Process.clock_gettime(Process::CLOCK_MONOTONIC) - start
  [elapsed, result]
end

def parse_summary(output)
  m = output.match(/Summary:\s*([\d.]+)s/)
  m ? m[1].to_f : nil
end

def parse_errors(output)
  m = output.match(/Summary:.*?,\s*\d+,\s*\d+,\s*(\d+)/)
  m ? m[1].to_i : nil
end

def parse_tests(output)
  # [298/303/0] LA::Maze::Generator: OK in 0.003s
  re = /^\[(\d+)\/(\d+)\/(\d+)\]\s+(.+?):\s+(\w+)\s+in\s+([\d.]+)s\s*$/
  tests = {}
  output.each_line do |line|
    m = line.match(re)
    next unless m
    tests[m[4].strip] = m[6].to_f
  end
  tests
end

def geomean_ratio(times, best_times)
  ratios = times.keys.filter_map do |name|
    next unless best_times[name] && best_times[name] > 0 && times[name] > 0
    times[name] / best_times[name]
  end
  return nil if ratios.empty?
  Math.exp(ratios.sum { |r| Math.log(r) } / ratios.size)
end

def mean_ratio(times, best_times)
  ratios = times.keys.filter_map do |name|
    next unless best_times[name] && best_times[name] > 0 && times[name] > 0
    times[name] / best_times[name]
  end
  return nil if ratios.empty?
  ratios.sum / ratios.size
end

def run_and_check(binary)
  unless File.executable?(binary)
    return [nil, false, "", {}]
  end

  elapsed, result = measure do
    Open3.capture3(binary)
  end

  stdout, stderr, status = result
  output = stdout + stderr

  ok = status.success? && output.include?("#{TESTS_NUMBER}, #{TESTS_NUMBER}, 0")
  runtime = parse_summary(output)
  tests = parse_tests(output)

  [runtime || elapsed, ok, output, tests]
end

def compile_and_run(name, backend, flags, command, binary)
  flag_label = flags.empty? ? "(default)" : flags.join(" ")

  printf "%-10s %-6s %-20s ... ", name, backend, flag_label

  FileUtils.rm_f(binary)

  compile_time, result = measure do
    Open3.capture3(*command)
  end

  stdout, stderr, status = result

  unless status.success? && File.executable?(binary)
    puts "COMPILE ERR"

    error = (stderr + stdout).strip
    puts "  #{error.lines.last(5).join}" unless error.empty?

    return [name, backend, flag_label, compile_time, nil, "COMPILE ERR", {}]
  end

  runtime, ok, output, tests = run_and_check(binary)
  status_label = if ok
    "OK"
  else
    errors = parse_errors(output)
    errors ? "ERR[#{errors}/#{TESTS_NUMBER}]" : "ERR"
  end
  puts "#{status_label} compile=#{compile_time.round(4)}s run=#{runtime&.round(4)}s"

  [
    name,
    backend,
    flag_label,
    compile_time,
    runtime,
    status_label,
    tests
  ]
rescue StandardError => e
  puts "ERROR: #{e.message}"
  [name, backend, flag_label, nil, nil, "ERROR", {}]
ensure
  FileUtils.rm_f(binary)
end

def c_run(name, command_prefix, flags, backend = "-")
  binary = "./bin_index_#{name}_#{flags.join('_').gsub(/[^a-zA-Z0-9]/, '_')}"

  command = command_prefix + flags + [
    "-std=c++17", "-w",
    SOURCE,
    *LIBS,
    "-o", binary
  ]

  compile_and_run(name, backend, flags, command, binary)
end

results = []

MATRIX.each do |compiler|
  name = compiler[:name]
  command = compiler[:command]

  flags_list = compiler[:flags]

  flags_list.each do |flag|
    flags = flag.empty? ? [] : [flag]
    results << c_run(
      name,
      command,
      flags,
      compiler[:backend] || "-"
    )
  end

  puts
end

best = results
  .select { |r| r[5] == "OK" && r[4] }
  .min_by { |r| r[4] }

best_times = best ? best[6] : {}

puts "| Compiler | Backend | Flags | Compile (s) | Run (s) | Geomean | Mean | Correctness |"
puts "|----------|---------|-------|-------------|---------|---------|------|--------|"

results.each do |name, backend, flags, compile_time, runtime, status, tests|
  ct = compile_time ? compile_time.round(4) : ""
  rt = runtime ? runtime.round(4) : ""

  geo  = (status == "OK" && tests && !best_times.empty?) ? geomean_ratio(tests, best_times) : nil
  mean = (status == "OK" && tests && !best_times.empty?) ? mean_ratio(tests, best_times) : nil

  geo_s  = geo  ? format("×%.3f", geo)  : ""
  mean_s = mean ? format("×%.3f", mean) : ""

  puts "| #{name} | #{backend} | #{flags} | #{ct} | #{rt} | #{geo_s} | #{mean_s} | #{status} |"
end

puts
puts "Total configurations: #{results.size}"
puts "Successful: #{results.count { |r| r[5] == 'OK' }}"
puts "Failed: #{results.count { |r| r[5] != 'OK' }}"

if best
  puts
  puts "Best: #{best[0]} #{best[1]} #{best[2]} (run=#{best[4].round(4)}s)"
end
