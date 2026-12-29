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
    flags: %w[-O0 -O3] # O2,O1 equal O3
  },
  {
    name: "ftlc",
    command: ["ftlc"],
    flags: %w[-O0 -O3] # O2,O1 equal O3
  },
]
TESTS_NUMBER = 350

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
  # Matches both:
  # [298/303/0] LA::Maze::Generator: OK in 0.003s
  # [313/350/0] New5::Core::Games::MarchingSquares: ERR[actual=0, expected=1] in 0.001s
  re = /^\[(\d+)\/(\d+)\/(\d+)\]\s+(.+?):\s+(OK|ERR(?:\[[^\]]*\])?)\s+in\s+([\d.]+)s\s*$/
  ok_tests = {}
  failed_names = []

  output.each_line do |line|
    m = line.match(re)
    next unless m
    test_name = m[4].strip
    status_token = m[5]
    sec = m[6].to_f

    if status_token == "OK"
      ok_tests[test_name] = sec
    else
      failed_names << test_name
    end
  end

  [ok_tests, failed_names]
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
    return [nil, false, "", {}, []]
  end

  elapsed, result = measure do
    Open3.capture3(binary)
  end

  stdout, stderr, status = result
  output = stdout + stderr

  ok = status.success? && output.include?("#{TESTS_NUMBER}, #{TESTS_NUMBER}, 0")
  runtime = parse_summary(output)
  ok_tests, failed_names = parse_tests(output)

  [runtime || elapsed, ok, output, ok_tests, failed_names]
end

def compile_and_run(name, backend, flags, command, binary, linker_cmd = nil, obj_file = nil)
  flag_label = flags.empty? ? "(default)" : flags.join(" ")

  printf "%-10s %-6s %-20s ... ", name, backend, flag_label

  FileUtils.rm_f(binary)
  FileUtils.rm_f(obj_file) if obj_file

  compile_time, result = measure do
    res = Open3.capture3(*command)
    if res[2].success? && linker_cmd && obj_file && File.exist?(obj_file)
      link_res = Open3.capture3(*linker_cmd)
      [res[0] + link_res[0], res[1] + link_res[1], link_res[2]]
    else
      res
    end
  end

  stdout, stderr, status = result

  unless status.success? && File.executable?(binary)
    puts "COMPILE ERR"

    error = (stderr + stdout).strip
    puts "  #{error.lines.last(5).join}" unless error.empty?

    return [name, backend, flag_label, compile_time, nil, "COMPILE ERR", {}, []]
  end

  runtime, ok, output, ok_tests, failed_names = run_and_check(binary)
  status_label = if ok
    "OK"
  else
    errors = parse_errors(output) || failed_names.size
    errors > 0 ? "ERR[#{errors}/#{TESTS_NUMBER}]" : "ERR"
  end
  puts "#{status_label} compile=#{compile_time.round(4)}s run=#{runtime&.round(4)}s (passed=#{ok_tests.size})"

  [
    name,
    backend,
    flag_label,
    compile_time,
    runtime,
    status_label,
    ok_tests,
    failed_names
  ]
rescue StandardError => e
  puts "ERROR: #{e.message}"
  [name, backend, flag_label, nil, nil, "ERROR", {}, []]
ensure
  FileUtils.rm_f(binary)
  FileUtils.rm_f(obj_file) if obj_file
end

def c_run(name, command_prefix, flags, backend = "-", linker = nil)
  safe_suffix = "#{name}_#{flags.join('_').gsub(/[^a-zA-Z0-9]/, '_')}"
  binary = "./bin_index_#{safe_suffix}"

  if linker
    obj_file = "./obj_index_#{safe_suffix}.o"
    command = command_prefix + flags + ["-std=c++17", "-w", "-c", SOURCE, "-o", obj_file]
    linker_cmd = [linker, obj_file, *LIBS, "-o", binary]
    compile_and_run(name, backend, flags, command, binary, linker_cmd, obj_file)
  else
    command = command_prefix + flags + ["-std=c++17", "-w", SOURCE, *LIBS, "-o", binary]
    compile_and_run(name, backend, flags, command, binary)
  end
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
      compiler[:backend] || "-",
      compiler[:linker]
    )
  end

  puts
end

best = results
  .select { |r| r[5] == "OK" && r[4] && !r[6].empty? }
  .min_by { |r| r[4] }

best ||= results
  .select { |r| r[4] && !r[6].empty? }
  .max_by { |r| [r[6].size, -r[4]] }

best_times = best ? best[6] : {}

puts "| Compiler | Backend | Flags | Compile (s) | Run (s) | Geomean | Mean | Correctness |"
puts "|----------|---------|-------|-------------|---------|---------|------|-------------|"

results.each do |name, backend, flags, compile_time, runtime, status, ok_tests, _failed|
  ct = compile_time ? compile_time.round(4) : ""
  rt = runtime ? runtime.round(4) : ""

  has_valid_tests = ok_tests && !ok_tests.empty? && !best_times.empty?
  geo  = has_valid_tests ? geomean_ratio(ok_tests, best_times) : nil
  mean = has_valid_tests ? mean_ratio(ok_tests, best_times) : nil

  geo_s  = geo  ? format("×%.3f", geo)  : ""
  mean_s = mean ? format("×%.3f", mean) : ""

  puts "| #{name} | #{backend} | #{flags} | #{ct} | #{rt} | #{geo_s} | #{mean_s} | #{status} |"
end

any_failures = results.any? { |r| !r[7].empty? }
if any_failures
  puts "\n### Failed Tests Breakdown"
  results.each do |name, _backend, flags, _ct, _rt, status, _ok, failed_names|
    next if failed_names.empty?
    puts "- **#{name} #{flags}** (#{status}): #{failed_names.join(', ')}"
  end
end

puts
puts "Total configurations: #{results.size}"
puts "Fully OK: #{results.count { |r| r[5] == 'OK' }}"
puts "With ERR / Compile Fail: #{results.count { |r| r[5] != 'OK' }}"

if best
  puts
  puts "Baseline (×1.000): #{best[0]} #{best[1]} #{best[2]} (run=#{best[4].round(4)}s, passed=#{best[6].size}/#{TESTS_NUMBER})"
end
