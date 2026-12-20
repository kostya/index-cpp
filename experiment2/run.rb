require "fileutils"
require "open3"

SOURCE = "../index.cpp"
LIBS = ["-lm", "-lpthread"]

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

def run_and_check(binary)
  unless File.executable?(binary)
    return [nil, false]
  end

  elapsed, result = measure do
    Open3.capture3(binary)
  end

  stdout, stderr, status = result
  output = stdout + stderr

  ok = status.success? && output.include?("250, 250, 0")
  runtime = parse_summary(output)

  [runtime || elapsed, ok]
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

    return [name, backend, flag_label, compile_time, nil, "COMPILE ERR"]
  end

  runtime, ok = run_and_check(binary)

  status_label = ok ? "OK" : "ERR"
  puts "#{status_label} compile=#{compile_time.round(4)}s run=#{runtime&.round(4)}s"

  [
    name,
    backend,
    flag_label,
    compile_time,
    runtime,
    status_label
  ]
rescue StandardError => e
  puts "ERROR: #{e.message}"
  [name, backend, flag_label, nil, nil, "ERROR"]
ensure
  FileUtils.rm_f(binary)
end

def c_run(name, command_prefix, flags, backend = "-", linker = nil)
  binary = "./bin_index_#{name}_#{flags.join('_').gsub(/[^a-zA-Z0-9]/, '_')}"

  if linker
    obj = "./obj_index_#{name}_#{flags.join('_').gsub(/[^a-zA-Z0-9]/, '_')}.o"

    step1 = command_prefix + flags + [
      "-std=c++17", "-w",
      SOURCE,
      "-c", "-o", obj
    ]

    step2 = [linker, obj, "-o", binary, *LIBS]

    compile_time, result = measure do
      r1 = Open3.capture3(*step1)
      unless r1[2].success?
        FileUtils.rm_f(obj)
        next r1
      end
      r2 = Open3.capture3(*step2)
      FileUtils.rm_f(obj)
      r2
    end

    stdout, stderr, status = result

    flag_label = flags.empty? ? "(default)" : flags.join(" ")

    unless status.success? && File.executable?(binary)
      puts "COMPILE ERR"
      error = (stderr + stdout).strip
      puts "  #{error.lines.last(5).join}" unless error.empty?
      return [name, backend, flag_label, compile_time, nil, "COMPILE ERR"]
    end

    runtime, ok = run_and_check(binary)
    status_label = ok ? "OK" : "ERR"
    puts "#{status_label} compile=#{compile_time.round(4)}s run=#{runtime&.round(4)}s"
    return [name, backend, flag_label, compile_time, runtime, status_label]
  end

  command = command_prefix + flags + [
    "-std=c++17", "-w",
    SOURCE,
    *LIBS,
    "-o", binary
  ]

  compile_and_run(name, backend, flags, command, binary)
end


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
    backend: "llvm"
  },

  {
    name: "cppgm",
    command: ["cppgm"],
    flags: %w[-O0 -O1 -O2 -O3],
    linker: "clang++"
  },

  {
    name: "circle",
    command: ["circle"],
    flags: %w[-O0 -O1 -O2 -O3]
  },
]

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

puts "| Compiler | Backend | Flags | Compile (s) | Run (s) | Status |"
puts "|----------|---------|-------|-------------|---------|--------|"

results.each do |name, backend, flags, compile_time, runtime, status|
  ct = compile_time ? compile_time.round(4) : ""
  rt = runtime ? runtime.round(4) : ""

  puts "| #{name} | #{backend} | #{flags} | #{ct} | #{rt} | #{status} |"
end

puts
puts "Total configurations: #{results.size}"
puts "Successful: #{results.count { |r| r[5] == 'OK' }}"
puts "Failed: #{results.count { |r| r[5] != 'OK' }}"