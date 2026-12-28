#!/usr/bin/env ruby

TOOLS = {
  "clang++"  => { command: ["clang++", "--version"],       url: "https://clang.llvm.org" },
  "g++"    => { command: ["g++", "--version"],         url: "https://gcc.gnu.org" },
  "cppgm"  => { command: ["cppgm", "--version"],       url: "https://github.com/vishvananda/cppgm" },
  "circle" => { command: ["circle", "--version"],      url: "https://github.com/seanbaxter/circle" },
  "ftlc" => { command: ["ftlc", "--version"],      url: "https://github.com/rysana-os/ftlc" }
}.freeze

def executable?(name)
  ENV.fetch("PATH", "").split(File::PATH_SEPARATOR).any? do |dir|
    File.executable?(File.join(dir, name))
  end
end

TOOLS.each do |name, info|
  command = info[:command]
  url     = info[:url]

  unless executable?(command.first)
    puts "* [#{name}](#{url}): `not found`"
    next
  end

  output  = IO.popen(command, err: [:child, :out], &:read)
  version = output.lines.first&.strip
  version = "unknown version" if version.nil? || version.empty?

  puts "* [#{name}](#{url}): `#{version}`"
rescue StandardError => e
  puts "* [#{name}](#{url}): `error: #{e.message}`"
end
