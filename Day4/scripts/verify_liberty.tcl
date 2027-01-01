set libfile $::env(TEST_LIB)

puts "Reading library: $libfile"

read_liberty $libfile

set cells [get_lib_cells */sky130_vsdinv]

puts "Custom inverter count: [llength $cells]"

if {[llength $cells] != 1} {
    puts "LIBRARY VALIDATION FAILED"
    exit 1
}

puts "CUSTOM INVERTER FOUND"
puts "LIBRARY READ SUCCESSFUL"

exit
